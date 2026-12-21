"""Network-free checks of model selection, attribution and isolation."""

import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import providers, runner


class ReplayProviderTests(unittest.TestCase):
    def test_default_and_explicit_models(self):
        default = runner.schedule(["R18-1", "ID-2"], 3)
        self.assertEqual(
            default, runner.schedule(["R18-1", "ID-2"], 3, ("astra", "kimi"))
        )
        for models in (["deepseek"], ["deepseek", "qwen"]):
            batch = runner.schedule(["R18-1", "ID-2"], 3, models)
            self.assertTrue(all(sorted(arms) == models for _, arms in batch))
        for models in ([], ["unknown"], ["kimi", "kimi"], ["deepseek", "kimi", "qwen"]):
            with self.assertRaises(ValueError):
                runner.schedule(["R18-1"], 3, models)

    def test_deepseek_never_uses_kimi_endpoint(self):
        with patch.dict(
            os.environ,
            {
                "REPLAY_MODAL_URL": "https://kimi.modal.direct/v1",
                "REPLAY_MODAL_API_KEY": "test-key",
                "REPLAY_DEEPSEEK_URL": "https://flash.modal.direct/v1",
            },
        ):
            config = providers.provider_config("deepseek")
            self.assertIn("https://flash.modal.direct/v1", config)
            self.assertIn("deepseek-ai/DeepSeek-V4.1-Flash-1214", config)
            self.assertNotIn("test-key", config)
            self.assertNotIn("kimi", config)
            os.environ["REPLAY_DEEPSEEK_URL"] = "https://wrong.example.org/v1"
            with self.assertRaises(ValueError):
                providers.provider_config("deepseek")

    def test_recorded_model_and_fallback(self):
        with tempfile.TemporaryDirectory() as output:
            path = Path(output) / "events"
            provider, model = providers.model_for("deepseek")
            event = dict(
                type="message_end",
                message=dict(
                    role="assistant",
                    provider=provider,
                    model=model,
                    stopReason="stop",
                    content=[dict(type="text", text="done")],
                    usage=dict(input=100, output=12, reasoningTokens=4),
                ),
            )
            path.write_text(json.dumps(event) + "\n")
            result = providers.audit(path, "deepseek", providers.FILE_TOOLS)
            self.assertTrue(result["model_ok"])
            self.assertEqual(result["tokens"]["reasoningTokens"], 4)
            event["message"]["model"] = model.removesuffix("-1214")
            with path.open("a") as stream:
                print(json.dumps(event), file=stream)
            self.assertFalse(providers.audit(path, "deepseek", [])["model_ok"])

    def test_local_ollama_requires_a_real_tag(self):
        with (
            patch.dict(
                os.environ,
                {
                    "REPLAY_OLLAMA_MODEL": "qwen3:8b",
                    "REPLAY_MODAL_API_KEY": "unrelated",
                },
            ),
            patch.object(providers.http.client, "HTTPConnection") as client,
        ):
            response = client.return_value.getresponse.return_value
            response.status = 200
            response.read.return_value = b'{"models":[{"name":"qwen3:8b","size":12}]}'
            self.assertEqual(providers.credential("qwen"), "ollama-local")
            config = providers.provider_config("qwen")
            self.assertIn("http://127.0.0.1:11434/v1", config)
            self.assertNotIn("unrelated", config)
            client.assert_called_once_with("127.0.0.1", 11434, timeout=5)
            response.read.return_value = b'{"models":[]}'
            with self.assertRaises(RuntimeError):
                providers.credential("qwen")
            for bad in ("qwen3:cloud", "qwen3:8b\n  malicious:", "llama:3", ""):
                os.environ["REPLAY_OLLAMA_MODEL"] = bad
                with self.assertRaises(ValueError):
                    providers.provider_config("qwen")

    def test_linux_fails_closed_or_isolates(self):
        home, source = Path("/tmp/worker"), Path("/tmp/candidate")
        with (
            patch.object(providers.sys, "platform", "linux"),
            patch.dict(os.environ, {}, clear=True),
            patch.object(providers.shutil, "which", return_value=None) as which,
        ):
            with self.assertRaises(RuntimeError):
                providers.sandbox(home, source, True)
            which.return_value = "/usr/bin/bwrap"
            command = providers.sandbox(home, source, False)
            self.assertIn("--unshare-all", command)
            self.assertNotIn("--share-net", command)
            self.assertEqual(command.count("--bind"), 2)
            self.assertIn("--share-net", providers.sandbox(home, source, True))
            which.return_value = "/usr/bin/docker"
            os.environ["REPLAY_OMP_IMAGE"] = "floating"
            with self.assertRaises(ValueError):
                providers.sandbox(home, source, True)
            os.environ["REPLAY_OMP_IMAGE"] = "sha256:" + "a" * 64
            os.environ["REPLAY_MODAL_API_KEY"] = "unrelated"
            command = providers.sandbox(home, source, False)
            self.assertEqual(command.count("--mount"), 2)
            self.assertIn("--pull=never", command)
            self.assertIn("--read-only", command)
            self.assertEqual(command[command.index("--network") + 1], "none")
            self.assertNotIn("unrelated", str(command))

    def test_cannot_mount_private_result_in_candidate(self):
        with tempfile.TemporaryDirectory() as root:
            with self.assertRaises(ValueError):
                providers.run("deepseek", Path(root), "", Path(root) / "out", 1, True)

    def test_linux_worker_receipts_use_the_exact_configured_route(self):
        # Exercise the whole launch and audit path without a working provider,
        # container runtime, real environment or network.
        from subprocess import CompletedProcess

        selector = "/".join(providers.model_for("deepseek"))
        statuses = dict.fromkeys(
            (
                "retry.modelFallback",
                "retry.usageAwareFallback",
                "autoResume",
                "memories.enabled",
                "mcp.enableProjectConfig",
                "advisor.enabled",
            ),
            {"value": False},
        )

        def probe(cmd, **kwargs):
            self.assertEqual(kwargs["env"]["REPLAY_PROVIDER_KEY"], "dry-run")
            if "/bin/cat" in cmd:
                return CompletedProcess(cmd, 1, "", "")
            data = (
                statuses
                if "config" in cmd
                else {"models": [{"selector": selector, "thinking": ["high"]}]}
            )
            return CompletedProcess(cmd, 0, json.dumps(data), "")

        def fake_process(cmd, **kwargs):
            from unittest.mock import Mock

            self.assertNotIn("fixture-key", str(cmd))
            self.assertEqual(kwargs["env"]["REPLAY_PROVIDER_KEY"], "fixture-key")
            self.assertNotIn("OPENAI_API_KEY", kwargs["env"])
            self.assertNotIn("bash", cmd[cmd.index("--tools") + 1])
            provider, model = providers.model_for("deepseek")
            event = dict(
                type="message_end",
                message=dict(
                    role="assistant",
                    provider=provider,
                    model=model,
                    stopReason="stop",
                    content=[dict(type="text", text="done")],
                    usage=dict(input=100, output=12, reasoningTokens=4),
                ),
            )
            kwargs["stdout"].write(json.dumps(event) + "\n")
            return Mock(returncode=0)

        for engine in ("bwrap", "docker"):
            with (
                self.subTest(engine=engine),
                tempfile.TemporaryDirectory() as root,
                patch.object(providers.sys, "platform", "linux"),
                patch.dict(
                    os.environ,
                    {
                        "REPLAY_MODAL_API_KEY": "fixture-key",
                        "REPLAY_DEEPSEEK_URL": "https://flash.modal.direct/v1",
                        "OPENAI_API_KEY": "other-key",
                    },
                    clear=True,
                ),
                patch.object(
                    providers.shutil,
                    "which",
                    side_effect=lambda command: "/usr/bin/" + command,
                ),
                patch.object(providers.subprocess, "run", side_effect=probe),
                patch.object(providers.subprocess, "Popen", side_effect=fake_process),
            ):
                if engine == "docker":
                    os.environ["REPLAY_OMP_IMAGE"] = "sha256:" + "a" * 64
                src, out = Path(root) / "tree", Path(root) / "out"
                src.mkdir()
                out.mkdir()
                result = providers.run("deepseek", src, "sample", out, 30, True)
                self.assertTrue(result["completed"])
                self.assertEqual(result["observed"], [selector])
                self.assertAlmostEqual(result["estimated_cost_usd"], 0.000037)
                self.assertEqual(
                    {p.name for p in out.iterdir()}, {"audit.json", "request.json"}
                )
                self.assertTrue(
                    all("fixture-key" not in p.read_text() for p in out.iterdir())
                )

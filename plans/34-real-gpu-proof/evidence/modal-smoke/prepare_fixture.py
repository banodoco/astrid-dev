"""Rebuild the vendored H3_AV smoke fixture with the real Astrid H3 compiler (CPU only, no GPU, no Modal).

Run it inside an astrid-agent checkout of release/18/main that has its worker
environment (scripts/worker-env/agent-setup.sh), with that environment's Python:

    E=$(pwd -P).env
    env -i PATH="$E/venv/bin:/usr/bin:/bin" HOME="$E/home" TMPDIR="$E/tmp" \
      PYTHONPATH="$E/vibecomfy" ASTRID_RUNTIME_CHECKOUT="$E/runtime" \
      ASTRID_VIBECOMFY_CHECKOUT="$E/vibecomfy" "$E/venv/bin/python" \
      /path/to/modal-smoke/prepare_fixture.py /path/to/new-fixture-dir

It generates the source clip exactly as tests/integrations/test_runpod_slot_path_cpu.py
does (57 frames, 1024x576, 24 fps, 440 Hz sine, libx264/aac), points the tiny
request tests/fixtures/h3_cpu/request.v2.json at it, runs the ordinary
`entries.build_entry(find_entry("h3"), ...)` build, and writes the bound ComfyUI
API prompt plus the conformed source the prompt names. libx264 output is not
byte-stable across ffmpeg builds, so a rebuild elsewhere can give new digests;
smoke.py only accepts the digests pinned in its FIXTURE table.
"""
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    work = out / "work"
    work.mkdir(exist_ok=True)
    raw = work / "source.mp4"
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                    "color=c=blue:s=1024x576:r=24", "-f", "lavfi", "-i", "sine=frequency=440:duration=3",
                    "-frames:v", "57", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                    str(raw)], check=True, timeout=120)
    template = Path("tests/fixtures/h3_cpu/request.v2.json")
    request = json.loads(template.read_text(encoding="utf-8"))
    request["media"][0]["asset"]["id"] = "source"
    request_path = work / "request.json"
    request_path.write_text(json.dumps(request), encoding="utf-8")
    from astrid.core.generation import entries

    built = entries.build_entry(entries.find_entry("h3"),
                                {"request": str(request_path), "asset_map": {"source": str(raw)}},
                                work / "job")
    api = built["workflow"].compile(run_inputs=built["bindings"])
    prompt_text = json.dumps(api, sort_keys=True, separators=(",", ":"))
    (out / "api_prompt.json").write_text(prompt_text, encoding="utf-8")
    conformed = Path(built["assets"]["source_video"])
    shutil.copyfile(conformed, out / conformed.name)
    shutil.copyfile(template, out / "request.v2.json")
    shutil.copyfile(raw, out / "raw-source.mp4")
    provenance = {
        "request_template": str(template), "request_template_sha256": sha(template),
        "raw_source_sha256": sha(raw), "conformed_source_name": conformed.name,
        "conformed_source_sha256": sha(conformed),
        "api_prompt_sha256": hashlib.sha256(prompt_text.encode()).hexdigest(),
        "bindings": {k: str(v) for k, v in built["bindings"].items()},
        "build_commitment": built["transport"].build_commitment,
        "agent_head": subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip(),
        "ffmpeg": subprocess.run(["ffmpeg", "-version"], capture_output=True, text=True).stdout.splitlines()[0],
    }
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(provenance, indent=2, sort_keys=True))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

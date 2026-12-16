"""Merge an optional shared Modal Qwen4 endpoint into the private OMP catalog."""

import json
import os
from pathlib import Path
import re
import sys
import tempfile


def configure(workspace: Path, url: str) -> None:
    if not url:
        return
    if not re.fullmatch(r"https://(?:[a-z0-9-]+\.)+modal\.direct(?:/v1)?/?", url):
        raise SystemExit("Expected a shared Modal HTTPS service URL in MODAL_QWEN4_BASE_URL")
    directory = workspace / "modal-omp"
    directory.mkdir(mode=0o700, exist_ok=True)
    path = directory / "models.yml"
    if directory.is_symlink() or path.is_symlink():
        raise SystemExit("Refusing to update a symlinked OMP catalog")
    catalog = json.loads(path.read_text()) if path.exists() else {}
    providers = catalog.setdefault("providers", {})
    provider = {
        "baseUrl": url.rstrip("/").removesuffix("/v1") + "/v1",
        "api": "openai-responses",
        "apiKey": "MODAL_PROXY_TOKEN",
        "authHeader": True,
        "models": [{
            "id": "Qwen/Qwen4-35B-A3B",
            "name": "Qwen4 35B A3B (Modal)",
            "reasoning": True,
            "input": ["text"],
            # Conservative client limits and shared API prices per million tokens.
            "contextWindow": 262144,
            "maxTokens": 32768,
            "cost": {"input": 0.06, "output": 0.36, "cacheRead": 0.003, "cacheWrite": 0.06},
        }],
    }
    if providers.get("modal-qwen4") == provider:
        return
    providers["modal-qwen4"] = provider
    tmp = tempfile.NamedTemporaryFile("w", dir=directory, delete=False)
    pending = Path(tmp.name)
    try:
        with tmp:
            json.dump(catalog, tmp, indent=2)
            tmp.write("\n")
        pending.replace(path)
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    configure(Path(sys.argv[1]), os.environ.get("MODAL_QWEN4_BASE_URL", ""))

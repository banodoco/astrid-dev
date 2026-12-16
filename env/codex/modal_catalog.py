"""Install Astrid's Modal providers alongside user-managed OMP providers."""

import json
from pathlib import Path
import sys
import tempfile


def configure(workspace: Path) -> None:
    defaults = json.loads(Path(__file__).with_name("modal-models.json").read_text())["providers"]
    directory = workspace / "modal-omp"
    directory.mkdir(mode=0o700, exist_ok=True)
    path = directory / "models.yml"
    if directory.is_symlink() or path.is_symlink():
        raise SystemExit("Refusing to update a symlinked OMP catalog")
    catalog = json.loads(path.read_text()) if path.exists() else {}
    providers = catalog.setdefault("providers", {})
    # Retire only the old single-model entry that shipped in the private catalog.
    legacy = providers.get("modal-qwen-vl", {}).get("models", [])
    if len(legacy) == 1 and legacy[0].get("id") == "Qwen/Qwen3.8-Max-VL-Thinking":
        del providers["modal-qwen-vl"]
    elif all(providers.get(key) == value for key, value in defaults.items()):
        return
    providers.update(defaults)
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
    configure(Path(sys.argv[1]))

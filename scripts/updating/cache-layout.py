"""Migrate only known build products after a successful build; never follow checkout links."""
import json
import os
from pathlib import Path
import shutil
import tempfile

ROOT = Path(__file__).resolve().parents[2]
APP = "omarsket"
FIRST = "1.0.8"


def xdg(key, default):
    path = Path(os.environ.get(key) or Path.home() / default)
    if not path.is_absolute():
        raise SystemExit(f"{key} must be absolute")
    return path.resolve() / APP


cache = xdg("XDG_CACHE_HOME", ".cache")
data = xdg("XDG_DATA_HOME", ".local/share")
watched = xdg("XDG_CONFIG_HOME", ".config").parent / "omarchy/plugins"
if any(path.resolve().is_relative_to(root) for path in (cache, data) for root in (ROOT, watched.resolve())):
    raise SystemExit("Cache and runtime must be outside the watched plugin tree")


def retire(path, marker=None):
    if not path.is_dir() or path.is_symlink() or path.resolve() != path:
        return
    if marker:
        if not (path / marker).is_file():
            return
    elif not all(p.is_file() and not p.is_symlink() and p.suffix == ".pyc" for p in path.iterdir()):
        return
    # Old venv scripts contain absolute paths. Keep the old tree recoverable,
    # separate from the freshly built runtime, without merging or overwriting it.
    backup = cache / "previous-layout"
    backup.mkdir(mode=0o700, exist_ok=True)
    if backup.resolve() != backup:
        raise SystemExit(f"Unexpected cache link: {backup}")
    dest = Path(tempfile.mkdtemp(prefix=path.parent.name + "-", dir=backup)) / path.name
    shutil.move(str(path), dest)
    print(f"Moved {path} -> {dest}")


def version(s):
    return tuple(map(int, s.split(".")))


release = json.loads((ROOT / "manifest.json").read_text())["version"]
if version(release) < version(FIRST):
    raise SystemExit(0)
cache.mkdir(mode=0o700, parents=True, exist_ok=True)
stamp = cache / "after-pull.version"
previous = stamp.read_text().strip() if stamp.is_file() else "unrecorded"
if release != previous:
    print(f"{APP} cache layout: {previous} -> {release}")
for folder in (ROOT / ".venv", ROOT / "backend/.venv", data / "runtime/backend/.venv"):
    retire(folder, "pyvenv.cfg")
retire(ROOT / "target", ".rustc_info.json")
for folder in (ROOT / "backend", ROOT / "tests", data / "runtime/backend"):
    retire(folder / "__pycache__")
if previous != release:
    with tempfile.NamedTemporaryFile(mode="w", dir=cache, delete=False) as out:
        out.write(release + "\n")
    os.replace(out.name, stamp)

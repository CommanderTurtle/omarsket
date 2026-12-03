# Updating after a pull

Run `bash scripts/updating/after-pull.sh` from the checkout before updating Macrohelp.

The same installer used for a fresh install rebuilds the locked binaries and prepares the pinned Python environment. From 1.0.8 the plugin venv is `~/.cache/omarsket/.venv`; bytecode and Cargo output use `pycache/` and `target/` alongside it. The standalone runner keeps its own cached environment.

After a successful build, the updater records the manifest version, moves recognized old build directories into `~/.cache/omarsket/previous-layout/`, and reloads the plugin. Rerunning it also picks up misplaced artifacts at the same version. Saved schedules, input profiles and installed binaries remain in the data directory. XDG overrides are respected.

# rbe-toolkit

Scripts for building AOSP-based ROMs with reclient against BuildBuddy.

```sh
./install.sh
export BUILDBUDDY_API_KEY=...   # your key
cd ~/rom && . setup-rbe
lunch <target> && m
```

- `setup-rbe` – patches the tree (`-canonicalize_working_dir`, BuildBuddy endpoint), copies reclient from `/opt/rbe-buildbuddyfix`, loads `config/rbe.env`
- `rbe-doctor` – checks connectivity, binaries, env and runs a test remote compile
- `rbe-clean` – kills stray reproxy and removes stale sockets
- `patches/apply_patches.py <tree> --restore` – undoes the tree patches

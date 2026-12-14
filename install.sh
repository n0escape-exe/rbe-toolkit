#!/usr/bin/env bash
# Symlink the tools into /usr/local/bin.
set -e

DIR="$(dirname "$(readlink -f "$0")")"

chmod +x "$DIR/setup-rbe.sh" "$DIR/bin/rbe-doctor" "$DIR/bin/rbe-clean" "$DIR/patches/apply_patches.py"

sudo ln -sf "$DIR/setup-rbe.sh" /usr/local/bin/setup-rbe
sudo ln -sf "$DIR/bin/rbe-doctor" /usr/local/bin/rbe-doctor
sudo ln -sf "$DIR/bin/rbe-clean" /usr/local/bin/rbe-clean

echo "installed setup-rbe, rbe-doctor, rbe-clean to /usr/local/bin"

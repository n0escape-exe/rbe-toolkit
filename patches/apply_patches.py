#!/usr/bin/env python3
# Point build/make and build/soong at the buildbuddyfix reclient, add
# -canonicalize_working_dir and default to BuildBuddy.
#
#   apply_patches.py <tree>            patch
#   apply_patches.py <tree> --restore  restore the .rbe.bak backups

import os
import shutil
import sys

BAK = ".rbe.bak"


def patch_file(path, old, new, label):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8", errors="ignore") as f:
        content = f.read()
    if new in content:
        print(f"  already patched: {label}")
        return
    if old not in content:
        print(f"  skipped (pattern not found): {label}")
        return
    if not os.path.exists(path + BAK):
        shutil.copy2(path, path + BAK)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content.replace(old, new, 1))
    print(f"  patched: {label}")


def restore_tree(top):
    n = 0
    for root, _, files in os.walk(top):
        for name in files:
            if name.endswith(BAK):
                bak = os.path.join(root, name)
                orig = bak[: -len(BAK)]
                shutil.move(bak, orig)
                print(f"  restored {orig}")
                n += 1
    print(f"restored {n} file(s)")


def patch_tree(top):
    print(f"patching {top}")

    rbe_mk = os.path.join(top, "build/make/core/rbe.mk")
    patch_file(
        rbe_mk,
        "rbe_dir := prebuilts/remoteexecution-client/live/",
        "rbe_dir := prebuilts/remoteexecution-client/buildbuddyfix/",
        "rbe.mk prebuilt dir",
    )
    patch_file(
        rbe_mk,
        "RBE_WRAPPER := $(rbe_dir)/rewrapper\n",
        "RBE_WRAPPER := $(rbe_dir)/rewrapper -canonicalize_working_dir\n",
        "rbe.mk -canonicalize_working_dir",
    )

    patch_file(
        os.path.join(top, "build/soong/remoteexec/remoteexec.go"),
        'DefaultWrapperPath = "prebuilts/remoteexecution-client/live/rewrapper"',
        'DefaultWrapperPath = "prebuilts/remoteexecution-client/buildbuddyfix/rewrapper"',
        "remoteexec.go wrapper path",
    )

    patch_file(
        os.path.join(top, "build/soong/android/config.go"),
        'return c.GetenvWithDefault("RBE_WRAPPER", remoteexec.DefaultWrapperPath)',
        'return c.GetenvWithDefault("RBE_WRAPPER", remoteexec.DefaultWrapperPath+" -canonicalize_working_dir")',
        "android/config.go -canonicalize_working_dir",
    )

    ui_cfg = os.path.join(top, "build/soong/ui/build/config.go")
    patch_file(
        ui_cfg,
        'return "prebuilts/remoteexecution-client/live/"',
        'return "prebuilts/remoteexecution-client/buildbuddyfix/"',
        "ui/build/config.go reclient dir",
    )
    patch_file(
        ui_cfg,
        'return "RBE_use_application_default_credentials", "true"',
        'return "RBE_service_no_auth", "true"',
        "ui/build/config.go auth",
    )

    # The API key is read from BUILDBUDDY_API_KEY at build time, never baked in.
    patch_file(
        os.path.join(top, "build/soong/ui/build/rbe.go"),
        "k, v := config.rbeAuth()",
        """if _, ok := config.Environment().Get("RBE_service"); !ok {
\t\tvars["RBE_service"] = "remote.buildbuddy.io:443"
\t}
\tif _, ok := config.Environment().Get("RBE_service_no_auth"); !ok {
\t\tvars["RBE_service_no_auth"] = "true"
\t}
\tif _, ok := config.Environment().Get("RBE_remote_headers"); !ok {
\t\tif key, ok := config.Environment().Get("BUILDBUDDY_API_KEY"); ok && key != "" {
\t\t\tvars["RBE_remote_headers"] = "x-buildbuddy-api-key=" + key
\t\t}
\t}

\tk, v := config.rbeAuth()""",
        "ui/build/rbe.go BuildBuddy defaults",
    )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: apply_patches.py <tree> [--restore]")
    if sys.argv[2:3] == ["--restore"]:
        restore_tree(sys.argv[1])
    else:
        patch_tree(sys.argv[1])

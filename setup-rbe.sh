#!/usr/bin/env bash
# Prepare an Android tree for RBE builds. Source it to keep the env:
#   . setup-rbe [path]

SCRIPT_DIR="$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")"
CONFIG_ENV="$SCRIPT_DIR/config/rbe.env"

ROM_TOP=""
CUR="$(readlink -f "${1:-$PWD}")"
while [[ "$CUR" != "/" && -n "$CUR" ]]; do
    if [[ -f "$CUR/build/envsetup.sh" ]]; then
        ROM_TOP="$CUR"
        break
    fi
    CUR="$(dirname "$CUR")"
done

if [[ -z "$ROM_TOP" ]]; then
    echo "setup-rbe: no build/envsetup.sh in ${1:-$PWD} or its parents" >&2
    return 1 2>/dev/null || exit 1
fi

echo "setup-rbe: tree at $ROM_TOP"

# Leftovers from a previous lunch in another tree.
unset ANDROID_BUILD_TOP ANDROID_PRODUCT_OUT ANDROID_HOST_OUT ANDROID_TARGET_OUT_MODULE_TYPE
unset ANDROID_TOOLCHAIN ANDROID_DEV_SCRATCH OUT TARGET_PRODUCT TARGET_BUILD_VARIANT
unset TARGET_BUILD_TYPE TARGET_BUILD_APPS TARGET_ARCH TARGET_ARCH_VARIANT TARGET_CPU_VARIANT
unset TARGET_2ND_ARCH TARGET_DEVICE LINEAGE_BUILD INFINITY_BUILD INFINITY_DEVICE
unset CR_VERSION EVOLUTION_BUILD PIXEL_BUILD PRODUCT_OUT AOSPA_BUILD PARANOID_BUILD

(cd "$ROM_TOP" && "$SCRIPT_DIR/bin/rbe-clean")

RBE_FIX_DIR="$ROM_TOP/prebuilts/remoteexecution-client/buildbuddyfix"
if [[ -d /opt/rbe-buildbuddyfix ]]; then
    if [[ ! -f "$RBE_FIX_DIR/bootstrap" || ! -f "$RBE_FIX_DIR/rewrapper" ]]; then
        echo "setup-rbe: copying reclient from /opt/rbe-buildbuddyfix"
        mkdir -p "$RBE_FIX_DIR"
        cp -a /opt/rbe-buildbuddyfix/. "$RBE_FIX_DIR/"
        chmod +x "$RBE_FIX_DIR"/*
    fi
else
    echo "setup-rbe: /opt/rbe-buildbuddyfix missing, using whatever is in $RBE_FIX_DIR" >&2
fi

python3 "$SCRIPT_DIR/patches/apply_patches.py" "$ROM_TOP"

# shellcheck disable=SC1090
. "$CONFIG_ENV"
export RBE_DIR="$RBE_FIX_DIR"

if [[ -z "${BUILDBUDDY_API_KEY:-}" ]]; then
    echo "setup-rbe: BUILDBUDDY_API_KEY is not set, requests will be anonymous" >&2
fi

cd "$ROM_TOP" || { return 1 2>/dev/null || exit 1; }

if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
    if [[ -z "${AOSP_AUTO_HOOK:-}" ]]; then
        # shellcheck disable=SC1091
        . build/envsetup.sh
    fi
    echo "setup-rbe: done, now lunch <target> && m"
else
    echo "setup-rbe: tree patched. Source it to load the env: . setup-rbe $ROM_TOP"
fi

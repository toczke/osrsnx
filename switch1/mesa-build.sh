#!/usr/bin/env bash
# Builds the Mesa 26 SDK the Switch 1 port links against:
#   danfromtico/mesa-switch (Mesa 26.3.1; Gallium nvc0 + EGL/GLES for Switch 1)
# plus the two nvc0 fixes in mesa-switch.patch.
#
# Run inside the devkitPro devkitA64 container (Debian 12, devkitA64, libnx):
#
#   docker run --rm -v "$PWD:/work" -w /work devkitpro/devkita64:latest \
#       bash switch1/mesa-build.sh
#
# Result: $MESA_DESTDIR/opt/devkitpro/portlibs/switch/{lib,include} - pass its
# path to make as MESA_SDK_ROOT (see switch1/README.md).
#
# Environment:
#   MESA_SRC      mesa-switch checkout (cloned here if missing)  default /work/mesa-switch
#   MESA_BUILD    meson build directory                           default /work/mesa26-build
#   MESA_DESTDIR  install root (DESTDIR)                          default /work/mesa26-install
#   PATCH         the patch to apply                              default ./mesa-switch.patch
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MESA_REPO=${MESA_REPO:-https://github.com/danfromtico/mesa-switch.git}
MESA_COMMIT=${MESA_COMMIT:-d952058cfe717439c685856a4931bfa1f3e1e3f7}
MESA_SRC=${MESA_SRC:-/work/mesa-switch}
MESA_BUILD=${MESA_BUILD:-/work/mesa26-build}
MESA_DESTDIR=${MESA_DESTDIR:-/work/mesa26-install}
PATCH=${PATCH:-$HERE/mesa-switch.patch}

if [ ! -d "$MESA_SRC/.git" ]; then
    git clone "$MESA_REPO" "$MESA_SRC"
fi
# The pinned commit (a shallow fetch in case the clone is already there).
git -C "$MESA_SRC" fetch -q --depth 1 origin "$MESA_COMMIT" 2>/dev/null || true
git -C "$MESA_SRC" checkout -q "$MESA_COMMIT"

if git -C "$MESA_SRC" apply --reverse --check "$PATCH" 2>/dev/null; then
    echo "mesa-switch.patch: already applied"
else
    git -C "$MESA_SRC" apply "$PATCH"
    echo "mesa-switch.patch: applied"
fi
# Windows checkouts of the fork carry CRLF in these three files.
sed -i 's/\r$//' "$MESA_SRC/build-opengl.sh" "$MESA_SRC/switch_cross_file.txt" "$MESA_SRC/switch-pkg-config-wrapper.sh"

# meson and its Python dependencies (the devkitA64 image has apt + pip)
if ! command -v meson >/dev/null 2>&1; then
    export DEBIAN_FRONTEND=noninteractive
    apt-get update -qq
    apt-get install -y -qq python3-pip python3-setuptools python3-wheel pkg-config flex bison >/dev/null
    pip3 install --break-system-packages -q "meson>=1.5" mako pyyaml packaging
fi
meson --version

export BUILD_DIR="$MESA_BUILD"
export DESTDIR="$MESA_DESTDIR"
( cd "$MESA_SRC" && bash ./build-opengl.sh )

SDK="$MESA_DESTDIR/opt/devkitpro/portlibs/switch"
ls -la "$SDK/lib/libEGL.a" "$SDK/lib/libnouveau_ws.a" "$SDK/lib/libnouveau_horizon.a"
echo "Mesa SDK ready: $SDK"

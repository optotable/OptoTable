#!/bin/sh
# Builds the two programs and packs them:  sh scripts/package_linux.sh
# The result is build/OptoTable-vVERSION-linux-x64.tar.gz. packaging/INSTALL.txt says what it needs. Build it on the oldest
# Linux that it should run on (docs/PLAN.md, "Linux and macOS").
set -eu
cd "$(dirname "$0")/.."
fail() { echo "package_linux: $1" >&2; exit 1; }
VERSION=$(sed -n 's/^pub const VERSION: str = "\(.*\)"$/\1/p' lab_system/version.blood)
[ -n "$VERSION" ] || fail "lab_system/version.blood names no version"
[ "$(uname -sm)" = "Linux x86_64" ] || fail "this makes the package for Linux on x86-64, on such a PC"
[ "$(blood --version 2>/dev/null | grep -o '0\.0\.[0-9]*' | head -1)" = 0.0.27 ] || fail "Blood 0.0.27 is needed"
ls /usr/local/lib/libwgpu_native.so* >/dev/null 2>&1 && fail "/usr/local/lib has the shared wgpu-native: take it away, so that the static one goes into the program"

# AVX2, as Blood's own default.
BLOOD_CPU=${BLOOD_CPU:-x86-64-v3}
export BLOOD_CPU
NAME=OptoTable-v$VERSION-linux-x64
OUT=build/package/$NAME
rm -rf "$OUT"
mkdir -p "$OUT"
blood build lab_app.main --release -o "$OUT/optotable"
blood build lab_cli.main --release -o "$OUT/optotable-cli"
if ldd "$OUT/optotable" | grep -q "not found\|wgpu"; then fail "optotable needs a library that is not on every PC"; fi
cp -R library "$OUT/library"
cp -R packaging/licenses "$OUT/licenses"
cp LICENSE "$OUT/licenses/OptoTable-LICENSE.txt"
cp packaging/optotable.png packaging/optotable.desktop packaging/INSTALL.txt "$OUT/"
chmod -R u=rwX,go=rX "$OUT"
chmod 644 "$OUT/INSTALL.txt" "$OUT/optotable.png" "$OUT/optotable.desktop"
find "$OUT/library" "$OUT/licenses" -type f -exec chmod 644 {} +
# Nothing of the person who builds it may be inside.
if grep -rlaF -e "$PWD/" -e "$HOME/" "$OUT"; then fail "these files hold a path of this PC"; fi
# The same files give the same archive.
tar --sort=name --owner=0 --group=0 --numeric-owner --mtime=@0 -C build/package -cf - "$NAME" | gzip -9n > "build/$NAME.tar.gz"
echo "lowest glibc: $(cat "$OUT/optotable" "$OUT/optotable-cli" | grep -aoE 'GLIBC_2\.[0-9]+' | sort -Vu | tail -1)"
sha256sum "build/$NAME.tar.gz"

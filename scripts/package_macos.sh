#!/bin/sh
# Builds OptoTable.app and a .zip of it, on a Mac with Apple silicon:  sh scripts/package_macos.sh
#
# The app gets a signature of this Mac only (ad hoc), not one of Apple: after a download macOS warns at the first start, and
# the user has to allow it in System Settings > Privacy & Security. Only a paid Apple developer account changes that.
#
#   sh scripts/package_macos.sh --layout PROGRAMS OUT
# only puts the app together in OUT, with the programs of the folder PROGRAMS and without icon and signature. It works on any
# system and is there to test where things lie.
set -eu
cd "$(dirname "$0")/.."
fail() { echo "package_macos: $1" >&2; exit 1; }
VERSION=$(sed -n 's/^pub const VERSION: str = "\(.*\)"$/\1/p' lab_system/version.blood)
[ -n "$VERSION" ] || fail "lab_system/version.blood names no version"

# Puts the app together: programs, output folder.
layout() {
    APP=$2/OptoTable.app
    rm -rf "$APP"
    mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"
    for p in optotable optotable-cli; do cp "$1/$p" "$APP/Contents/MacOS/$p"; done
    sed "s/@VERSION@/$VERSION/" packaging/Info.plist > "$APP/Contents/Info.plist"
    cp -R library "$APP/Contents/Resources/library"
    cp -R packaging/licenses "$APP/Contents/Resources/licenses"
    cp LICENSE "$APP/Contents/Resources/licenses/OptoTable-LICENSE.txt"
    rm "$APP"/Contents/Resources/licenses/wgpu-native-*
}

if [ "${1:-}" = --layout ]; then
    [ $# = 3 ] || fail "--layout needs the folder of the programs and the output folder"
    layout "$2" "$3"
    exit 0
fi

[ "$(uname -s)" = Darwin ] || fail "this needs a Mac"
[ "$(uname -m)" = arm64 ] || fail "this needs a Mac with Apple silicon (Blood 0.0.27 does not test Intel Macs)"
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 15 ] || fail "macOS 15 or newer is needed"
xcode-select -p >/dev/null 2>&1 || fail "the Xcode Command Line Tools are missing. Run: xcode-select --install"
for t in clang codesign ditto iconutil sips blood; do command -v $t >/dev/null || fail "$t is missing"; done
[ "$(blood --version | grep -o '0\.0\.[0-9]*' | head -1)" = 0.0.27 ] || fail "Blood 0.0.27 is needed"

mkdir -p build/package/programs
blood build lab_app.main --release -o build/package/programs/optotable
blood build lab_cli.main --release -o build/package/programs/optotable-cli
layout build/package/programs build/package
APP=build/package/OptoTable.app

ICONS=build/package/OptoTable.iconset
rm -rf "$ICONS"
mkdir "$ICONS"
# The picture is 256 points wide, so there is nothing sharper for larger ones.
for n in 16 32 128; do
    sips -z $n $n packaging/optotable.png --out "$ICONS/icon_${n}x$n.png" >/dev/null
    sips -z $((2 * n)) $((2 * n)) packaging/optotable.png --out "$ICONS/icon_${n}x$n@2x.png" >/dev/null
done
cp packaging/optotable.png "$ICONS/icon_256x256.png"
iconutil -c icns "$ICONS" -o "$APP/Contents/Resources/OptoTable.icns"

# First the program inside, then the app.
codesign --force --sign - "$APP/Contents/MacOS/optotable-cli"
codesign --force --sign - "$APP"
codesign --verify --strict "$APP"

# It has to find its own library from inside the app.
"$APP/Contents/MacOS/optotable-cli" catalog | grep -q . || fail "the program in the app does not start or does not find its library"
rm -f "build/OptoTable-v$VERSION-macos-arm64.zip"
ditto -c -k --keepParent "$APP" "build/OptoTable-v$VERSION-macos-arm64.zip"
shasum -a 256 "build/OptoTable-v$VERSION-macos-arm64.zip"

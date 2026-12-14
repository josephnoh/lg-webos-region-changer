#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ARCH="${1:-arm64}"
case "$ARCH" in arm64) PYTHON=.venv/bin/python ;; x86_64) PYTHON=.venv-intel/bin/python ;; *) exit 2 ;; esac
PYTHON="${REGION_PYTHON:-$PYTHON}"
SOURCE_APP="$PWD/dist/$ARCH/LG webOS Region Changer.app"
PACKAGE_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/region-package.XXXXXX")"
# Keep staging available if image creation is unavailable in the caller environment.
printf '%s' "$PACKAGE_ROOT" > "build/package-stage-$ARCH.txt"
STAGE="$PACKAGE_ROOT/stage"
mkdir -p "$STAGE"
APP="$STAGE/LG webOS Region Changer.app"
ditto --norsrc --noextattr --noacl "$SOURCE_APP" "$APP"
arch "-$ARCH" "$PYTHON" scripts/collect_licenses.py "build/$ARCH/licenses"
cp -R "build/$ARCH/licenses/." "$APP/Contents/Resources/licenses/"
/usr/libexec/PlistBuddy -c 'Add :NSLocalNetworkUsageDescription string Discover and connect to your LG TV on your local network.' "$APP/Contents/Info.plist" 2>/dev/null || true
/usr/libexec/PlistBuddy -c 'Add :LSMinimumSystemVersion string 15.0' "$APP/Contents/Info.plist" 2>/dev/null || /usr/libexec/PlistBuddy -c 'Set :LSMinimumSystemVersion 15.0' "$APP/Contents/Info.plist"
/usr/libexec/PlistBuddy -c 'Add :CFBundleShortVersionString string 0.1.1' "$APP/Contents/Info.plist" 2>/dev/null || /usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 0.1.1' "$APP/Contents/Info.plist"
xattr -cr "$APP"
codesign --force --deep --sign "${SIGN_IDENTITY:--}" "$APP"
codesign --verify --deep --strict "$APP"
# The signed app is preserved inside the image staging area.
ln -sfn /Applications "$STAGE/Applications"
cp README.md "$STAGE/읽어주세요.md"
cp README_EN.md LICENSE DISCLAIMER.md "$STAGE/"
cp THIRD_PARTY_NOTICES.md "$STAGE/"
xattr -cr "$STAGE"
ditto -c -k --keepParent --norsrc "$APP" "dist/LG-webOS-Region-Changer-0.1.1-$ARCH.app.zip"
if [ "${SKIP_IMAGE:-0}" = 1 ]; then echo "Staged signed app: $APP"; exit 0; fi
hdiutil create -volname 'LG webOS Region Changer' -srcfolder "$STAGE" -ov -format UDZO "dist/LG-webOS-Region-Changer-0.1.1-$ARCH.dmg"
shasum -a 256 "dist/LG-webOS-Region-Changer-0.1.1-$ARCH.dmg" > "dist/LG-webOS-Region-Changer-0.1.1-$ARCH.dmg.sha256"

rm -rf "$PACKAGE_ROOT"

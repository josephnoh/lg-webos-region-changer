#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
ARCH="${1:-arm64}"
case "$ARCH" in
  arm64) PYTHON=".venv/bin/python" ;;
  x86_64) PYTHON=".venv-intel/bin/python" ;;
  *) echo 'Usage: scripts/build_macos.sh arm64|x86_64'; exit 2 ;;
esac
PYTHON="${REGION_PYTHON:-$PYTHON}"
mkdir -p "build/$ARCH" "dist/$ARCH"
arch "-$ARCH" "$PYTHON" scripts/collect_licenses.py "build/$ARCH/licenses"
PYINSTALLER_CONFIG_DIR="$PWD/build/$ARCH/pyinstaller-cache" arch "-$ARCH" "$PYTHON" -m PyInstaller --noconfirm --clean --windowed \
  --additional-hooks-dir scripts/hooks --name 'LG webOS Region Changer' --target-architecture "$ARCH" \
  --osx-bundle-identifier org.webosregionchanger.app \
  --workpath "build/$ARCH/work" --specpath "build/$ARCH" --distpath "dist/$ARCH" \
  --add-data "$PWD/build/$ARCH/licenses:licenses" \
  --add-data "$PWD/README_KR.md:." --add-data "$PWD/README.md:." \
  --add-data "$PWD/README_EN.md:." --add-data "$PWD/DISCLAIMER.md:." \
  --add-data "$PWD/LICENSE:." --add-data "$PWD/docs:docs" --add-data "$PWD/screenshots:screenshots" app.py
scripts/package_macos.sh "$ARCH"

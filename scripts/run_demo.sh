#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${REGION_PYTHON:-.venv/bin/python}"
QT_PLATFORM_DIR="$("$PYTHON" -c 'from PySide6.QtCore import QLibraryInfo; print(QLibraryInfo.path(QLibraryInfo.PluginsPath)+"/platforms")')"
# A normal directory avoids Qt plugin enumeration issues in hidden synced virtualenv folders.
mkdir -p build/qt-platforms
cp "$QT_PLATFORM_DIR"/* build/qt-platforms/
QT_QPA_PLATFORM_PLUGIN_PATH="$PWD/build/qt-platforms" "$PYTHON" app.py --demo

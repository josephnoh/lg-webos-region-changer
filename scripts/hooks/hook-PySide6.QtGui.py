"""Collect only the Qt GUI plugins this widgets application uses."""
from pathlib import Path
from PyInstaller.utils.hooks.qt import pyside6_library_info
hiddenimports, binaries, datas = pyside6_library_info.collect_module('PySide6.QtGui')
# Avoid unused PDF/QML/virtual-keyboard runtimes and their additional license surface.
keep = {'libqcocoa.dylib','libqoffscreen.dylib','libqminimal.dylib',
        'libqjpeg.dylib','libqgif.dylib','libqico.dylib',
        'qwindows.dll','qoffscreen.dll','qminimal.dll','qjpeg.dll','qgif.dll','qico.dll'}
binaries = [(src,dest) for src,dest in binaries if Path(src).name in keep]
hiddenimports = [name for name in hiddenimports if not any(part in name for part in ('Pdf','Qml','Quick','VirtualKeyboard','Svg'))]

"""Launch the packaged simulator with native Cocoa and no TV network traffic."""
import os
import subprocess
import tempfile
from pathlib import Path
for arch in ['arm64','x86_64']:
    root=Path(f'build/package-stage-{arch}.txt').read_text().strip()
    app=Path(root)/'stage'/'LG webOS Region Changer.app'
    binary=app/'Contents/MacOS/LG webOS Region Changer'
    directory=tempfile.mkdtemp(prefix='region-native-smoke-')
    env=dict(os.environ)
    env.pop('QT_QPA_PLATFORM',None)
    env.pop('QT_QPA_PLATFORM_PLUGIN_PATH',None)
    result=subprocess.run(['arch','-'+arch,str(binary),'--demo','--smoke'],env=env,cwd=directory,timeout=30,capture_output=True,text=True)
    Path(f'build/smoke-{arch}.log').write_text(result.stdout+result.stderr)
    if result.returncode: raise RuntimeError(f'{arch} app exited {result.returncode}')
    preview=Path(directory)/'build/gui-preview.png'
    assert preview.exists()
    Path(f'build/gui-native-{arch}.png').write_bytes(preview.read_bytes())
    print(arch,'native Cocoa simulator launch and screenshot passed',flush=True)

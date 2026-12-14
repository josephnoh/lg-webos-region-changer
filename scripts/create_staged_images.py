"""Finish already staged images when disk-image access is granted separately."""
import subprocess
from pathlib import Path
for arch in ['arm64','x86_64']:
    root=Path(f'build/package-stage-{arch}.txt').read_text().strip()
    stage=Path(root)/'stage'
    assert stage.is_dir()
    output=Path('/private/tmp')/f'LG-webOS-Region-Changer-0.1.1-{arch}.dmg'
    subprocess.run(['hdiutil','create','-volname','LG webOS Region Changer','-srcfolder',str(stage),'-ov','-format','UDZO',str(output)],check=True)
    app=stage/'LG webOS Region Changer.app'
    subprocess.run(['codesign','--verify','--deep','--strict',str(app)],check=True)
    subprocess.run(['ditto','-c','-k','--keepParent','--norsrc',str(app),str(output.with_suffix('.app.zip'))],check=True)

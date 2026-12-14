"""Collect official unmodified Qt source license and attribution files for bundling."""
import io
import json
import tarfile
import subprocess
from pathlib import Path

for module in ['qtbase','qtsvg','qtimageformats']:
    url=f'https://codeload.github.com/qt/{module}/tar.gz/refs/tags/v6.10.1'
    blob=subprocess.run(['curl','-fL','--max-time','60',url],check=True,capture_output=True).stdout
    out=Path('licenses/Qt')/module
    count=0
    with tarfile.open(fileobj=io.BytesIO(blob),mode='r:gz') as archive:
        for member in archive.getmembers():
            path=Path(*Path(member.name).parts[1:])
            if not member.isfile() or '..' in path.parts: continue
            name=path.name.lower()
            if ('LICENSES' in path.parts or name.startswith(('license','copying','notice','copyright')) or name=='qt_attribution.json'):
                stream=archive.extractfile(member)
                target=out/path
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(stream.read())
                count+=1
    print(module,count,flush=True)
Path('licenses/Qt/SOURCES.json').write_text(json.dumps({'version':'6.10.1','modules':['qtbase','qtsvg','qtimageformats'],'upstream':'https://code.qt.io/qt/','modified':False},indent=2))

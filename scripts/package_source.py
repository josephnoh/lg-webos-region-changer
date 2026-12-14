"""Create a public-source archive from an explicit allowlist, excluding local state."""
import hashlib
import re
import zipfile
from pathlib import Path
roots=['region_changer','tests','scripts','docs','licenses','.github','screenshots']
files=[Path(p) for p in ['app.py','README.md','README_KR.md','README_EN.md','DISCLAIMER.md','LICENSE','THIRD_PARTY_NOTICES.md','SECURITY.md','CONTRIBUTING.md','CHANGELOG.md','requirements.txt','requirements-dev.txt','pyproject.toml','.gitignore','.gitattributes']]
for root in roots:
    files.extend(p for p in Path(root).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
patterns=[rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',rb'ssh-rsa [A-Za-z0-9+/]{100,}',rb'(?i)(?:[0-9a-f]{2}:){5}[0-9a-f]{2}']
for p in files:
    content=p.read_bytes()
    if any(re.search(pattern,content) for pattern in patterns):
        raise SystemExit('Potential sensitive value in '+str(p))
out=Path('dist/LG-webOS-Region-Changer-0.1.1-source.zip')
out.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files): z.write(p,'lg-webos-region-changer/'+str(p))
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert not any('/.venv' in n or '/backup-' in n or '/build/' in n or '/dist/' in n for n in z.namelist())
print('Source ZIP:',len(files),'allowlisted files; private-key/MAC patterns clear')
manifest=Path('dist/SHA256SUMS.txt')
manifest.write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name for p in sorted(Path('dist').glob('LG-webOS-Region-Changer-0.1.1-*')) if p.is_file() and p.suffix in ('.zip','.dmg'))+'\n')

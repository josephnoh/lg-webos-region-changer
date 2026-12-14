"""Check the staged public tree without printing potential secret values."""
import ipaddress
import re
import subprocess
from pathlib import Path

names=subprocess.run(['git','ls-files','--cached','-z'],check=True,capture_output=True).stdout.decode().split('\0')
files=[Path(n) for n in names if n]
if not files:
    raise SystemExit('No staged source files to inspect')
forbidden_parts={'.git','.venv','.venv-intel','.venv-public','build','dist','__pycache__','.pytest_cache'}
patterns={
    'private key': rb'-----BEGIN (?:RSA |OPENSSH |EC )?PRIVATE KEY-----',
    'GitHub credential': rb'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b',
    'SSH public key material': rb'ssh-(?:rsa|ed25519) [A-Za-z0-9+/]{100,}={0,3}',
    'personal path': rb'/(?:Users/[A-Za-z0-9_.-]+|home/(?!root/)[A-Za-z0-9_.-]+)/',
    'MAC address': rb'(?i)\b(?:[0-9a-f]{2}:){5}[0-9a-f]{2}\b',
}
failures=[]
for path in files:
    if forbidden_parts.intersection(path.parts) or path.suffix in ('.dmg','.key','.pem','.pyc','.log'):
        failures.append((str(path),'excluded local artifact')); continue
    if path.is_symlink(): failures.append((str(path),'symlink in public source')); continue
    if not path.is_file(): failures.append((str(path),'missing staged source')); continue
    if path.stat().st_size>5*1024*1024: failures.append((str(path),'oversized source artifact'))
    if path.suffix=='.png' or path.parts[0]=='licenses': continue
    data=path.read_bytes()
    for kind,pattern in patterns.items():
        # Scanner pattern declarations are not credentials.
        for match in re.finditer(pattern,data):
            line=data[:match.start()].count(b'\n')+1
            failures.append((f'{path}:{line}',kind))
    for match in re.finditer(rb'(?<![0-9.])(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?![0-9.])',data):
        try: ip=ipaddress.ip_address(match.group().decode())
        except ValueError: continue
        standard_prefix={0x0A000000:b'/8',0xAC100000:b'/12',0xC0A80000:b'/16'}.get(int(ip))
        if standard_prefix and data[match.end():].startswith(standard_prefix):
            continue  # RFC1918 network definitions, not device addresses.
        if ip.is_private and not (ip.is_loopback or ip.is_link_local or ip.is_unspecified or ip.is_reserved):
            # Invalid-host fixtures can contain no actual LAN targets.
            if path.parts[0]!='tests': failures.append((str(path),'private IPv4 literal'))
if failures:
    for path,kind in failures: print(path+': '+kind)
    raise SystemExit('Public source preflight failed; no values were printed')
print(f'Public source preflight passed: {len(files)} staged files; no detected credentials, personal paths or LAN targets')

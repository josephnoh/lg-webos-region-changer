"""SSH transport with explicitly approved SHA256 server identity."""
import base64
import hashlib
import ipaddress
import json
import os
import shlex
import socket
from pathlib import Path
import paramiko
from .core import SafetyError, READS, CONFIG


def fingerprint(key):
    return 'SHA256:' + base64.b64encode(hashlib.sha256(key.asbytes()).digest()).decode().rstrip('=')

def validate_host(host):
    ip = ipaddress.ip_address(host)
    if ip.version != 4 or not ip.is_private or ip.is_loopback or ip.is_multicast or ip.is_unspecified or ip.is_link_local:
        raise SafetyError('Enter a private LAN IPv4 address')
    return str(ip)


def probe(host, port, legacy=False):
    if legacy:
        from .legacy_ssh import probe_legacy
        return probe_legacy(host, port)
    with socket.create_connection((validate_host(host), port), timeout=5) as sock:
        t = paramiko.Transport(sock)
        try:
            t.start_client(timeout=5)
            return fingerprint(t.get_remote_server_key())
        finally:
            t.close()


def generate_key(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not path.exists():
        key = paramiko.RSAKey.generate(3072)
        # O_EXCL avoids replacing a key from another process.
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, 'w') as f:
            key.write_private_key(f)
    key = paramiko.RSAKey.from_private_key_file(str(path))
    pub = key.get_name() + ' ' + key.get_base64() + ' region-changer'
    return pub

class PinnedPolicy(paramiko.MissingHostKeyPolicy):
    def __init__(self, expected):
        self.expected = expected
    def missing_host_key(self, client, hostname, key):
        if fingerprint(key) != self.expected:
            raise SafetyError('SSH server fingerprint changed; connection blocked')

class SSH:
    def __init__(self, host, port, expected, key=None, password=None, legacy=False):
        self.host = validate_host(host)
        self.port = int(port)
        if not 1 <= self.port <= 65535:
            raise SafetyError('Invalid port')
        self.expected, self.key, self.password, self.legacy = expected, key, password, legacy
        self.client = None
        self._legacy_transport = None
        self.binding = hashlib.sha256(expected.encode()).hexdigest()

    def _legacy_backend(self):
        from .legacy_ssh import LegacySSH
        if self._legacy_transport is None:
            self._legacy_transport=LegacySSH(self.host,self.port,self.expected,self.key)
        self._legacy_transport.key=self.key
        return self._legacy_transport

    def reconnect(self):
        if self.legacy:
            return self._legacy_backend().reconnect()
        if self.client and self.client.get_transport() and self.client.get_transport().is_active():
            return
        self.close()
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(PinnedPolicy(self.expected))
        try:
            client.connect(self.host, port=self.port, username='root', password=self.password,
                           key_filename=str(self.key) if self.key else None, allow_agent=False,
                           look_for_keys=False, timeout=6, auth_timeout=6, banner_timeout=6)
            self.client = client
        except Exception:
            client.close()
            raise

    def close(self):
        if getattr(self,'_legacy_transport',None) is not None:
            self._legacy_transport.close()
            self._legacy_transport=None
        if self.client:
            self.client.close()
        self.client = None

    def run(self, command):
        if getattr(self,'legacy',False):
            return self._legacy_backend().run(command)
        try:
            self.reconnect()
            _, stdout, stderr = self.client.exec_command(command, timeout=12)
            out = stdout.read(1048577)
            stderr.read(4096)
            if len(out) > 1048576:
                raise SafetyError('Remote output exceeded safety limit')
            status = stdout.channel.recv_exit_status()
        except (paramiko.SSHException, EOFError, OSError) as exc:
            raise ConnectionError('SSH connection interrupted') from exc
        if status == -1:
            raise ConnectionError('SSH channel closed before completion')
        if status != 0:
            raise SafetyError('Remote read/command failed (details omitted for privacy)')
        return out.decode('utf-8', errors='strict')

    def luna(self, method, args):
        allowed = {v[0] for v in READS.values()} | {'com.webos.service.config/setConfigs','com.webos.service.sdx/setCountrySettingByManual'}
        if method not in allowed:
            raise SafetyError('Luna method blocked')
        out = self.run('luna-send -n 1 -f ' + shlex.quote('luna://' + method) + ' ' + shlex.quote(json.dumps(args, separators=(',',':'))))
        try:
            data = json.loads(out)
        except ValueError:
            raise SafetyError('Invalid Luna JSON') from None
        if not isinstance(data,dict) or data.get('returnValue') is not True:
            if method in {v[0] for v in READS.values()}:
                raise ConnectionError('Read service is not ready')
            raise SafetyError('Luna request rejected')
        return data

    def register_key(self, public_key, path):
        # Only an authenticated root connection can append an app-generated public key.
        if self.run('id -u').strip() != '0':
            raise SafetyError('Root access required')
        if path not in ('/var/luna/preferences/webosbrew_authorized_keys', '/home/root/.ssh/authorized_keys'):
            raise SafetyError('Unsupported authorized key location')
        if not public_key.startswith('ssh-rsa ') or '\n' in public_key:
            raise SafetyError('Invalid generated public key')
        q = shlex.quote
        directory = str(Path(path).parent)
        command = 'umask 077; mkdir -p ' + q(directory) + ' && touch ' + q(path) + ' && (grep -qxF ' + q(public_key) + ' ' + q(path) + ' || printf "\\n%s\\n" ' + q(public_key) + ' >> ' + q(path) + ') && chmod 600 ' + q(path)
        self.run(command)

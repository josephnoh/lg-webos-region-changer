"""Legacy compatibility checks use mocked processes, never TV/network access."""
import base64
import hashlib
from pathlib import Path
import stat
import struct
import subprocess
from types import SimpleNamespace

import paramiko
import pytest

from region_changer import legacy_ssh as legacy
from region_changer.core import SafetyError


def rsa_blob(marker=1):
    def field(value):
        return struct.pack('>I', len(value)) + value
    # A public-key wire fixture, not a private key or an actual server identity.
    modulus = b'\0\x80' + b'\x21' * 126 + bytes([marker])
    return field(b'ssh-rsa') + field(b'\x01\0\x01') + field(modulus)


BLOB = rsa_blob()
ENCODED = base64.b64encode(BLOB)
SCAN = b'192.168.1.20 ssh-rsa ' + ENCODED + b'\n'
PIN = 'SHA256:' + base64.b64encode(hashlib.sha256(BLOB).digest()).decode().rstrip('=')


@pytest.fixture
def key(tmp_path):
    path = tmp_path / 'existing_key'
    path.write_text('private contents must never be read by this backend')
    path.chmod(0o600)
    return path


@pytest.fixture
def tools(monkeypatch):
    monkeypatch.setattr(legacy, '_tools', lambda: None)


@pytest.mark.parametrize('host,port', [
    ('8.8.8.8', 22), ('127.0.0.1', 22), ('169.254.1.2', 22),
    ('192.0.2.1', 22), ('240.1.2.3', 22), ('::1', 22),
    ('192.168.1.2; echo secret', 22), ('192.168.1.2', 0),
    ('192.168.1.2', 65536), ('192.168.1.2', True),
])
def test_rejects_non_lan_or_invalid_port(host, port):
    with pytest.raises(SafetyError):
        legacy.probe_legacy(host, port)


def test_platform_tools_and_existing_key_required(monkeypatch, key):
    monkeypatch.setattr(legacy.sys, 'platform', 'linux')
    with pytest.raises(SafetyError, match='macOS'):
        legacy.LegacySSH('192.168.1.20', 22, PIN, key)
    monkeypatch.setattr(legacy.sys, 'platform', 'darwin')
    monkeypatch.setattr(legacy.os, 'access', lambda *args: False)
    with pytest.raises(SafetyError, match='/usr/bin/ssh'):
        legacy.probe_legacy('192.168.1.20', 22)
    monkeypatch.setattr(legacy, '_tools', lambda: None)
    with pytest.raises(SafetyError, match='existing private key'):
        legacy.LegacySSH('192.168.1.20', 22, PIN, None)
    with pytest.raises(SafetyError, match='approved SHA256'):
        legacy.LegacySSH('192.168.1.20', 22, 'unapproved', key)


def test_probe_only_scans_rsa_without_authentication(tools, monkeypatch):
    calls = []
    monkeypatch.setattr(legacy, '_execute', lambda args, limit: (calls.append((args, limit)) or (0, SCAN)))
    assert legacy.probe_legacy('192.168.1.20', 22) == PIN
    assert calls == [([legacy.KEYSCAN, '-T', '12', '-t', 'rsa', '-p', '22', '192.168.1.20'], legacy.SCAN_LIMIT)]


@pytest.mark.parametrize('output', [b'', b'# comment only\n', b'host ssh-ed25519 secret\n',
                                    b'host ssh-rsa secret\n', SCAN + b'host ssh-rsa ' + base64.b64encode(rsa_blob(3))])
def test_invalid_or_ambiguous_scan_is_private(tools, monkeypatch, output):
    monkeypatch.setattr(legacy, '_execute', lambda *args: (0, output))
    with pytest.raises(SafetyError) as error:
        legacy.probe_legacy('192.168.1.20', 22)
    assert 'secret' not in str(error.value)


def test_changed_pin_blocks_authentication(tools, monkeypatch, key):
    calls = []
    monkeypatch.setattr(legacy, '_execute', lambda *args: (calls.append(args[0]) or (0, SCAN)))
    other_pin = 'SHA256:' + base64.b64encode(b'x' * 32).decode().rstrip('=')
    client = legacy.LegacySSH('192.168.1.20', 22, other_pin, key)
    with pytest.raises(SafetyError, match='fingerprint changed'):
        client.run('id -u')
    assert [call[0] for call in calls] == [legacy.KEYSCAN]
    assert client._known_hosts is None


@pytest.mark.skipif(not hasattr(legacy.os, 'O_NOFOLLOW'), reason='POSIX secure temporary-file contract; the legacy backend is macOS-only')
@pytest.mark.parametrize('port,host_field', [(22, '192.168.1.20'), (9922, '[192.168.1.20]:9922')])
def test_pinned_trust_flags_regeneration_and_writable_key(tools, monkeypatch, key, tmp_path, port, host_field):
    before = (paramiko.Transport._preferred_keys, paramiko.Transport._preferred_pubkeys)
    calls, paths = [], []
    def execute(args, output_limit=legacy.OUTPUT_LIMIT):
        calls.append(args)
        if args[0] == legacy.KEYSCAN:
            return 0, SCAN
        # Test the actual trust file before mocked authentication is attempted.
        trust = Path(next(value.split('=', 1)[1] for value in args if value.startswith('UserKnownHostsFile=')))
        assert trust.read_bytes() == host_field.encode() + b' ssh-rsa ' + ENCODED + b'\n'
        assert stat.S_IMODE(trust.stat().st_mode) == 0o600
        assert stat.S_IMODE(trust.parent.stat().st_mode) == 0o700
        paths.append(trust)
        for flag in ('BatchMode=yes', 'IdentitiesOnly=yes', 'IdentityAgent=none',
                     'StrictHostKeyChecking=yes', 'GlobalKnownHostsFile=/dev/null',
                     'PasswordAuthentication=no', 'KbdInteractiveAuthentication=no',
                     'HostKeyAlgorithms=+ssh-rsa', 'PubkeyAcceptedAlgorithms=+ssh-rsa',
                     'ClearAllForwardings=yes', 'ForwardAgent=no', 'ForwardX11=no',
                     'ControlMaster=no', 'ControlPath=none', 'ProxyCommand=none',
                     'ProxyJump=none', 'ConnectTimeout=12', 'UpdateHostKeys=no'):
            assert flag in args
        assert args[:4] == [legacy.SSH, '-F', '/dev/null', '-T']
        assert args[-3:] == ['--', '192.168.1.20', 'id -u']
        assert args[args.index('-i') + 1] == str(client.key.resolve())
        return 0, b'0\n'
    monkeypatch.setattr(legacy, '_execute', execute)
    client = legacy.LegacySSH('192.168.1.20', port, PIN, key)
    assert client.run('id -u') == '0\n'
    second = tmp_path / 'other_key'
    second.write_text('another private fixture')
    client.key = second
    assert client.run('id -u') == '0\n'
    assert paths[0] != paths[1] and not paths[0].exists()
    client.close()
    client.close()
    assert not paths[1].exists()
    assert before == (paramiko.Transport._preferred_keys, paramiko.Transport._preferred_pubkeys)


@pytest.mark.skipif(not hasattr(legacy.os, 'O_NOFOLLOW'), reason='POSIX secure temporary-file contract; the legacy backend is macOS-only')
def test_server_change_after_scan_still_uses_strict_pin(tools, monkeypatch, key):
    def execute(args, *unused):
        if args[0] == legacy.KEYSCAN:
            return 0, SCAN
        assert 'StrictHostKeyChecking=yes' in args
        assert 'UpdateHostKeys=no' in args
        return 255, b''  # OpenSSH refuses the replacement server key.
    monkeypatch.setattr(legacy, '_execute', execute)
    client = legacy.LegacySSH('192.168.1.20', 22, PIN, key)
    with pytest.raises(ConnectionError, match='interrupted or authentication failed'):
        client.run('id -u')
    client.close()


class Pipe:
    def __init__(self, number):
        self.number, self.closed = number, False
    def fileno(self):
        return self.number
    def close(self):
        self.closed = True


class Process:
    def __init__(self, timeout=False):
        self.stdout, self.stderr = Pipe(101), Pipe(102)
        self.killed, self.waited, self.timeout = False, False, timeout
    def poll(self):
        return None
    def kill(self):
        self.killed = True
    def wait(self, timeout):
        self.waited = True
        if self.timeout and not self.killed:
            raise subprocess.TimeoutExpired('SECRET_KEY_PATH', timeout, output=b'SECRET')
        return 0


class Selector:
    def __init__(self):
        self.entries = {}
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass
    def register(self, pipe, events, data):
        self.entries[pipe] = SimpleNamespace(fileobj=pipe, data=data)
    def unregister(self, pipe):
        del self.entries[pipe]
    def get_map(self):
        return self.entries
    def select(self, timeout):
        assert 0 < timeout <= 12
        return [(entry, None) for entry in list(self.entries.values())]


def mocked_pipes(monkeypatch, stdout=b'0\n', stderr=b'', timeout=False):
    process = Process(timeout)
    captured = {}
    pending = {101: stdout, 102: stderr}
    def popen(args, **kwargs):
        captured.update(kwargs)
        captured['args'] = args
        return process
    def read(number, size):
        chunk, pending[number] = pending[number][:size], pending[number][size:]
        return chunk
    monkeypatch.setattr(legacy.subprocess, 'Popen', popen)
    monkeypatch.setattr(legacy.selectors, 'DefaultSelector', Selector)
    monkeypatch.setattr(legacy.os, 'read', read)
    return process, captured


def test_bounded_process_environment_and_timeout(monkeypatch):
    monkeypatch.setenv('SSH_AUTH_SOCK', 'SECRET_AGENT')
    monkeypatch.setenv('SSH_ASKPASS', 'SECRET_ASKPASS')
    process, captured = mocked_pipes(monkeypatch)
    assert legacy._execute([legacy.SSH, 'fixed']) == (0, b'0\n')
    assert captured['stdin'] == subprocess.DEVNULL and captured['close_fds'] is True
    assert captured['env']['SSH_ASKPASS_REQUIRE'] == 'never'
    assert captured['env']['SSH_ASKPASS'] == '/usr/bin/false'
    assert 'SSH_AUTH_SOCK' not in captured['env']
    assert 'SECRET' not in repr(captured)
    assert process.waited and not process.killed
    assert process.stdout.closed and process.stderr.closed
    process, _ = mocked_pipes(monkeypatch, timeout=True)
    with pytest.raises(ConnectionError, match='timed out') as error:
        legacy._execute([legacy.SSH, 'SECRET_COMMAND'])
    assert 'SECRET' not in str(error.value) and error.value.__cause__ is None
    assert process.killed and process.waited


@pytest.mark.parametrize('stdout,stderr,limit', [(b'SECRET', b'', 3), (b'', b'S' * 4097, 1024)])
def test_stream_limits_kill_and_reap_without_exposing_output(monkeypatch, stdout, stderr, limit):
    process, _ = mocked_pipes(monkeypatch, stdout, stderr)
    with pytest.raises(SafetyError, match='safety limit') as error:
        legacy._execute([legacy.SSH, 'fixed'], limit)
    assert 'SECRET' not in str(error.value)
    assert process.killed and process.waited
    assert process.stdout.closed and process.stderr.closed

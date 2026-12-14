"""Opt-in macOS OpenSSH compatibility without changing Paramiko algorithms.

The caller supplies an approved fingerprint and existing private key. This
module never generates/registers keys or decides which remote commands to run.
"""
import base64
import hashlib
import hmac
import ipaddress
import os
from pathlib import Path
import selectors
import subprocess
import sys
import tempfile
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from .core import SafetyError

SSH = '/usr/bin/ssh'
KEYSCAN = '/usr/bin/ssh-keyscan'
TIMEOUT = 12
OUTPUT_LIMIT = 1048576
ERROR_LIMIT = 4096
SCAN_LIMIT = 65536


def _target(host, port):
    try:
        address = ipaddress.ip_address(host)
        valid = (address.version == 4 and any(address in ipaddress.ip_network(network)
                 for network in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))
        if not valid or isinstance(port, bool):
            raise ValueError
        number = int(port)
        if str(number) != str(port) or not 1 <= number <= 65535:
            raise ValueError
    except (TypeError, ValueError):
        raise SafetyError('Enter a private LAN IPv4 address and valid SSH port') from None
    return str(address), number


def _tools():
    if sys.platform != 'darwin':
        raise SafetyError('Legacy SSH requires macOS and its built-in OpenSSH tools')
    if not all(Path(path).is_file() and os.access(path, os.X_OK) for path in (SSH, KEYSCAN)):
        raise SafetyError('Legacy SSH requires /usr/bin/ssh and /usr/bin/ssh-keyscan')


def _environment():
    # Do not inherit askpass, agent, provider or injected-library variables.
    return {'PATH': '/usr/bin:/bin', 'LANG': 'C', 'LC_ALL': 'C',
            'SSH_ASKPASS_REQUIRE': 'never', 'SSH_ASKPASS': '/usr/bin/false'}


def _stop(process):
    try:
        if process.poll() is None:
            process.kill()
        process.wait(timeout=2)
    except (OSError, subprocess.SubprocessError):
        pass


def _execute(arguments, output_limit=OUTPUT_LIMIT):
    """Read both pipes concurrently, bounding memory before the process exits."""
    try:
        process = subprocess.Popen(arguments, stdin=subprocess.DEVNULL,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   env=_environment(), close_fds=True)
    except (OSError, subprocess.SubprocessError):
        raise SafetyError('Could not start the macOS SSH tool') from None
    completed = False
    buffers = {'stdout': bytearray(), 'stderr': bytearray()}
    limits = {'stdout': output_limit, 'stderr': ERROR_LIMIT}
    deadline = time.monotonic() + TIMEOUT
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ, 'stdout')
            selector.register(process.stderr, selectors.EVENT_READ, 'stderr')
            while selector.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise subprocess.TimeoutExpired('legacy SSH', TIMEOUT)
                for entry, _ in selector.select(remaining):
                    name = entry.data
                    size = min(65536, limits[name] - len(buffers[name]) + 1)
                    chunk = os.read(entry.fileobj.fileno(), size)
                    if not chunk:
                        selector.unregister(entry.fileobj)
                        continue
                    buffers[name].extend(chunk)
                    if len(buffers[name]) > limits[name]:
                        raise SafetyError('SSH output exceeded the safety limit')
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired('legacy SSH', TIMEOUT)
            status = process.wait(timeout=remaining)
            completed = True
            return status, bytes(buffers['stdout'])
    except subprocess.TimeoutExpired:
        raise ConnectionError('Legacy SSH operation timed out') from None
    except (OSError, subprocess.SubprocessError):
        raise ConnectionError('Legacy SSH connection interrupted') from None
    finally:
        if not completed:
            _stop(process)
        process.stdout.close()
        process.stderr.close()


def _scan(host, port):
    status, output = _execute([KEYSCAN, '-T', str(TIMEOUT), '-t', 'rsa',
                               '-p', str(port), host], SCAN_LIMIT)
    if status != 0:
        raise ConnectionError('Could not read the legacy SSH server identity')
    keys = set()
    try:
        for line in output.splitlines():
            if not line.strip() or line.lstrip().startswith(b'#'):
                continue
            fields = line.split()
            if len(fields) != 3 or fields[1] != b'ssh-rsa':
                raise ValueError
            blob = base64.b64decode(fields[2], validate=True)
            encoded = base64.b64encode(blob)
            key = serialization.load_ssh_public_key(b'ssh-rsa ' + encoded)
            if not isinstance(key, rsa.RSAPublicKey):
                raise ValueError
            keys.add(encoded)
        if len(keys) != 1:
            raise ValueError
    except (TypeError, ValueError):
        raise SafetyError('Invalid or ambiguous RSA server identity') from None
    encoded = keys.pop()
    digest = hashlib.sha256(base64.b64decode(encoded)).digest()
    fingerprint = 'SHA256:' + base64.b64encode(digest).decode('ascii').rstrip('=')
    return fingerprint, encoded


def probe_legacy(host, port):
    """Read an RSA host fingerprint without authenticating or running a command."""
    host, port = _target(host, port)
    _tools()
    return _scan(host, port)[0]


class LegacySSH:
    def __init__(self, host, port, expected, key):
        self.host, self.port = _target(host, port)
        _tools()
        try:
            if (not isinstance(expected, str) or not expected.startswith('SHA256:')
                    or len(expected) != 50
                    or len(base64.b64decode(expected[7:] + '=', validate=True)) != 32):
                raise ValueError
        except (TypeError, ValueError):
            raise SafetyError('An approved SHA256 SSH fingerprint is required') from None
        self.expected = expected
        self.key = key  # Intentionally writable; every run validates the current key.
        self.binding = hashlib.sha256(expected.encode()).hexdigest()
        self._temporary = None
        self._known_hosts = None
        self._key_path()

    def _key_path(self):
        try:
            path = Path(self.key).expanduser().resolve(strict=True)
            if not path.is_file() or not os.access(path, os.R_OK):
                raise ValueError
        except (OSError, TypeError, ValueError):
            raise SafetyError('Legacy SSH requires a readable existing private key; passwords and agents are unavailable') from None
        return str(path)

    def reconnect(self):
        # Each command gets a fresh private trust file, never a user's SSH file.
        self.close()
        _tools()
        self._key_path()
        actual, encoded = _scan(self.host, self.port)
        if not hmac.compare_digest(actual, self.expected):
            raise SafetyError('SSH server fingerprint changed; connection blocked')
        temporary = tempfile.TemporaryDirectory(prefix='region-ssh-', ignore_cleanup_errors=True)
        try:
            os.chmod(temporary.name, 0o700)
            path = Path(temporary.name) / 'known_hosts'
            descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
            host = self.host if self.port == 22 else f'[{self.host}]:{self.port}'
            with os.fdopen(descriptor, 'wb') as stream:
                stream.write(host.encode('ascii') + b' ssh-rsa ' + encoded + b'\n')
            self._temporary, self._known_hosts = temporary, path
        except OSError:
            temporary.cleanup()
            raise SafetyError('Could not prepare the private SSH trust file') from None

    def _arguments(self, command):
        options = (
            'BatchMode=yes', 'IdentitiesOnly=yes', 'IdentityAgent=none',
            'PreferredAuthentications=publickey', 'PubkeyAuthentication=yes',
            'PasswordAuthentication=no', 'KbdInteractiveAuthentication=no',
            'NumberOfPasswordPrompts=0', 'AddKeysToAgent=no',
            'StrictHostKeyChecking=yes', f'UserKnownHostsFile={self._known_hosts}',
            'GlobalKnownHostsFile=/dev/null', 'KnownHostsCommand=none',
            'VerifyHostKeyDNS=no', 'UpdateHostKeys=no',
            'HostKeyAlgorithms=+ssh-rsa', 'PubkeyAcceptedAlgorithms=+ssh-rsa',
            'ForwardAgent=no', 'ForwardX11=no', 'ClearAllForwardings=yes',
            'ControlMaster=no', 'ControlPath=none', 'ControlPersist=no',
            'ProxyCommand=none', 'ProxyJump=none', 'PermitLocalCommand=no',
            'RequestTTY=no', 'ConnectTimeout=12', 'ConnectionAttempts=1',
        )
        arguments = [SSH, '-F', '/dev/null', '-T']
        for option in options:
            arguments.extend(('-o', option))
        arguments.extend(('-p', str(self.port), '-l', 'root', '-i', self._key_path(),
                          '--', self.host, command))
        return arguments

    def run(self, command):
        if not isinstance(command, str) or not command or '\0' in command or len(command) > 65536:
            raise SafetyError('Invalid remote command')
        self.reconnect()
        status, output = _execute(self._arguments(command))
        if status == 255:
            raise ConnectionError('Legacy SSH connection interrupted or authentication failed')
        if status != 0:
            raise SafetyError('Legacy SSH authentication or remote command failed (details omitted for privacy)')
        try:
            return output.decode('utf-8', errors='strict')
        except UnicodeDecodeError:
            raise SafetyError('Invalid text returned by legacy SSH') from None

    def close(self):
        temporary, self._temporary = self._temporary, None
        self._known_hosts = None
        if temporary is not None:
            temporary.cleanup()

"""Strict, allowlisted Luna operations and durable recovery journal."""
import json
import os
import re
import secrets
import time
from dataclasses import dataclass, asdict
from pathlib import Path
import xml.etree.ElementTree as ET

CONFIG = 'tv.model.languageCountrySel'
SUPPORTED = ('65SK9000PUA', '4.4.3', '05.50.70')
READS = {
    'config': ('com.webos.service.config/getConfigs', {'configNames': [CONFIG]}),
    'settings': ('com.webos.settingsservice/getSystemSettings', {'category': 'option', 'keys': ['smartServiceCountryCode2', 'smartServiceCountryCode3']}),
    'headers': ('com.webos.service.sdx/getHttpHeaderForServiceRequest', {}),
    'info': ('com.webos.service.tv.systemproperty/getSystemInfo', {'keys': ['modelName', 'firmwareVersion']}),
}
class SafetyError(Exception):
    pass

@dataclass(frozen=True)
class Device:
    model: str
    webos: str
    firmware: str
    root: bool
    @property
    def supported(self):
        return (self.model, self.webos, self.firmware) == SUPPORTED

@dataclass(frozen=True)
class Country:
    group: str
    code2: str
    code3: str
    name: str = ''
    def validate(self):
        if not all(re.fullmatch(r'[A-Z][A-Z0-9]{1,3}', v) for v in (self.group, self.code2, self.code3)):
            raise SafetyError('Invalid country code')
        return self

def countries(xml):
    if len(xml) > 1024 * 1024 or '<!DOCTYPE' in xml or '<!ENTITY' in xml:
        raise SafetyError('Invalid country XML')
    result = []
    for g in ET.fromstring(xml).iter('group'):
        for c in g.findall('country'):
            result.append(Country(g.attrib['code'], c.attrib['code2'], c.attrib['code3'], c.attrib.get('fullname', '')).validate())
    if not result:
        raise SafetyError('No country table')
    return result

def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    fd = os.open(tmp, os.O_CREAT | os.O_TRUNC | os.O_WRONLY, 0o600)
    with os.fdopen(fd, 'w') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)

class Engine:
    def __init__(self, transport, data_dir, log=lambda s: None, timeout=180, pause=time.sleep):
        self.t = transport
        self.data_dir = Path(data_dir)
        self.log = log
        self.timeout = timeout
        self.pause = pause

    def read(self, name):
        method, args = READS[name]
        return self.t.luna(method, args)

    def inspect(self):
        root = self.t.run('id -u').strip() == '0'
        info = self.read('info')
        try:
            release = self.t.run('cat /etc/webos-release')
        except SafetyError:
            release = ''
        match = re.search(r'WEBOS_(?:BUILD_)?VERSION\s*=\s*["\x27]?([0-9]+\.[0-9]+\.[0-9]+)', release)
        if not match:
            release = self.t.run('nyx-cmd OSInfo query webos_release').strip()
            match = re.fullmatch(r'([0-9]+\.[0-9]+\.[0-9]+)', release)
        d = Device(info.get('modelName', ''), match.group(1) if match else '', info.get('firmwareVersion', ''), root)
        return d, self.snapshot()

    def snapshot(self):
        c, s, h = self.read('config'), self.read('settings'), self.read('headers')
        state = {'group': c.get('configs', {}).get(CONFIG),
                 'code2': s.get('settings', {}).get('smartServiceCountryCode2'),
                 'code3': s.get('settings', {}).get('smartServiceCountryCode3'),
                 'host': h.get('HOST'), 'sdxCountry': h.get('X-Device-Country'),
                 'sdxGroup': h.get('X-Device-Country-Group')}
        if not all(isinstance(v, str) and v for v in state.values()):
            raise SafetyError('Incomplete country snapshot')
        Country(state['group'], state['code2'], state['code3']).validate()
        return state

    def table(self):
        return countries(self.t.run('cat /usr/palm/sdx/country_codes_v5.xml'))

    def backup(self):
        d, s = self.inspect()
        data = {'schema': 1, 'device': asdict(d), 'binding': self.t.binding,
                'original': s, 'phase': 'backed_up', 'created': time.time()}
        path = self.data_dir / ('backup-' + secrets.token_hex(8) + '.json')
        atomic_json(path, data)
        return path, data

    def check(self, d):
        if not d.supported or not d.root:
            raise SafetyError('Unsupported firmware/model/webOS or root unavailable; writes blocked')

    def verify(self, state, target):
        return (state['group'] == target.group and state['code2'] == target.code2 and
                state['code3'] == target.code3 and state['sdxCountry'] == target.code2 and
                state['sdxGroup'] == target.group and
                state['host'].lower() == (target.code2 + '.lgtvsdp.com').lower())

    def change(self, target, approved=False, restore=None):
        if not approved:
            raise SafetyError('Explicit confirmation required')
        d, current = self.inspect()
        self.check(d)
        table = self.table()
        target.validate()
        if (target.group, target.code2, target.code3) not in [(c.group,c.code2,c.code3) for c in table]:
            raise SafetyError('Country absent from TV table')
        # Only KR has user supplied successful change evidence. Original country restoration is experimental.
        if restore is None and (target.group,target.code2,target.code3) != ('KR','KR','KOR'):
            raise SafetyError('Only KR changes are validated')
        if restore:
            original = json.loads(Path(restore).read_text())
            if original.get('schema') != 1 or original.get('binding') != self.t.binding or original.get('device') != asdict(d):
                raise SafetyError('Backup identity mismatch')
            o = original['original']
            if (target.group,target.code2,target.code3) != (o['group'],o['code2'],o['code3']):
                raise SafetyError('Restore target mismatch')
        path, journal = self.backup()
        journal['target'] = asdict(target)
        journal['phase'] = 'config_pending'
        atomic_json(path, journal)
        self.log('Backup saved. Configd request starting.')
        try:
            try:
                self.t.luna('com.webos.service.config/setConfigs', {'configs': {CONFIG: target.group}})
            except (OSError, EOFError, TimeoutError):
                self.log('Configd connection interrupted; checking the applied group.')
            # Configd may reconfigure or reboot. Read before advancing to SDX, never replay writes.
            deadline = time.monotonic() + self.timeout
            while True:
                try:
                    self.t.reconnect()
                    fresh, observed = self.inspect()
                    self.check(fresh)
                    if fresh != d:
                        raise SafetyError('Device changed during reconnect')
                    if observed['group'] == target.group:
                        break
                except SafetyError:
                    raise
                except Exception:
                    pass
                if time.monotonic() >= deadline:
                    raise SafetyError('Configd group could not be verified; SDX not called')
                self.pause(3)
            journal['phase'] = 'sdx_pending'
            atomic_json(path, journal)
            try:
                self.t.luna('com.webos.service.sdx/setCountrySettingByManual',
                            {'code2': target.code2, 'code3': target.code3, 'type': 'smart',
                             'uniqueIndex': str(secrets.randbelow(900000000) + 100000000)})
            except (OSError, EOFError, TimeoutError):
                self.log('Connection interrupted. Reconnecting for read-only verification.')
        except Exception:
            journal['phase'] = 'failed_review_required'
            atomic_json(path, journal)
            raise
        journal['phase'] = 'verifying'
        atomic_json(path, journal)
        deadline = time.monotonic() + self.timeout
        consecutive = 0
        while time.monotonic() < deadline:
            try:
                self.t.reconnect()
                fresh, state = self.inspect()
                self.check(fresh)
                if fresh != d:
                    raise SafetyError('Device changed during reconnect')
                consecutive = consecutive + 1 if self.verify(state,target) else 0
                if consecutive >= 3:
                    journal['phase'] = 'verified'
                    journal['result'] = state
                    atomic_json(path, journal)
                    self.log('Country and SDX host verified in three consecutive reads.')
                    return path
            except SafetyError:
                raise
            except Exception:
                consecutive = 0
            self.pause(3)
        journal['phase'] = 'verification_failed'
        atomic_json(path, journal)
        raise SafetyError('Verification timed out. Backup preserved; inspect before restoring.')

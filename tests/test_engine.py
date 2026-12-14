import json
import os
from dataclasses import replace
import pytest
from region_changer.core import Engine,Country,Device,SafetyError,countries,CONFIG
from region_changer.demo import Demo
from region_changer.privacy import report

KR=Country('KR','KR','KOR')
class Recording(Demo):
    def __init__(self): super().__init__(); self.writes=[]; self.bad_info=False; self.denied=False; self.disconnect=False; self.bad_host=False
    def luna(self,method,args):
        if '/set' in method:
            self.writes.append((method,args))
            if self.denied: raise SafetyError('Rejected')
            result=super().luna(method,args)
            if self.disconnect and method.endswith('setCountrySettingByManual'): raise EOFError()
            return result
        result=super().luna(method,args)
        if self.bad_info and method.endswith('getSystemInfo'): result['firmwareVersion']='99.99.99'
        if self.bad_host and method.endswith('getHttpHeaderForServiceRequest'): result['HOST']='unexpected.example'
        return result

def engine(tmp_path,t=None,timeout=1): return Engine(t or Recording(),tmp_path,timeout=timeout,pause=lambda _:None)

def test_read_only_has_no_writes(tmp_path):
    e=engine(tmp_path); d,s=e.inspect(); assert d.supported; assert s['code2']=='US7'; assert not e.t.writes

def test_confirmation_required(tmp_path):
    e=engine(tmp_path)
    with pytest.raises(SafetyError): e.change(KR)
    assert not e.t.writes

def test_unsupported_blocks_before_backup(tmp_path):
    t=Recording(); t.bad_info=True; e=engine(tmp_path,t)
    with pytest.raises(SafetyError): e.change(KR,True)
    assert not t.writes; assert not list(tmp_path.glob('*.json'))

def test_root_required(tmp_path):
    t=Recording(); orig=t.run; t.run=lambda c:'1000' if c=='id -u' else orig(c)
    with pytest.raises(SafetyError): engine(tmp_path,t).change(KR,True)
    assert not t.writes

def test_backup_before_mutation_and_order(tmp_path):
    t=Recording(); orig=t.luna
    def luna(m,a):
        if '/set' in m:
            files=list(tmp_path.glob('*.json')); assert files
            assert json.loads(files[0].read_text())['original']['code2']=='US7'
        return orig(m,a)
    t.luna=luna; p=engine(tmp_path,t).change(KR,True)
    j=json.loads(p.read_text()); assert j['phase']=='verified'
    assert j['original']['group']=='US'; assert len(t.writes)==2
    assert t.writes[0][1]=={'configs':{CONFIG:'KR'}}
    assert t.writes[1][1]['uniqueIndex']!='1234'
    if os.name!='nt': assert (p.stat().st_mode&0o777)==0o600

def test_disconnect_never_repeats_write(tmp_path):
    t=Recording(); t.disconnect=True
    assert json.loads(engine(tmp_path,t).change(KR,True).read_text())['phase']=='verified'
    assert len(t.writes)==2

def test_rejected_write_stops_sequence(tmp_path):
    t=Recording(); t.denied=True
    with pytest.raises(SafetyError): engine(tmp_path,t).change(KR,True)
    assert len(t.writes)==1
    assert json.loads(next(tmp_path.glob('*.json')).read_text())['phase']=='failed_review_required'

def test_wrong_server_fails_verification(tmp_path):
    t=Recording(); t.bad_host=True
    with pytest.raises(SafetyError): engine(tmp_path,t,timeout=.02).change(KR,True)
    assert len(t.writes)==2
    assert json.loads(next(tmp_path.glob('*.json')).read_text())['phase']=='verification_failed'

def test_restore_identity_and_original(tmp_path):
    e=engine(tmp_path); p=e.change(KR,True)
    result=e.change(Country('US','US7','US7'),True,restore=p)
    assert json.loads(result.read_text())['phase']=='verified'; assert e.t.code2=='US7'
    e.t.binding='another-tv'
    with pytest.raises(SafetyError): e.change(Country('US','US7','US7'),True,restore=p)

def test_arbitrary_country_and_injection_blocked(tmp_path):
    e=engine(tmp_path)
    for c in [Country('US','US7','US7'),Country('KR','KR;reboot','KOR'),Country('XX','XX','XXX')]:
        with pytest.raises(SafetyError): e.change(c,True)
    assert not e.t.writes

def test_xml_validation():
    assert countries(Demo().run('cat /usr/palm/sdx/country_codes_v5.xml'))[0]==Country('KR','KR','KOR','Korea')
    with pytest.raises(SafetyError): countries('<!DOCTYPE a><countries/>')
    with pytest.raises(SafetyError): countries('<countries/>')

def test_anonymous_export_is_allowlist():
    data=report(Device(*('65SK9000PUA','4.4.3','05.50.70'),True),{'group':'KR','code2':'KR','code3':'KOR','token':'SECRET','HOST':'PRIVATE'})
    assert 'SECRET' not in json.dumps(data); assert 'PRIVATE' not in json.dumps(data)
    assert 'model' not in data

def test_config_reboot_resumes_by_reading_before_sdx(tmp_path):
    t=Recording(); original=t.luna
    def luna(method,args):
        result=original(method,args)
        if method.endswith('setConfigs'): raise ConnectionResetError()
        return result
    t.luna=luna
    assert json.loads(engine(tmp_path,t).change(KR,True).read_text())['phase']=='verified'
    assert len(t.writes)==2

def test_incomplete_snapshot_blocks_writes(tmp_path):
    t=Recording(); original=t.luna
    def luna(method,args):
        result=original(method,args)
        if method.endswith('getHttpHeaderForServiceRequest'): result.pop('HOST')
        return result
    t.luna=luna
    with pytest.raises(SafetyError): engine(tmp_path,t).change(KR,True)
    assert not t.writes

def test_forged_restore_target_blocked(tmp_path):
    e=engine(tmp_path); p=e.change(KR,True); writes=len(e.t.writes)
    with pytest.raises(SafetyError): e.change(KR,True,restore=p)
    assert len(e.t.writes)==writes

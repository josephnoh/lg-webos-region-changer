"""In-memory simulator, clearly separated from the real SSH transport."""
from .core import CONFIG

class Demo:
    binding = 'simulator-only'
    def __init__(self):
        self.group, self.code2, self.code3 = 'US','US7','US7'
    def run(self, command):
        if command == 'id -u': return '0'
        if command == 'cat /etc/webos-release': return 'WEBOS_VERSION="4.4.3"'
        if command == 'cat /usr/palm/sdx/country_codes_v5.xml':
            return '<countries><group code="KR"><country fullname="Korea" code2="KR" code3="KOR"/></group><group code="US"><country fullname="Others" code2="US7" code3="US7"/></group></countries>'
        raise ValueError(command)
    def luna(self, method, args):
        if method.endswith('getSystemInfo'): return {'modelName':'65SK9000PUA','firmwareVersion':'05.50.70','returnValue':True}
        if method.endswith('getConfigs'): return {'configs':{CONFIG:self.group},'returnValue':True}
        if method.endswith('getSystemSettings'): return {'settings':{'smartServiceCountryCode2':self.code2,'smartServiceCountryCode3':self.code3},'returnValue':True}
        if method.endswith('getHttpHeaderForServiceRequest'): return {'HOST':self.code2+'.lgtvsdp.com','X-Device-Country':self.code2,'X-Device-Country-Group':self.group,'returnValue':True}
        if method.endswith('setConfigs'): self.group = args['configs'][CONFIG]
        elif method.endswith('setCountrySettingByManual'): self.code2, self.code3 = args['code2'],args['code3']
        return {'returnValue':True}
    def reconnect(self): pass
    def close(self): pass

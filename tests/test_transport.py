import os
import paramiko
import pytest
from region_changer.transport import generate_key,validate_host,PinnedPolicy,fingerprint,SSH
from region_changer.core import SafetyError

@pytest.mark.parametrize('host',['127.0.0.1','8.8.8.8','0.0.0.0','224.0.0.1','169.254.1.1','::1','-oProxyCommand=bad'])
def test_invalid_hosts(host):
    with pytest.raises((SafetyError,ValueError)): validate_host(host)

def test_key_unique_and_reused(tmp_path):
    p=tmp_path/'key'; pub=generate_key(p); assert pub==generate_key(p)
    assert pub!=generate_key(tmp_path/'other')
    if os.name!='nt': assert os.stat(p).st_mode&0o777==0o600

def test_host_pin_mismatch():
    key=paramiko.RSAKey.generate(1024)
    PinnedPolicy(fingerprint(key)).missing_host_key(None,'host',key)
    with pytest.raises(SafetyError): PinnedPolicy('wrong').missing_host_key(None,'host',key)

def test_luna_method_allowlist():
    ssh=object.__new__(SSH)
    with pytest.raises(SafetyError): ssh.luna('com.webos.service.any/deleteEverything',{})

def test_ssh_channel_loss_is_reconnectable():
    class Client:
        def exec_command(self,*a,**k): raise paramiko.SSHException('Channel closed')
    ssh=object.__new__(SSH); ssh.client=Client(); ssh.reconnect=lambda:None
    with pytest.raises(ConnectionError): ssh.run('id -u')

def test_read_not_ready_is_retryable_but_write_rejection_is_final():
    ssh=object.__new__(SSH); ssh.run=lambda command:'{"returnValue":false}'
    with pytest.raises(ConnectionError): ssh.luna('com.webos.service.config/getConfigs',{})
    with pytest.raises(SafetyError): ssh.luna('com.webos.service.config/setConfigs',{})

"""An unrelated/invalid SSDP sender must not abort discovery of a real LAN TV."""
from unittest.mock import patch
from region_changer.discovery import discover

class FakeSocket:
    def __enter__(self): return self
    def __exit__(self,*a): pass
    def settimeout(self,*a): pass
    def setsockopt(self,*a): pass
    def sendto(self,*a): pass
    def recvfrom(self,*a): return b'HTTP/1.1 200 OK\r\nSERVER: webos\r\n',('127.0.0.1',1900)

def test_invalid_ssdp_sender_is_ignored():
    with patch('region_changer.discovery.socket.socket',return_value=FakeSocket()), patch('region_changer.discovery.time.monotonic',side_effect=[0,0,10]):
        assert discover(timeout=1)==[]

"""Bounded SSDP search. Never fetch a URL supplied by an SSDP response."""
import socket
import time
from .transport import validate_host
from .core import SafetyError


def discover(timeout=4):
    found = set()
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP) as sock:
        sock.settimeout(.4)
        sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
        request = ('M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: "ssdp:discover"\r\nMX: 2\r\nST: urn:lge-com:service:webos-second-screen:1\r\n\r\n').encode()
        sock.sendto(request, ('239.255.255.250',1900))
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            try:
                data, addr = sock.recvfrom(8192)
                text = data.decode('utf-8',errors='ignore').lower()
                if 'webos' in text or 'lge' in text:
                    found.add(validate_host(addr[0]))
            except socket.timeout:
                continue
            except (ValueError, SafetyError):
                continue
    return sorted(found)

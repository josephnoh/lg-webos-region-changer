"""Export structured allowlisted diagnostics, never raw API responses."""
import platform
from . import __version__

def report(device=None, state=None, phase='idle'):
    return {'app': __version__, 'os': platform.system(), 'arch': platform.machine(),
            'supported': bool(device and device.supported),
            'root': bool(device and device.root),
            'phase': phase if phase in ('idle','verified','failed','read_only') else 'idle',
            'region': {k: state.get(k) for k in ('group','code2','code3')} if state else {}}

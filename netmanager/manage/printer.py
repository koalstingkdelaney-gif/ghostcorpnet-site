"""Read an owned printer's status.

Tries a plain HTTP GET of the printer's web page (many printers expose status
there) and reports reachability. SNMP/IPP status can be added; this keeps to
no-dependency, read-only checks on devices the user owns.
"""
from __future__ import annotations

import socket

from ..models import Device
from ..scope import Scope


def _http_reachable(ip: str, port: int, timeout: float = 1.5) -> bool:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        ok = s.connect_ex((ip, port)) == 0
        s.close()
        return ok
    except Exception:
        return False


def printer_status(device: Device, scope: Scope) -> dict:
    """Return a small status summary for an owned printer."""
    scope.require(ip=device.ip, mac=device.mac, action="query")
    web = _http_reachable(device.ip, 80) or _http_reachable(device.ip, 443)
    ipp = _http_reachable(device.ip, 631)
    raw = _http_reachable(device.ip, 9100)
    online = web or ipp or raw
    return {
        "ip": device.ip,
        "vendor": device.vendor or "unknown",
        "online": online,
        "web_admin": web,
        "ipp": ipp,
        "raw_9100": raw,
        "admin_url": f"http://{device.ip}/" if web else None,
    }

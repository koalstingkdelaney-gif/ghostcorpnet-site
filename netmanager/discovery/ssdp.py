"""SSDP / UPnP discovery.

Sends the standard SSDP M-SEARCH multicast and reads the replies. This is how
smart TVs, routers, media servers and many IoT devices announce themselves. We
only read the advertised location/server strings; we do not call any UPnP control
actions here.
"""
from __future__ import annotations

import socket
import time

from ..models import Device, Service

_MSEARCH = (
    "M-SEARCH * HTTP/1.1\r\n"
    "HOST: 239.255.255.250:1900\r\n"
    'MAN: "ssdp:discover"\r\n'
    "MX: 2\r\n"
    "ST: ssdp:all\r\n"
    "\r\n"
).encode()


def parse_response(raw: str, ip: str) -> Device:
    """Pure function: turn one SSDP HTTP-ish reply into a Device."""
    headers = {}
    for line in raw.split("\r\n")[1:]:
        if ":" in line:
            k, _, v = line.partition(":")
            headers[k.strip().upper()] = v.strip()
    server = headers.get("SERVER", "")
    st = headers.get("ST", "") or headers.get("NT", "")
    location = headers.get("LOCATION", "")

    dtype = "unknown"
    low = (server + " " + st).lower()
    if "camera" in low or "onvif" in low:
        dtype = "camera"
    elif "internetgatewaydevice" in low or "router" in low:
        dtype = "router"
    elif "mediarenderer" in low or "mediaserver" in low or "dlna" in low:
        dtype = "media"
    elif "printer" in low:
        dtype = "printer"

    dev = Device(ip=ip, device_type=dtype, last_seen=time.time())
    dev.add_service(Service(name="UPnP", source="ssdp",
                            detail=(server or st)[:120] + (f" @ {location}" if location else "")))
    return dev


def discover(timeout: float = 3.0) -> list[Device]:
    """Live SSDP discovery. Returns [] if the socket can't be opened."""
    found: dict[str, Device] = {}
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(timeout)
        sock.sendto(_MSEARCH, ("239.255.255.250", 1900))
    except Exception:
        return []

    end = time.time() + timeout
    try:
        while time.time() < end:
            try:
                data, addr = sock.recvfrom(65535)
            except socket.timeout:
                break
            except Exception:
                break
            dev = parse_response(data.decode("utf-8", "replace"), addr[0])
            if dev.key in found:
                for s in dev.services:
                    found[dev.key].add_service(s)
            else:
                found[dev.key] = dev
    finally:
        sock.close()
    return list(found.values())

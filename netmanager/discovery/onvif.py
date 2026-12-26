"""ONVIF camera probe.

ONVIF cameras answer a standard WS-Discovery multicast probe. We send the probe
and read the XMLAddresses the cameras return. This only identifies cameras; it
does not log in or pull video. Viewing a stream happens later, in manage/camera.py,
and only for cameras the user owns and has given credentials for.
"""
from __future__ import annotations

import re
import socket
import time
import uuid

from ..models import Device, Service

_WS_DISCOVERY_ADDR = ("239.255.255.250", 3702)


def _probe_message() -> bytes:
    msg_id = uuid.uuid4()
    return (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<e:Envelope xmlns:e="http://www.w3.org/2003/05/soap-envelope" '
        'xmlns:w="http://schemas.xmlsoap.org/ws/2004/08/addressing" '
        'xmlns:d="http://schemas.xmlsoap.org/ws/2005/04/discovery" '
        'xmlns:dn="http://www.onvif.org/ver10/network/wsdl">'
        "<e:Header>"
        f"<w:MessageID>uuid:{msg_id}</w:MessageID>"
        "<w:To e:mustUnderstand=\"true\">urn:schemas-xmlsoap-org:ws:2005:04:discovery</w:To>"
        "<w:Action e:mustUnderstand=\"true\">"
        "http://schemas.xmlsoap.org/ws/2005/04/discovery/Probe</w:Action>"
        "</e:Header>"
        "<e:Body><d:Probe><d:Types>dn:NetworkVideoTransmitter</d:Types></d:Probe></e:Body>"
        "</e:Envelope>"
    ).encode()


_XADDR_RE = re.compile(r"<[^>]*XAddrs>(.*?)</[^>]*XAddrs>", re.I | re.S)


def parse_probe_match(xml: str, ip: str) -> Device:
    """Pure function: extract camera service URL(s) from a ProbeMatch."""
    dev = Device(ip=ip, device_type="camera", last_seen=time.time())
    m = _XADDR_RE.search(xml)
    xaddrs = m.group(1).strip() if m else ""
    dev.add_service(Service(name="ONVIF", source="onvif", detail=xaddrs[:200]))
    return dev


def discover(timeout: float = 3.0) -> list[Device]:
    found: dict[str, Device] = {}
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(timeout)
        sock.sendto(_probe_message(), _WS_DISCOVERY_ADDR)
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
            if b"ProbeMatch" in data or b"NetworkVideoTransmitter" in data:
                dev = parse_probe_match(data.decode("utf-8", "replace"), addr[0])
                found[dev.key] = dev
    finally:
        sock.close()
    return list(found.values())

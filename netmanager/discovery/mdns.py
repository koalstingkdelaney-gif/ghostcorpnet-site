"""mDNS / Bonjour discovery via zeroconf.

We listen for the common service types that home/office gear advertises and turn
each record into a Device/Service. This is passive: zeroconf just joins the mDNS
multicast group and reads what devices broadcast about themselves.
"""
from __future__ import annotations

import socket
import time

from ..models import Device, Service

# Service types -> (device_type, human label)
MDNS_TYPES = {
    "_rtsp._tcp.local.": ("camera", "RTSP"),
    "_axis-video._tcp.local.": ("camera", "Axis camera"),
    "_ipp._tcp.local.": ("printer", "IPP (printer)"),
    "_ipps._tcp.local.": ("printer", "IPPS (printer)"),
    "_printer._tcp.local.": ("printer", "LPD printer"),
    "_pdl-datastream._tcp.local.": ("printer", "RAW printer (9100)"),
    "_http._tcp.local.": ("unknown", "HTTP"),
    "_https._tcp.local.": ("unknown", "HTTPS"),
    "_smb._tcp.local.": ("nas", "SMB share"),
    "_afpovertcp._tcp.local.": ("nas", "AFP share"),
    "_nvstream._tcp.local.": ("media", "NVIDIA GameStream"),
    "_airplay._tcp.local.": ("media", "AirPlay"),
    "_googlecast._tcp.local.": ("media", "Chromecast"),
    "_hap._tcp.local.": ("iot", "HomeKit accessory"),
    "_ssh._tcp.local.": ("unknown", "SSH"),
    "_workstation._tcp.local.": ("computer", "Workstation"),
}


def parse_record(service_type: str, name: str, addresses: list[str],
                 port: int | None, properties: dict | None) -> Device | None:
    """Pure function: turn one mDNS record into a Device. Easy to unit-test."""
    if not addresses:
        return None
    dtype, label = MDNS_TYPES.get(service_type, ("unknown", service_type))
    model = ""
    if properties:
        for k in (b"md", b"ty", b"model", b"usb_MDL", b"product"):
            if k in properties and properties[k]:
                model = properties[k].decode("utf-8", "replace")
                break
    dev = Device(
        ip=addresses[0],
        hostname=name.split(".")[0],
        device_type=dtype,
        last_seen=time.time(),
    )
    dev.add_service(Service(name=label, port=port, source="mdns", detail=model))
    return dev


def discover(timeout: float = 4.0) -> list[Device]:
    """Live mDNS browse. Returns a list of Devices. Falls back to [] if the
    network/zeroconf is unavailable (e.g. in a sandbox)."""
    try:
        from zeroconf import Zeroconf, ServiceBrowser
    except Exception:
        return []

    found: dict[str, Device] = {}

    class _Listener:
        def add_service(self, zc, stype, name):
            info = zc.get_service_info(stype, name, timeout=int(timeout * 1000))
            if not info:
                return
            addrs = []
            try:
                addrs = [socket.inet_ntoa(a) for a in info.addresses if len(a) == 4]
            except Exception:
                pass
            dev = parse_record(stype, name, addrs, info.port, dict(info.properties or {}))
            if dev:
                found[dev.key] = dev

        def update_service(self, *a, **k):
            pass

        def remove_service(self, *a, **k):
            pass

    try:
        zc = Zeroconf()
    except Exception:
        return []
    try:
        listener = _Listener()
        for stype in MDNS_TYPES:
            ServiceBrowser(zc, stype, listener)
        time.sleep(timeout)
    finally:
        try:
            zc.close()
        except Exception:
            pass
    return list(found.values())

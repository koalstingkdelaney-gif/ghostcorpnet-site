"""ARP sweep of the local subnet.

Two modes:
  * read the OS ARP/neighbour table (fully passive — just lists what the kernel
    already knows);
  * optional light sweep: a short connect attempt to each host on the local /24
    so the kernel populates its ARP cache, then re-read the table.

A standard local-network sweep, nothing more. MAC vendor lookup uses the first
three octets (OUI) against a small built-in table; unknown vendors stay blank.
"""
from __future__ import annotations

import ipaddress
import re
import socket
import subprocess
import time

from ..models import Device

# Minimal OUI -> vendor hints (first 3 octets). Extend as needed.
OUI_VENDORS = {
    "00:1a:11": "Google", "3c:5a:b4": "Google", "f4:f5:d8": "Google",
    "00:0f:7c": "ACTi (camera)", "00:40:8c": "Axis (camera)", "ac:cc:8e": "Axis (camera)",
    "e0:50:8b": "Hikvision (camera)", "c0:56:e3": "Hikvision (camera)", "44:19:b6": "Hikvision (camera)",
    "bc:ad:28": "Hikvision (camera)", "a4:14:37": "Dahua (camera)", "90:02:a9": "Dahua (camera)",
    "00:80:92": "Silex/printer", "00:1b:a9": "Brother (printer)", "30:05:5c": "Brother (printer)",
    "00:00:48": "Epson (printer)", "00:26:ab": "Epson (printer)", "00:15:99": "Samsung",
    "b8:27:eb": "Raspberry Pi", "dc:a6:32": "Raspberry Pi", "e4:5f:01": "Raspberry Pi",
    "00:11:32": "Synology (NAS)", "00:08:9b": "ICPDAS", "d8:0d:17": "TP-Link (router)",
    "50:c7:bf": "TP-Link (router)", "90:9a:4a": "TP-Link (router)",
}


def vendor_for_mac(mac: str) -> str:
    if not mac:
        return ""
    return OUI_VENDORS.get(mac.lower()[:8], "")


def parse_arp_table(text: str) -> list[Device]:
    """Pure function: parse `ip neigh` / `arp -a` output into Devices."""
    devices: list[Device] = []
    seen = set()
    # Match an IPv4 and a MAC anywhere on the line (covers both tool formats).
    ip_re = re.compile(r"(\d{1,3}(?:\.\d{1,3}){3})")
    mac_re = re.compile(r"([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})")
    for line in text.splitlines():
        ipm = ip_re.search(line)
        macm = mac_re.search(line)
        if not ipm or not macm:
            continue
        ip = ipm.group(1)
        mac = macm.group(1).lower()
        if mac in ("00:00:00:00:00:00", "ff:ff:ff:ff:ff:ff") or ip in seen:
            continue
        seen.add(ip)
        devices.append(Device(ip=ip, mac=mac, vendor=vendor_for_mac(mac),
                              last_seen=time.time()))
    return devices


def _read_table() -> str:
    for cmd in (["ip", "neigh"], ["arp", "-a"]):
        try:
            out = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout
        except Exception:
            continue
    return ""


def _warm_cache(cidr: str, per_host_timeout: float = 0.2) -> None:
    """Touch each host so the ARP cache fills. Plain TCP connect to a common
    port; failures are expected and ignored."""
    try:
        net = ipaddress.ip_network(cidr, strict=False)
    except ValueError:
        return
    for host in list(net.hosts())[:254]:
        for port in (80, 443):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(per_host_timeout)
                s.connect_ex((str(host), port))
                s.close()
            except Exception:
                pass


def discover(sweep_cidr: str | None = None) -> list[Device]:
    """Return devices from the ARP table. If `sweep_cidr` is given, warm the
    cache across that subnet first (a standard local sweep)."""
    if sweep_cidr:
        _warm_cache(sweep_cidr)
    return parse_arp_table(_read_table())

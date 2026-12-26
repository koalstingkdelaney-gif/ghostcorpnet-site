"""TCP connect port scan, scoped to authorized targets only.

A connect scan is the gentlest standard scan: it completes a normal TCP handshake
and closes it. No raw packets, no exploit payloads. Ports not in scope are never
touched, because scan() calls scope.require() before doing anything.
"""
from __future__ import annotations

import socket

from ..models import Device, Service, Finding
from ..scope import Scope

# Common service ports and how risky they are if open on home/office gear.
PORT_CATALOG = {
    21:   ("FTP", "medium", "FTP is often unencrypted; prefer SFTP or disable it."),
    23:   ("Telnet", "high", "Telnet sends everything in clear text. Disable it and use SSH."),
    80:   ("HTTP", "low", "Plain HTTP admin pages expose credentials on the LAN; prefer HTTPS."),
    443:  ("HTTPS", "info", "HTTPS management is expected; keep the firmware current."),
    554:  ("RTSP", "low", "RTSP streams may be unauthenticated; require a password."),
    1900: ("UPnP", "low", "UPnP can expose control with no auth; disable if unused."),
    2323: ("Telnet-alt", "high", "Alternate Telnet port, commonly targeted; disable it."),
    5000: ("UPnP/HTTP", "low", "Check what service this is and whether it needs to be open."),
    8080: ("HTTP-alt", "low", "Alternate web admin; secure or close if unused."),
    8443: ("HTTPS-alt", "info", "Alternate HTTPS admin; keep firmware current."),
    9100: ("RAW-print", "low", "Raw printing port; fine on a trusted LAN, close to the internet."),
    22:   ("SSH", "info", "SSH is fine; use a key and a strong password."),
    445:  ("SMB", "medium", "File sharing; keep it off the internet and patched."),
    3389: ("RDP", "high", "Remote Desktop is heavily targeted; restrict or VPN it."),
    37777:("Dahua", "medium", "Dahua camera control port; require a strong password."),
    34567:("DVR", "high", "Common cheap-DVR port with weak defaults; lock it down."),
}

DEFAULT_PORTS = sorted(PORT_CATALOG.keys())


def scan_port(ip: str, port: int, timeout: float = 0.8) -> bool:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        result = s.connect_ex((ip, port))
        s.close()
        return result == 0
    except Exception:
        return False


def scan(device: Device, scope: Scope, ports: list[int] | None = None,
         timeout: float = 0.8) -> tuple[list[Service], list[Finding]]:
    """Scan a device's ports. Raises OutOfScope if the device isn't authorized."""
    scope.require(ip=device.ip, mac=device.mac, action="port-scan")
    ports = ports or DEFAULT_PORTS
    open_services: list[Service] = []
    findings: list[Finding] = []
    for port in ports:
        if not scan_port(device.ip, port, timeout=timeout):
            continue
        label, severity, advice = PORT_CATALOG.get(port, (f"port {port}", "info", "Review whether this port needs to be open."))
        open_services.append(Service(name=label, port=port, source="portscan"))
        if severity != "info":
            findings.append(Finding(
                device_key=device.key,
                severity=severity,
                title=f"Open {label} port ({port})",
                detail=f"{device.ip}:{port} is reachable.",
                recommendation=advice,
                check="ports",
            ))
    return open_services, findings

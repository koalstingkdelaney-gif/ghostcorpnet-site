"""Default-credential check — detection only, own gear only.

This answers one question about a device YOU OWN: "does it still accept a known
factory-default login?" so you can change it. Strict rules, enforced in code:

  * The target must be in scope AND have allow_default_cred_check=True set
    per-device on purpose (scope.require_default_cred_check()).
  * We try a SHORT, fixed list of published factory defaults for the detected
    vendor, ONE attempt each. This is not brute force: we never generate or
    iterate password guesses, and the list is tiny and vendor-specific.
  * We stop immediately at the first sign of lockout / rate-limiting, so the
    check can't lock you out of your own device.
  * On success we report "accepts default X/Y — change it". We do NOT keep using
    the credential or store it; fixing it is a separate, confirmed step.
"""
from __future__ import annotations

import base64
import socket

from ..models import Device, Finding
from ..scope import Scope

# Tiny, vendor-tagged list of PUBLISHED factory defaults. One or two per vendor.
# Intentionally not exhaustive — this is a "did you forget to change it" check.
KNOWN_DEFAULTS = {
    "axis":      [("root", "pass")],
    "hikvision": [("admin", "12345")],
    "dahua":     [("admin", "admin")],
    "generic":   [("admin", "admin"), ("admin", "")],
}

# A hard ceiling regardless of vendor, so the check is always quick and gentle.
MAX_ATTEMPTS = 3


def _candidates(device: Device) -> list[tuple[str, str]]:
    vendor = (device.vendor or "").lower()
    for key in KNOWN_DEFAULTS:
        if key != "generic" and key in vendor:
            return KNOWN_DEFAULTS[key][:MAX_ATTEMPTS]
    return KNOWN_DEFAULTS["generic"][:MAX_ATTEMPTS]


def _http_basic_try(ip: str, port: int, user: str, pw: str, timeout: float = 2.0) -> str:
    """Return 'ok', 'denied', 'lockout', or 'error'. One request only."""
    try:
        token = base64.b64encode(f"{user}:{pw}".encode()).decode()
        req = (
            f"GET / HTTP/1.1\r\nHost: {ip}\r\n"
            f"Authorization: Basic {token}\r\n"
            "Connection: close\r\n\r\n"
        ).encode()
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((ip, port))
        s.sendall(req)
        data = s.recv(512).decode("latin-1", "replace")
        s.close()
        status = data.split("\r\n", 1)[0]
        if " 429" in status or " 503" in status or "locked" in data.lower():
            return "lockout"
        if " 200" in status or " 301" in status or " 302" in status:
            return "ok"
        if " 401" in status or " 403" in status:
            return "denied"
        return "error"
    except Exception:
        return "error"


def check(device: Device, scope: Scope, timeout: float = 2.0) -> list[Finding]:
    """Check an owned, opted-in device for a lingering default login (HTTP basic)."""
    scope.require_default_cred_check(ip=device.ip, mac=device.mac)

    http_port = None
    for s in device.services:
        if s.port in (80, 8080):
            http_port = s.port
            break
    if http_port is None:
        return []  # nothing to check over HTTP basic auth

    findings: list[Finding] = []
    attempts = 0
    for user, pw in _candidates(device):
        if attempts >= MAX_ATTEMPTS:
            break
        attempts += 1
        result = _http_basic_try(device.ip, http_port, user, pw, timeout=timeout)
        if result == "lockout":
            findings.append(Finding(
                device_key=device.key, severity="info",
                title="Stopped default-credential check (rate limit / lockout)",
                detail=f"{device.ip} started rate-limiting, so I stopped to avoid locking you out.",
                recommendation="Try again later, or check the login manually.",
                check="default_creds",
            ))
            break
        if result == "ok":
            shown_pw = pw if pw else "(blank)"
            findings.append(Finding(
                device_key=device.key, severity="critical",
                title="Device still accepts a factory-default password",
                detail=f"{device.ip}:{http_port} accepted '{user}' / '{shown_pw}'.",
                recommendation="Change this password now to a strong, unique one. "
                               "Auto-fix can do this for you if you enable it for this device.",
                check="default_creds",
            ))
            break  # found it; no need to try more
    return findings

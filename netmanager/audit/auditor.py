"""Run the full security audit over in-scope devices and collect findings."""
from __future__ import annotations

from ..models import Device, Finding, SEVERITY
from ..scope import Scope, OutOfScope
from . import ports, defaults, firmware


def audit_device(
    device: Device,
    scope: Scope,
    *,
    check_default_creds: bool = False,
    online_cve: bool = False,
) -> list[Finding]:
    """Audit one device. Raises OutOfScope if it isn't authorized."""
    scope.require(ip=device.ip, mac=device.mac, action="audit")
    findings: list[Finding] = []

    open_services, port_findings = ports.scan(device, scope)
    for s in open_services:
        device.add_service(s)
    findings.extend(port_findings)

    findings.extend(firmware.review(device, online=online_cve))

    if check_default_creds:
        try:
            findings.extend(defaults.check(device, scope))
        except OutOfScope:
            # Not opted in for this device: skip quietly rather than fail.
            pass

    findings.sort(key=lambda f: SEVERITY[f.severity], reverse=True)
    return findings


def audit_inventory(
    devices: list[Device],
    scope: Scope,
    *,
    check_default_creds: bool = False,
    online_cve: bool = False,
) -> dict[str, list[Finding]]:
    """Audit every device that is in scope; silently skip the rest.

    Returns {device_key: [findings]}. Devices not in scope are never touched.
    """
    results: dict[str, list[Finding]] = {}
    for d in devices:
        if not scope.contains(ip=d.ip, mac=d.mac):
            continue
        results[d.key] = audit_device(
            d, scope,
            check_default_creds=check_default_creds,
            online_cve=online_cve,
        )
    return results

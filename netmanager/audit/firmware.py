"""Firmware / CVE lookup helper.

Offline-first. Given a device's vendor/model/firmware string, it flags common
issues and, if the user explicitly turns it on, can query the public NVD CVE API.

Online lookups send the device's vendor/model (your own device's details) to an
external service, so it is OFF by default and the caller must pass online=True.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request

from ..models import Device, Finding

# Offline heuristics: vendor/keyword -> advice. Not a vuln database, just nudges.
OFFLINE_HINTS = {
    "hikvision": "Several Hikvision models had an auth-bypass (CVE-2021-36260). Make sure firmware is current.",
    "dahua": "Some Dahua devices had an auth-bypass (CVE-2021-33044/33045). Update firmware.",
    "dlink": "Several end-of-life D-Link models no longer get patches; consider replacing.",
    "telnet": "Telnet being open at all is a strong sign of old, unpatched firmware.",
}


def offline_review(device: Device) -> list[Finding]:
    findings: list[Finding] = []
    hay = " ".join(filter(None, [device.vendor, device.hostname, device.notes])).lower()
    for s in device.services:
        hay += " " + (s.detail or "").lower() + " " + s.name.lower()
    for key, advice in OFFLINE_HINTS.items():
        if key in hay:
            findings.append(Finding(
                device_key=device.key, severity="medium",
                title=f"Known-issue hint for '{key}'",
                detail=advice,
                recommendation="Check the vendor's security page and apply the latest firmware.",
                check="firmware",
            ))
    return findings


def nvd_lookup(keyword: str, timeout: float = 8.0, limit: int = 5) -> list[dict]:
    """Query NVD for CVEs matching a keyword. Only called when online=True."""
    base = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    q = urllib.parse.urlencode({"keywordSearch": keyword, "resultsPerPage": limit})
    req = urllib.request.Request(f"{base}?{q}", headers={"User-Agent": "ghost-netmanager"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    out = []
    for item in data.get("vulnerabilities", [])[:limit]:
        cve = item.get("cve", {})
        descs = cve.get("descriptions", [])
        text = next((d["value"] for d in descs if d.get("lang") == "en"), "")
        out.append({"id": cve.get("id", ""), "summary": text[:200]})
    return out


def review(device: Device, online: bool = False) -> list[Finding]:
    findings = offline_review(device)
    if not online:
        return findings
    keyword = (device.vendor or device.hostname or "").split()[0] if (device.vendor or device.hostname) else ""
    if not keyword:
        return findings
    try:
        for cve in nvd_lookup(keyword):
            if not cve["id"]:
                continue
            findings.append(Finding(
                device_key=device.key, severity="medium",
                title=f"Possible CVE: {cve['id']}",
                detail=cve["summary"],
                recommendation="Confirm it affects your exact model/firmware, then update.",
                check="firmware",
            ))
    except Exception:
        pass  # network/API issues never break the audit
    return findings

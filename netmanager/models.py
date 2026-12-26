"""Core data models for Ghost NetManager.

These are plain dataclasses shared across discovery, management and audit.
Nothing here performs I/O; keeping the models pure makes them easy to test.
"""
from __future__ import annotations

import time
from dataclasses import dataclass, field, asdict
from typing import Optional


@dataclass
class Service:
    """A network service found on a device (e.g. an open port or an mDNS record)."""
    name: str                 # human label, e.g. "RTSP", "IPP (printer)", "HTTP"
    port: Optional[int] = None
    protocol: str = "tcp"     # tcp / udp
    source: str = ""          # how we learned of it: mdns / ssdp / onvif / portscan
    detail: str = ""          # free text (model string, service path, banner)

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Device:
    """A device discovered on the local network.

    `discovery_only` is True until the user tells us they own it; management
    and active auditing are gated on ownership + scope, never on discovery alone.
    """
    ip: str
    mac: Optional[str] = None
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    device_type: str = "unknown"   # camera / printer / router / nas / media / unknown
    services: list[Service] = field(default_factory=list)
    first_seen: float = field(default_factory=time.time)
    last_seen: float = field(default_factory=time.time)
    notes: str = ""

    def add_service(self, service: Service) -> None:
        # de-dupe by (name, port)
        for s in self.services:
            if s.name == service.name and s.port == service.port:
                if service.detail and not s.detail:
                    s.detail = service.detail
                return
        self.services.append(service)

    @property
    def key(self) -> str:
        """Stable identity: MAC if known, else IP."""
        return (self.mac or self.ip).lower()

    def to_dict(self) -> dict:
        d = asdict(self)
        d["services"] = [s.to_dict() for s in self.services]
        return d


# Severity ordering for audit findings.
SEVERITY = {"info": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}


@dataclass
class Finding:
    """A single result from the security-audit mode."""
    device_key: str
    severity: str                 # one of SEVERITY keys
    title: str
    detail: str
    recommendation: str
    check: str = ""               # which check produced it: ports / default_creds / firmware

    def __post_init__(self) -> None:
        if self.severity not in SEVERITY:
            raise ValueError(f"unknown severity: {self.severity!r}")

    def to_dict(self) -> dict:
        return asdict(self)

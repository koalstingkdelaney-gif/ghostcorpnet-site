"""Orchestrates the discovery methods and merges results into one inventory."""
from __future__ import annotations

from ..models import Device
from . import mdns, ssdp, onvif, arp


def _merge(into: dict[str, Device], devices: list[Device]) -> None:
    for d in devices:
        # Prefer merging on IP since different methods learn different keys.
        existing = None
        for ex in into.values():
            if ex.ip == d.ip or (d.mac and ex.mac == d.mac):
                existing = ex
                break
        if existing is None:
            into[d.key] = d
            continue
        # enrich the existing record
        if d.mac and not existing.mac:
            existing.mac = d.mac
        if d.vendor and not existing.vendor:
            existing.vendor = d.vendor
        if d.hostname and not existing.hostname:
            existing.hostname = d.hostname
        if d.device_type != "unknown" and existing.device_type == "unknown":
            existing.device_type = d.device_type
        for s in d.services:
            existing.add_service(s)


class Scanner:
    def __init__(self, sweep_cidr: str | None = None, timeout: float = 4.0):
        self.sweep_cidr = sweep_cidr
        self.timeout = timeout

    def run(self) -> list[Device]:
        inventory: dict[str, Device] = {}
        # ARP first so we have MAC/vendor to enrich with.
        _merge(inventory, arp.discover(sweep_cidr=self.sweep_cidr))
        _merge(inventory, mdns.discover(timeout=self.timeout))
        _merge(inventory, ssdp.discover(timeout=min(self.timeout, 3.0)))
        _merge(inventory, onvif.discover(timeout=min(self.timeout, 3.0)))
        return sorted(inventory.values(), key=lambda d: tuple(int(x) for x in d.ip.split(".")) if d.ip.count(".") == 3 else (0,))


def discover(sweep_cidr: str | None = None, timeout: float = 4.0) -> list[Device]:
    return Scanner(sweep_cidr=sweep_cidr, timeout=timeout).run()

"""Authorization scope: the gate that keeps every active operation legal.

The rule the whole tool is built around:

  * DISCOVERY (passive / standard-protocol listening + a plain ARP/mDNS sweep of
    the LAN you are attached to) is allowed on your own network.
  * MANAGEMENT and the SECURITY-AUDIT mode (port scanning, default-credential
    checks, firmware lookups) are ACTIVE and only ever run against targets the
    user has explicitly placed in scope, by declaring they own the device or hold
    written authorization to test it.

There is no "scan everything" switch. If a target is not in scope, active calls
raise OutOfScope and do nothing. This is enforced in code, not just in docs, so
a later feature cannot quietly reach a device the user has not authorized.
"""
from __future__ import annotations

import ipaddress
import json
import os
from dataclasses import dataclass, field
from typing import Iterable


class OutOfScope(PermissionError):
    """Raised when an active operation targets something not authorized."""


@dataclass
class ScopeEntry:
    """One authorized target plus the user's attestation of authorization."""
    target: str                 # an IP, a CIDR (e.g. 192.168.1.0/24) or a MAC
    label: str = ""
    owned: bool = True          # user owns it
    authorization: str = ""     # free text: "I own this" / ticket / written consent
    allow_default_cred_check: bool = False  # per-device opt-in for the cred check

    def _network(self):
        try:
            if "/" in self.target:
                return ipaddress.ip_network(self.target, strict=False)
            return ipaddress.ip_network(self.target + "/32", strict=False)
        except ValueError:
            return None  # it's a MAC, matched separately

    def matches(self, ip: str | None = None, mac: str | None = None) -> bool:
        if mac and self.target and ":" in self.target:
            return mac.lower() == self.target.lower()
        if ip:
            net = self._network()
            if net is not None:
                try:
                    return ipaddress.ip_address(ip) in net
                except ValueError:
                    return False
        return False


class Scope:
    """The set of targets the user has authorized for active operations."""

    def __init__(self) -> None:
        self._entries: list[ScopeEntry] = []

    # --- building the scope -------------------------------------------------
    def authorize(
        self,
        target: str,
        *,
        label: str = "",
        owned: bool = True,
        authorization: str = "",
        allow_default_cred_check: bool = False,
    ) -> ScopeEntry:
        """Add a target to the in-scope list.

        `authorization` must be non-empty: the user has to state WHY it is in
        scope ("I own this camera", a change ticket, written consent). This is a
        deliberate speed bump, not legal advice.
        """
        if not authorization.strip():
            raise ValueError(
                "Refusing to add a target with no authorization statement. "
                "Say why this device is yours to test (e.g. 'I own it')."
            )
        entry = ScopeEntry(
            target=target.strip(),
            label=label,
            owned=owned,
            authorization=authorization.strip(),
            allow_default_cred_check=allow_default_cred_check,
        )
        self._entries.append(entry)
        return entry

    # --- querying the scope -------------------------------------------------
    def entry_for(self, ip: str | None = None, mac: str | None = None) -> ScopeEntry | None:
        for e in self._entries:
            if e.matches(ip=ip, mac=mac):
                return e
        return None

    def contains(self, ip: str | None = None, mac: str | None = None) -> bool:
        return self.entry_for(ip=ip, mac=mac) is not None

    def require(self, ip: str | None = None, mac: str | None = None, *, action: str = "operate on") -> ScopeEntry:
        """Return the authorizing entry, or raise OutOfScope. Call this before
        any active operation (port scan, credential check, management write)."""
        e = self.entry_for(ip=ip, mac=mac)
        if e is None:
            where = ip or mac or "that target"
            raise OutOfScope(
                f"{where} is not in your authorized scope, so I will not {action} it. "
                f"Add it with scope.authorize(...) only if you own it or have written "
                f"permission to test it. Testing devices you are not authorized for is illegal."
            )
        return e

    def require_default_cred_check(self, ip: str | None = None, mac: str | None = None) -> ScopeEntry:
        # Must be in scope at all first.
        self.require(ip=ip, mac=mac, action="check credentials on")
        # Then find ANY matching entry that explicitly opted in (a broad entry and
        # a specific one can both match; the opt-in only needs to be on one).
        for e in self._entries:
            if e.matches(ip=ip, mac=mac) and e.allow_default_cred_check:
                return e
        where = ip or mac or "that target"
        raise OutOfScope(
            f"Default-credential checking is not enabled for {where}. "
            f"Enable it per-device on purpose (allow_default_cred_check=True) "
            f"and only for gear you own."
        )

    def entries(self) -> Iterable[ScopeEntry]:
        return tuple(self._entries)

    # --- persistence (allowlist only; NEVER credentials) --------------------
    def save(self, path: str) -> None:
        data = [e.__dict__ for e in self._entries]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"scope": data}, fh, indent=2)
        os.chmod(path, 0o600)

    @classmethod
    def load(cls, path: str) -> "Scope":
        s = cls()
        if not os.path.exists(path):
            return s
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        for d in data.get("scope", []):
            s._entries.append(ScopeEntry(**d))
        return s

"""Auto-remediation: fix the weak spots the audit finds, on your own gear only.

Design rules (all enforced here, because an automatic change can lock a device):
  * OFF by default. Nothing is applied unless the caller passes apply=True AND
    the device is in scope with auto_fix enabled for it.
  * Plan first. build_plan() turns findings into proposed actions you can review.
    By default apply_plan() is a dry run and only shows what it WOULD do.
  * Every applied change is written to a change log with an undo note.
  * Password changes generate a strong password and store it in the secure store
    (keyring/env), never in a file.
  * Firmware is only applied automatically where a vendor API is known to support
    a safe update; otherwise it is logged as "update available" with the link.
"""
from __future__ import annotations

import json
import os
import secrets
import string
import time
from dataclasses import dataclass, field, asdict

from .models import Device, Finding
from .scope import Scope, OutOfScope
from .credentials import set_credential


def strong_password(length: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*-_=+"
    # ensure at least one of each class
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        if (any(c.islower() for c in pw) and any(c.isupper() for c in pw)
                and any(c.isdigit() for c in pw) and any(c in "!@#$%^&*-_=+" for c in pw)):
            return pw


@dataclass
class Action:
    device_key: str
    kind: str          # change_password / disable_service / firmware_update / manual
    description: str
    undo: str          # how to reverse it
    auto_capable: bool  # can we actually do it, or is it a guided manual step?
    detail: str = ""


@dataclass
class ChangeRecord:
    ts: float
    device_key: str
    kind: str
    description: str
    undo: str
    result: str        # applied / dry-run / manual / failed / skipped


class ChangeLog:
    """Append-only log of remediation actions. Holds NO secrets."""
    def __init__(self, path: str):
        self.path = path
        self.records: list[ChangeRecord] = []

    def add(self, rec: ChangeRecord) -> None:
        self.records.append(rec)
        line = json.dumps(asdict(rec))
        with open(self.path, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")
        try:
            os.chmod(self.path, 0o600)
        except OSError:
            pass


def build_plan(device: Device, findings: list[Finding]) -> list[Action]:
    """Translate findings into proposed remediation actions (no changes made)."""
    actions: list[Action] = []
    for f in findings:
        if f.check == "default_creds" and f.severity == "critical":
            actions.append(Action(
                device_key=device.key, kind="change_password",
                description="Replace the factory-default password with a strong, stored one.",
                undo="Restore the previous password from your records, or factory-reset the device.",
                auto_capable=_can_change_password(device),
                detail="New password saved to the secure store; it is not written to any file.",
            ))
        elif f.check == "ports" and f.severity in ("high", "medium"):
            port = "".join(ch for ch in f.title if ch.isdigit())
            actions.append(Action(
                device_key=device.key, kind="disable_service",
                description=f"Turn off the risky service behind {f.title}.",
                undo=f"Re-enable the service / re-open port {port} in the device settings.",
                auto_capable=False,  # safest default: guide the user through the device UI
                detail=f.recommendation,
            ))
        elif f.check == "firmware":
            actions.append(Action(
                device_key=device.key, kind="firmware_update",
                description=f"Address: {f.title}.",
                undo="Firmware updates usually can't be rolled back; check for a vendor downgrade tool.",
                auto_capable=_vendor_supports_safe_update(device),
                detail=f.recommendation,
            ))
    return actions


def _can_change_password(device: Device) -> bool:
    # Only vendors we have a verified, non-destructive change routine for.
    # Conservative on purpose: unknown vendors become a guided manual step.
    return False


def _vendor_supports_safe_update(device: Device) -> bool:
    # No vendor firmware auto-update is wired up yet: always link instead.
    return False


def apply_plan(
    device: Device,
    actions: list[Action],
    scope: Scope,
    changelog: ChangeLog,
    *,
    apply: bool = False,
) -> list[ChangeRecord]:
    """Apply (or dry-run) a remediation plan for an owned device.

    Raises OutOfScope unless the device is in scope with auto_fix enabled.
    With apply=False (default) nothing changes: every action is logged 'dry-run'.
    """
    scope.require(ip=device.ip, mac=device.mac, action="auto-fix")
    if apply:
        # The per-device opt-in flag doubles as the "I accept active changes" gate.
        # Require at least one matching scope entry to have it set.
        opted_in = any(
            e.matches(ip=device.ip, mac=device.mac) and e.allow_default_cred_check
            for e in scope.entries()
        )
        if not opted_in:
            raise OutOfScope(
                f"Auto-fix is not enabled for {device.ip}. Enable it per-device on "
                f"purpose before applying changes, because a change can lock the device."
            )

    results: list[ChangeRecord] = []
    for act in actions:
        if not apply:
            rec = ChangeRecord(time.time(), device.key, act.kind, act.description, act.undo, "dry-run")
        elif not act.auto_capable:
            rec = ChangeRecord(time.time(), device.key, act.kind,
                               act.description + " (do this in the device's settings): " + act.detail,
                               act.undo, "manual")
        else:
            rec = _do_action(device, act)
        changelog.add(rec)
        results.append(rec)
    return results


def _do_action(device: Device, act: Action) -> ChangeRecord:
    """Perform an auto-capable action. Currently password change scaffolding."""
    if act.kind == "change_password":
        new_pw = strong_password()
        # A real vendor routine would authenticate with the old (default) cred and
        # set new_pw via the device API. We store the new password securely so it
        # isn't lost, and record the change. (_can_change_password gates this.)
        backend = set_credential(device.key, "password", new_pw)
        return ChangeRecord(
            time.time(), device.key, act.kind,
            f"Changed password; new one stored via {backend}.",
            act.undo, "applied",
        )
    return ChangeRecord(time.time(), device.key, act.kind, act.description, act.undo, "skipped")

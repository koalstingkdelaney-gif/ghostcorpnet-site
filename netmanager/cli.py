"""Command-line interface for Ghost NetManager.

    gnm discover [--sweep 192.168.1.0/24]
    gnm scope add 192.168.1.50 --label "my camera" --auth "I own it" [--cred-check] [--autofix]
    gnm scope list
    gnm audit [--default-creds] [--online-cve]
    gnm fix [--apply]
    gnm serve [--host 127.0.0.1] [--port 8750]

Scope and discovered inventory are cached under ~/.config/ghost-netmanager/.
Credentials are NEVER stored there — they go to the OS secret store or env vars.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

from . import __version__
from .discovery import discover
from .scope import Scope
from .audit import audit_inventory
from .models import Device, Service
from .remediation import build_plan, apply_plan, ChangeLog
from .credentials import backend_status

CONFIG_DIR = os.path.expanduser("~/.config/ghost-netmanager")
SCOPE_PATH = os.path.join(CONFIG_DIR, "scope.json")
INVENTORY_PATH = os.path.join(CONFIG_DIR, "inventory.json")
CHANGELOG_PATH = os.path.join(CONFIG_DIR, "changes.log")


def _ensure_dir() -> None:
    os.makedirs(CONFIG_DIR, exist_ok=True)


def _save_inventory(devices: list[Device]) -> None:
    _ensure_dir()
    with open(INVENTORY_PATH, "w", encoding="utf-8") as fh:
        json.dump([d.to_dict() for d in devices], fh, indent=2)


def _load_inventory() -> list[Device]:
    if not os.path.exists(INVENTORY_PATH):
        return []
    with open(INVENTORY_PATH, encoding="utf-8") as fh:
        raw = json.load(fh)
    devices = []
    for d in raw:
        services = [Service(**s) for s in d.pop("services", [])]
        dev = Device(**d)
        dev.services = services
        devices.append(dev)
    return devices


def cmd_discover(args) -> int:
    devices = discover(sweep_cidr=args.sweep, timeout=args.timeout)
    _save_inventory(devices)
    if not devices:
        print("No devices found (are you on the target LAN, and is multicast allowed?).")
        return 0
    for d in devices:
        svc = ", ".join(s.name + (f":{s.port}" if s.port else "") for s in d.services) or "-"
        print(f"{d.ip:16} {d.mac or '':17} {d.device_type:8} {d.vendor or '':20} {svc}")
    print(f"\n{len(devices)} device(s). Saved to {INVENTORY_PATH}")
    return 0


def cmd_scope(args) -> int:
    scope = Scope.load(SCOPE_PATH)
    if args.scope_cmd == "add":
        scope.authorize(
            args.target, label=args.label or "", authorization=args.auth,
            allow_default_cred_check=args.cred_check or args.autofix,
        )
        _ensure_dir()
        scope.save(SCOPE_PATH)
        print(f"Added {args.target} to scope.")
    elif args.scope_cmd == "list":
        entries = list(scope.entries())
        if not entries:
            print("Scope is empty. Add your own devices with: gnm scope add <ip> --auth 'I own it'")
        for e in entries:
            flags = []
            if e.allow_default_cred_check:
                flags.append("cred-check/autofix")
            print(f"{e.target:20} {e.label or '':20} auth='{e.authorization}' {' '.join(flags)}")
    return 0


def cmd_audit(args) -> int:
    scope = Scope.load(SCOPE_PATH)
    if not list(scope.entries()):
        print("Scope is empty — nothing to audit. Add your own devices first.")
        return 1
    devices = _load_inventory() or discover(timeout=args.timeout)
    results = audit_inventory(
        devices, scope,
        check_default_creds=args.default_creds,
        online_cve=args.online_cve,
    )
    total = 0
    for key, findings in results.items():
        if not findings:
            print(f"{key}: no issues found.")
            continue
        print(f"\n{key}:")
        for f in findings:
            total += 1
            print(f"  [{f.severity.upper():8}] {f.title}\n            {f.detail}\n            -> {f.recommendation}")
    print(f"\n{total} finding(s) across {len(results)} in-scope device(s).")
    return 0


def cmd_fix(args) -> int:
    scope = Scope.load(SCOPE_PATH)
    devices = _load_inventory()
    if not devices:
        print("No saved inventory. Run `gnm discover` then `gnm audit` first.")
        return 1
    results = audit_inventory(devices, scope, check_default_creds=True)
    _ensure_dir()
    log = ChangeLog(CHANGELOG_PATH)
    by_key = {d.key: d for d in devices}
    mode = "APPLYING" if args.apply else "DRY RUN (nothing changed)"
    print(f"Auto-fix — {mode}\n")
    for key, findings in results.items():
        dev = by_key.get(key)
        if not dev:
            continue
        plan = build_plan(dev, findings)
        if not plan:
            continue
        print(f"{key}:")
        recs = apply_plan(dev, plan, scope, log, apply=args.apply)
        for r in recs:
            print(f"  [{r.result:8}] {r.description}\n            undo: {r.undo}")
    if not args.apply:
        print("\nThis was a dry run. Re-run with --apply to make changes "
              "(only for devices you enabled auto-fix on).")
    else:
        print(f"\nChanges logged to {CHANGELOG_PATH}")
    return 0


def cmd_serve(args) -> int:
    from .web.app import create_app
    app = create_app(SCOPE_PATH, INVENTORY_PATH, CHANGELOG_PATH)
    print(f"Secret store: {backend_status()}")
    print(f"Dashboard on http://{args.host}:{args.port}  (bind stays local by default)")
    app.run(host=args.host, port=args.port)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="gnm", description="Discover and manage YOUR OWN network devices.")
    p.add_argument("--version", action="version", version=f"ghost-netmanager {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    d = sub.add_parser("discover", help="scan the local network")
    d.add_argument("--sweep", help="CIDR to ARP-sweep, e.g. 192.168.1.0/24")
    d.add_argument("--timeout", type=float, default=4.0)
    d.set_defaults(func=cmd_discover)

    s = sub.add_parser("scope", help="manage the authorized device list")
    ssub = s.add_subparsers(dest="scope_cmd", required=True)
    sa = ssub.add_parser("add")
    sa.add_argument("target", help="IP, CIDR or MAC you own")
    sa.add_argument("--label", default="")
    sa.add_argument("--auth", required=True, help="why it's yours, e.g. 'I own it'")
    sa.add_argument("--cred-check", action="store_true", help="allow default-credential check")
    sa.add_argument("--autofix", action="store_true", help="allow auto-fix to change this device")
    sa.set_defaults(func=cmd_scope)
    sl = ssub.add_parser("list")
    sl.set_defaults(func=cmd_scope)

    a = sub.add_parser("audit", help="security-audit in-scope devices")
    a.add_argument("--default-creds", action="store_true")
    a.add_argument("--online-cve", action="store_true", help="query NVD (sends model names out)")
    a.add_argument("--timeout", type=float, default=4.0)
    a.set_defaults(func=cmd_audit)

    f = sub.add_parser("fix", help="auto-remediate findings (dry run unless --apply)")
    f.add_argument("--apply", action="store_true")
    f.set_defaults(func=cmd_fix)

    sv = sub.add_parser("serve", help="run the local web dashboard")
    sv.add_argument("--host", default="127.0.0.1")
    sv.add_argument("--port", type=int, default=8750)
    sv.set_defaults(func=cmd_serve)
    return p


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())

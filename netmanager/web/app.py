"""Flask dashboard + JSON API.

Mobile-friendly: it's a single responsive page you can open from your phone's
browser once the backend is running (on a computer, or in Termux on the phone
itself). It exposes discovery, the authorized-scope list, the security audit, and
a dry-run auto-fix. Destructive actions keep their code-level scope checks.
"""
from __future__ import annotations

import json
import os

from flask import Flask, jsonify, request, render_template

from ..discovery import discover
from ..scope import Scope, OutOfScope
from ..audit import audit_inventory
from ..models import Device, Service
from ..remediation import build_plan, apply_plan, ChangeLog
from ..credentials import set_credential, backend_status


def _load_inventory(path: str) -> list[Device]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    devices = []
    for d in raw:
        services = [Service(**s) for s in d.pop("services", [])]
        dev = Device(**d)
        dev.services = services
        devices.append(dev)
    return devices


def _save_inventory(path: str, devices: list[Device]) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump([d.to_dict() for d in devices], fh, indent=2)


def create_app(scope_path: str, inventory_path: str, changelog_path: str) -> Flask:
    app = Flask(__name__)

    @app.get("/")
    def index():
        return render_template("index.html", backend=backend_status())

    @app.get("/api/devices")
    def api_devices():
        return jsonify([d.to_dict() for d in _load_inventory(inventory_path)])

    @app.post("/api/discover")
    def api_discover():
        sweep = (request.json or {}).get("sweep") if request.is_json else None
        devices = discover(sweep_cidr=sweep)
        _save_inventory(inventory_path, devices)
        return jsonify([d.to_dict() for d in devices])

    @app.get("/api/scope")
    def api_scope_list():
        scope = Scope.load(scope_path)
        return jsonify([e.__dict__ for e in scope.entries()])

    @app.post("/api/scope")
    def api_scope_add():
        body = request.json or {}
        scope = Scope.load(scope_path)
        try:
            scope.authorize(
                body["target"],
                label=body.get("label", ""),
                authorization=body.get("authorization", ""),
                allow_default_cred_check=bool(body.get("allow_active", False)),
            )
        except (KeyError, ValueError) as e:
            return jsonify({"error": str(e)}), 400
        os.makedirs(os.path.dirname(scope_path), exist_ok=True)
        scope.save(scope_path)
        return jsonify({"ok": True})

    @app.post("/api/credentials")
    def api_credentials():
        """Store a device credential in the secure store (never to a file)."""
        body = request.json or {}
        try:
            backend = set_credential(body["device_key"], body["field"], body["value"])
        except KeyError:
            return jsonify({"error": "device_key, field and value are required"}), 400
        return jsonify({"ok": True, "backend": backend})

    @app.post("/api/audit")
    def api_audit():
        body = request.json or {}
        scope = Scope.load(scope_path)
        devices = _load_inventory(inventory_path) or discover()
        results = audit_inventory(
            devices, scope,
            check_default_creds=bool(body.get("default_creds", False)),
            online_cve=bool(body.get("online_cve", False)),
        )
        return jsonify({k: [f.to_dict() for f in v] for k, v in results.items()})

    @app.post("/api/fix")
    def api_fix():
        """Dry run by default. apply=true requires per-device auto-fix enabled."""
        body = request.json or {}
        apply = bool(body.get("apply", False))
        scope = Scope.load(scope_path)
        devices = _load_inventory(inventory_path)
        by_key = {d.key: d for d in devices}
        results = audit_inventory(devices, scope, check_default_creds=True)
        log = ChangeLog(changelog_path)
        out = {}
        for key, findings in results.items():
            dev = by_key.get(key)
            if not dev:
                continue
            plan = build_plan(dev, findings)
            try:
                recs = apply_plan(dev, plan, scope, log, apply=apply)
            except OutOfScope as e:
                out[key] = [{"result": "blocked", "description": str(e)}]
                continue
            out[key] = [r.__dict__ for r in recs]
        return jsonify({"mode": "apply" if apply else "dry-run", "results": out})

    return app

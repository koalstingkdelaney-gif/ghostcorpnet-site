"""Test suite. Runs with plain `python tests/test_all.py` (no pytest needed).

Covers parsing of sample network data and — most importantly — that every active
operation refuses targets that are not in the authorized scope.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from netmanager.models import Device, Service, Finding
from netmanager.scope import Scope, OutOfScope
from netmanager.discovery import mdns, ssdp, onvif, arp, scanner
from netmanager.audit import ports, defaults, auditor
from netmanager import remediation, credentials
import tests.sample_data as S

PASS = 0
FAIL = 0


def check(name, cond):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"  ok   {name}")
    else:
        FAIL += 1
        print(f"  FAIL {name}")


def expect_raises(name, exc, fn):
    global PASS, FAIL
    try:
        fn()
    except exc:
        PASS += 1
        print(f"  ok   {name}")
        return
    except Exception as e:  # noqa
        FAIL += 1
        print(f"  FAIL {name} (raised {type(e).__name__}, wanted {exc.__name__})")
        return
    FAIL += 1
    print(f"  FAIL {name} (did not raise {exc.__name__})")


# ---- discovery parsing ----------------------------------------------------
def test_arp():
    print("ARP parsing")
    devs = arp.parse_arp_table(S.ARP_IP_NEIGH)
    ips = {d.ip for d in devs}
    check("drops the all-zero MAC row", "192.168.1.99" not in ips)
    check("finds 3 real hosts", len(devs) == 3)
    router = next(d for d in devs if d.ip == "192.168.1.1")
    check("OUI vendor lookup (TP-Link router)", "TP-Link" in (router.vendor or ""))
    cam = next(d for d in devs if d.ip == "192.168.1.20")
    check("OUI vendor lookup (Hikvision)", "Hikvision" in (cam.vendor or ""))
    devs2 = arp.parse_arp_table(S.ARP_DASH_A)
    check("parses `arp -a` format too", len(devs2) == 2)


def test_ssdp():
    print("SSDP parsing")
    dev = ssdp.parse_response(S.SSDP_ROUTER, "192.168.1.1")
    check("classifies IGD as router", dev.device_type == "router")
    check("keeps a UPnP service", any(s.name == "UPnP" for s in dev.services))


def test_onvif():
    print("ONVIF parsing")
    dev = onvif.parse_probe_match(S.ONVIF_PROBEMATCH, "192.168.1.20")
    check("classifies as camera", dev.device_type == "camera")
    check("extracts XAddrs", any("onvif/device_service" in (s.detail or "") for s in dev.services))


def test_mdns():
    print("mDNS parsing")
    p = mdns.parse_record(*S.MDNS_PRINTER)
    check("printer type", p.device_type == "printer")
    check("printer model from TXT", any("Brother" in (s.detail or "") for s in p.services))
    c = mdns.parse_record(*S.MDNS_CAMERA)
    check("camera type", c.device_type == "camera")


def test_scanner_merge():
    print("Scanner merge")
    inv = {}
    a = Device(ip="192.168.1.20", mac="e0:50:8b:11:22:33", vendor="Hikvision (camera)")
    b = Device(ip="192.168.1.20", device_type="camera")
    b.add_service(Service(name="ONVIF", source="onvif"))
    scanner._merge(inv, [a])
    scanner._merge(inv, [b])
    check("merges same IP into one device", len(inv) == 1)
    merged = list(inv.values())[0]
    check("merge keeps mac + type + service",
          merged.mac and merged.device_type == "camera" and merged.services)


# ---- scope / authorization (the safety core) ------------------------------
def test_scope():
    print("Scope authorization")
    sc = Scope()
    expect_raises("authorize demands an authorization statement", ValueError,
                  lambda: sc.authorize("192.168.1.20", authorization=""))
    sc.authorize("192.168.1.0/24", authorization="I own this LAN")
    check("CIDR matches a host inside it", sc.contains(ip="192.168.1.20"))
    check("host outside CIDR not in scope", not sc.contains(ip="10.0.0.5"))
    expect_raises("require() raises OutOfScope for unauthorized", OutOfScope,
                  lambda: sc.require(ip="10.0.0.5"))
    expect_raises("default-cred check off unless opted in", OutOfScope,
                  lambda: sc.require_default_cred_check(ip="192.168.1.20"))
    sc.authorize("192.168.1.50", authorization="my camera", allow_default_cred_check=True)
    check("per-device cred-check opt-in works",
          sc.require_default_cred_check(ip="192.168.1.50") is not None)
    # MAC-based scope
    sc2 = Scope()
    sc2.authorize("e0:50:8b:11:22:33", authorization="I own it")
    check("MAC scope matches by mac", sc2.contains(mac="E0:50:8B:11:22:33"))


# ---- audit refuses out-of-scope -------------------------------------------
def test_audit_scope_guard(monkeyports=True):
    print("Audit respects scope")
    sc = Scope()
    sc.authorize("192.168.1.50", authorization="I own it")
    in_scope = Device(ip="192.168.1.50", vendor="Hikvision (camera)")
    out_scope = Device(ip="8.8.8.8")

    expect_raises("port scan refuses out-of-scope target", OutOfScope,
                  lambda: ports.scan(out_scope, sc))

    # Patch the actual socket probe so we don't hit the network.
    orig = ports.scan_port
    ports.scan_port = lambda ip, port, timeout=0.8: port in (23, 80)
    try:
        services, findings = ports.scan(in_scope, sc)
        check("finds open ports on in-scope device", any(s.port == 23 for s in services))
        check("flags Telnet as high severity",
              any(f.severity == "high" and "Telnet" in f.title for f in findings))
    finally:
        ports.scan_port = orig

    # audit_inventory must skip the out-of-scope device entirely
    orig2 = ports.scan_port
    ports.scan_port = lambda ip, port, timeout=0.8: False
    try:
        results = auditor.audit_inventory([in_scope, out_scope], sc)
        check("inventory audit only covers in-scope devices",
              in_scope.key in results and out_scope.key not in results)
    finally:
        ports.scan_port = orig2


def test_default_cred_guard():
    print("Default-cred check gating")
    sc = Scope()
    sc.authorize("192.168.1.50", authorization="I own it")  # no cred-check opt-in
    dev = Device(ip="192.168.1.50")
    dev.add_service(Service(name="HTTP", port=80))
    expect_raises("cred check refuses without per-device opt-in", OutOfScope,
                  lambda: defaults.check(dev, sc))


# ---- remediation ----------------------------------------------------------
def test_remediation(tmp="/tmp/gnm_test_changes.log"):
    print("Remediation (auto-fix)")
    if os.path.exists(tmp):
        os.remove(tmp)
    sc = Scope()
    sc.authorize("192.168.1.50", authorization="I own it")  # auto-fix NOT enabled
    dev = Device(ip="192.168.1.50", vendor="Hikvision (camera)")
    findings = [Finding(device_key=dev.key, severity="critical",
                        title="Device still accepts a factory-default password",
                        detail="x", recommendation="change it", check="default_creds")]
    plan = remediation.build_plan(dev, findings)
    check("plan has a password-change action", any(a.kind == "change_password" for a in plan))

    log = remediation.ChangeLog(tmp)
    recs = remediation.apply_plan(dev, plan, sc, log, apply=False)
    check("dry-run makes no change", all(r.result == "dry-run" for r in recs))
    check("dry-run still logged to file", os.path.exists(tmp))

    expect_raises("apply refuses when auto-fix not enabled for device", OutOfScope,
                  lambda: remediation.apply_plan(dev, plan, sc, log, apply=True))

    sc2 = Scope()
    sc2.authorize("192.168.1.50", authorization="I own it", allow_default_cred_check=True)
    recs2 = remediation.apply_plan(dev, plan, sc2, log, apply=True)
    # password change is conservatively "manual" (no verified vendor routine) -> safe
    check("apply produces a record with an undo note", all(r.undo for r in recs2))
    if os.path.exists(tmp):
        os.remove(tmp)


def test_credentials():
    print("Credential storage (env fallback)")
    credentials.set_credential("192.168.1.50", "password", "s3cret")
    check("round-trips a stored credential",
          credentials.get_credential("192.168.1.50", "password") == "s3cret")
    credentials.delete_credential("192.168.1.50", "password")
    check("delete clears it", credentials.get_credential("192.168.1.50", "password") is None)


def test_strong_password():
    print("Password generator")
    pw = remediation.strong_password()
    check("length >= 20", len(pw) >= 20)
    check("has upper/lower/digit/symbol",
          any(c.islower() for c in pw) and any(c.isupper() for c in pw)
          and any(c.isdigit() for c in pw) and any(c in "!@#$%^&*-_=+" for c in pw))


def main():
    for t in (test_arp, test_ssdp, test_onvif, test_mdns, test_scanner_merge,
              test_scope, test_audit_scope_guard, test_default_cred_guard,
              test_remediation, test_credentials, test_strong_password):
        t()
    print(f"\n{PASS} passed, {FAIL} failed")
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())

# Ghost NetManager

Find and manage the devices **you own** on **your own** network — cameras,
printers, NAS, routers and other smart gear — plus a defensive **security-audit**
mode that checks your own devices for weak spots and can auto-fix them.

It is free and open source (MIT). It runs anywhere Python runs, including on an
Android phone via Termux, with a phone-friendly web dashboard.

> ⚠️ **Only use this on networks and devices you own or are authorized to test.**
> Scanning networks you don't own can be illegal. See [SECURITY.md](SECURITY.md).

## What you get
- **Discovery** (passive / standard protocols): mDNS/Bonjour, SSDP/UPnP, ONVIF for
  cameras, and an ARP sweep. Lists each device with name, IP, MAC, vendor, type and
  open services.
- **Manage your own devices**: build a camera's RTSP stream URL from stored
  credentials, read a printer's status.
- **Security audit** (your authorized devices only): TCP connect port scan,
  one-pass default-password check (opt-in), firmware/CVE hints.
- **Auto-fix** (off by default, your authorized devices only): proposes and —
  with `--apply` and per-device opt-in — makes fixes, logging each with an undo note.
- **Web dashboard** you can open from your phone's browser.

## The safety model in one line
Discovery is passive on your LAN. Everything active (management, audit, auto-fix)
is refused unless the target is in your **authorized scope**, which you build by
declaring you own each device. This is enforced in code (`scope.py`), not just
documented. Full details in [SECURITY.md](SECURITY.md).

## Install
```bash
git clone <this repo>
cd ghost-netmanager
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Use (CLI)
```bash
# 1. See what's on your network
python -m netmanager.cli discover --sweep 192.168.1.0/24

# 2. Authorize YOUR devices (required before any active test)
python -m netmanager.cli scope add 192.168.1.50 --label "front camera" --auth "I own it"
#    add --cred-check to allow the default-password check, --autofix to allow fixes
python -m netmanager.cli scope add 192.168.1.50 --auth "I own it" --cred-check --autofix

# 3. Audit your in-scope devices
python -m netmanager.cli audit --default-creds

# 4. Fix findings — preview first, then apply
python -m netmanager.cli fix            # dry run, changes nothing
python -m netmanager.cli fix --apply    # only touches devices you enabled

# 5. Or run the dashboard (open it on your phone)
python -m netmanager.cli serve --host 0.0.0.0 --port 8750
```

## Use (dashboard)
`serve` starts a local web app. On a computer, open `http://127.0.0.1:8750`.
To reach it from your phone on the same Wi-Fi, run with `--host 0.0.0.0` and open
`http://<computer-ip>:8750`. The dashboard has buttons for scan, scope, audit and a
dry-run/apply auto-fix.

Running it **on** your Android phone: see [docs/ANDROID.md](docs/ANDROID.md).

## Tests
```bash
python tests/test_all.py
```
The suite parses captured-style sample data and verifies that every active
operation refuses out-of-scope targets.

## Project layout
```
netmanager/
  scope.py          # authorization gate (the safety core)
  credentials.py    # secure secret storage (keyring / env, never files)
  models.py         # Device, Service, Finding
  discovery/        # mdns, ssdp, onvif, arp, scanner
  manage/           # camera (RTSP), printer status
  audit/            # ports, default-creds, firmware, auditor
  remediation.py    # auto-fix with change log + undo notes
  web/              # Flask dashboard (phone-friendly)
  cli.py            # command line
tests/              # sample data + test suite
docs/               # setup + Android
```

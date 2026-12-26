# Security & authorized-use policy

Ghost NetManager is a tool for **your own** network. It is built so that the safe
path is the only path — the limits below are enforced in code, not just written here.

## What it does
- **Discovery** — passive / standard-protocol listening on the network you are
  attached to: mDNS/Bonjour, SSDP/UPnP, an ONVIF probe for cameras, and an ARP
  sweep. It lists devices; it does not log in to anything.
- **Management** — for devices you own and have given credentials for: build a
  camera's RTSP URL, read a printer's status.
- **Security audit** — active, non-destructive checks on devices in your
  authorized scope: a TCP connect port scan, a one-pass default-password check on
  gear you opt in, and firmware/CVE hints.
- **Auto-fix** — optional remediation of what the audit finds, on your own gear.

## Hard boundaries (enforced in `scope.py` and each active module)
1. **Scope gate.** Management, audit and auto-fix call `Scope.require(...)` before
   doing anything. A target that isn't in your authorized scope is refused with
   `OutOfScope` and nothing happens. There is no "scan everything" switch.
2. **You must attest authorization.** Adding a target requires a statement of why
   it's yours (e.g. "I own it"). This is a deliberate speed bump.
3. **No unauthorized access.** The tool never guesses or brute-forces passwords,
   never sprays default credentials across a network, never runs exploits, and
   never tries to "take control" of a device you aren't authorized to use.
4. **Default-password check is detection-only, opt-in, one pass.** It tries a tiny
   list of *published* factory defaults for the detected vendor, one attempt each,
   and stops at the first sign of lockout. It only runs on devices you explicitly
   opted in. It reports; it does not keep using the credential.
5. **Auto-fix is off by default.** It is a dry run unless you pass `--apply`, it
   only touches devices you enabled it for, and every change is written to a log
   with an undo note. Firmware is only applied automatically where a vendor API is
   known to do it safely; otherwise it links the update.
6. **Nothing leaves your network.** Online CVE lookup is off by default because it
   sends your device's model name to an external service; you turn it on knowingly.
7. **No secrets in files.** Credentials go to the OS secret store (keyring) or,
   as a fallback, environment variables — never to the project's files or config.

## The law
Scanning or testing networks and devices you do **not** own or have **written
authorization** to test can be illegal (e.g. the US CFAA and equivalents
elsewhere). Keep everything here to your own network and your own equipment, or to
systems you hold written permission to test. This tool is not legal advice.

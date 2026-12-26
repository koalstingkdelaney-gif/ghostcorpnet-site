# Running Ghost NetManager on Android (your phone)

You asked to "plug your phones into it." There are two good ways to use it from an
Android phone. Both keep everything on your own network.

## Option A — run it on the phone with Termux (recommended, no PC needed)
[Termux](https://f-droid.org/packages/com.termux/) is a free terminal for Android.

```bash
pkg update && pkg install python git
git clone <this repo>
cd ghost-netmanager
pip install -r requirements.txt
python -m netmanager.cli serve --host 127.0.0.1 --port 8750
```
Then open `http://127.0.0.1:8750` in your phone's browser.

Notes for Android:
- There is no OS keyring in Termux, so credentials fall back to **environment
  variables**. To keep a camera password across restarts, add it to
  `~/.bashrc`, e.g. `export GNM_CRED_192_168_1_50_PASSWORD='...'` (the tool prints
  the exact variable name it uses). It is never written to the project files.
- Android limits raw-socket ARP, so prefer `--sweep <your-cidr>` on `discover`, or
  rely on mDNS/SSDP/ONVIF, which work fine over normal sockets.
- Give Termux battery-unrestricted + "keep awake" if you want the dashboard to stay
  up in the background.

## Option B — run it on a computer, control it from the phone's browser
On a PC/Mac/Raspberry Pi on the same Wi-Fi:
```bash
python -m netmanager.cli serve --host 0.0.0.0 --port 8750
```
On the phone, open `http://<computer-ip>:8750`. `--host 0.0.0.0` exposes the
dashboard to your LAN, so only do it on a network you trust.

## A native Android app?
The core is a clean Python library + JSON API, so a thin Kotlin/WebView app (or a
Tasker/HTTP shortcut) can wrap the dashboard later. Tell me if you want that and
I'll scaffold it — it mostly bundles Termux + the dashboard behind an app icon.

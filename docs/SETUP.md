# Setup & first run

## 1. Install
```bash
cd ghost-netmanager
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```
(On Android/Termux see [ANDROID.md](ANDROID.md); the keyring line is skipped there.)

## 2. Check your secret store
```bash
python -c "from netmanager.credentials import backend_status; print(backend_status())"
```
- `keyring` → credentials go to your OS secret store. Good.
- `env-vars ...` → no OS store found; credentials live in environment variables for
  the session. The tool never writes them to disk either way.

## 3. Discover your network
```bash
python -m netmanager.cli discover --sweep 192.168.1.0/24
```
Use your own subnet. Results are cached to `~/.config/ghost-netmanager/inventory.json`.

## 4. Build your authorized scope
Nothing active runs until a device is in scope.
```bash
python -m netmanager.cli scope add 192.168.1.50 --label "front camera" --auth "I own it"
# allow the extra active checks/fixes for a device you own:
python -m netmanager.cli scope add 192.168.1.50 --auth "I own it" --cred-check --autofix
python -m netmanager.cli scope list
```
You can scope a whole subnet you own with CIDR, e.g. `192.168.1.0/24`.

## 5. Store a device credential (for management)
Use the dashboard's credential form, or the API:
```bash
curl -s localhost:8750/api/credentials -H 'Content-Type: application/json' \
  -d '{"device_key":"192.168.1.50","field":"username","value":"admin"}'
curl -s localhost:8750/api/credentials -H 'Content-Type: application/json' \
  -d '{"device_key":"192.168.1.50","field":"password","value":"<your-password>"}'
```
Then the camera's RTSP URL is available in the dashboard / `manage.camera.rtsp_url`.

## 6. Audit and fix
```bash
python -m netmanager.cli audit --default-creds      # add --online-cve to query NVD
python -m netmanager.cli fix                         # dry run
python -m netmanager.cli fix --apply                 # only touches opted-in devices
```
Every applied change is logged to `~/.config/ghost-netmanager/changes.log` with an
undo note.

## 7. Dashboard
```bash
python -m netmanager.cli serve                       # local only
python -m netmanager.cli serve --host 0.0.0.0        # reachable from your phone on the LAN
```

## Where things live
- Scope (allowlist): `~/.config/ghost-netmanager/scope.json`
- Inventory: `~/.config/ghost-netmanager/inventory.json`
- Change log: `~/.config/ghost-netmanager/changes.log`
- Credentials: OS secret store or environment variables — **never** a file here.

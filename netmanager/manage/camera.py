"""View an owned camera's stream.

We build the RTSP URL for the camera using credentials from the secure store and
hand it to the user (or to ffmpeg/VLC). We never embed a guessed password; if no
credential is stored, we say so and stop.
"""
from __future__ import annotations

import shutil
import subprocess
import urllib.parse

from ..models import Device
from ..scope import Scope
from ..credentials import get_credential

# Common RTSP stream paths by vendor (first match wins; user can override).
RTSP_PATHS = {
    "axis": "/axis-media/media.amp",
    "hikvision": "/Streaming/Channels/101",
    "dahua": "/cam/realmonitor?channel=1&subtype=0",
    "generic": "/",
}


def _path_for(device: Device, override: str | None) -> str:
    if override:
        return override
    vendor = (device.vendor or "").lower()
    for key, path in RTSP_PATHS.items():
        if key != "generic" and key in vendor:
            return path
    return RTSP_PATHS["generic"]


def rtsp_url(device: Device, scope: Scope, *, path: str | None = None, port: int = 554) -> str:
    """Return a ready-to-open RTSP URL for an owned camera, with stored creds."""
    scope.require(ip=device.ip, mac=device.mac, action="connect to")
    user = get_credential(device.key, "username") or ""
    pw = get_credential(device.key, "password") or ""
    auth = ""
    if user:
        auth = urllib.parse.quote(user)
        if pw:
            auth += ":" + urllib.parse.quote(pw)
        auth += "@"
    stream_path = _path_for(device, path)
    return f"rtsp://{auth}{device.ip}:{port}{stream_path}"


def camera_info(device: Device, scope: Scope) -> dict:
    """A small summary the dashboard can show for an owned camera."""
    scope.require(ip=device.ip, mac=device.mac, action="query")
    has_creds = bool(get_credential(device.key, "password"))
    return {
        "ip": device.ip,
        "vendor": device.vendor or "unknown",
        "has_credentials": has_creds,
        "rtsp_url": rtsp_url(device, scope) if has_creds else None,
        "hint": None if has_creds else "Add a username/password for this camera to view it.",
    }


def open_in_player(url: str) -> bool:
    """Best-effort: hand the RTSP URL to ffplay/VLC if present on the host."""
    for player in ("ffplay", "vlc", "mpv"):
        if shutil.which(player):
            try:
                subprocess.Popen([player, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return True
            except Exception:
                continue
    return False

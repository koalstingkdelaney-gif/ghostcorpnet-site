"""Secure credential storage.

Credentials for the user's own devices (camera RTSP password, printer admin, etc.)
are NEVER written to the project's files or config. They live in one of:

  1. The OS secret store via `keyring` (macOS Keychain, Windows Credential Store,
     Secret Service / KWallet on Linux), when a backend is available.
  2. Environment variables, as a fallback for headless boxes and Termux on Android,
     using the pattern  GNM_CRED_<DEVICEKEY>_<FIELD>  (device key uppercased,
     ':' and '.' -> '_').

If neither is available, the tool runs in read-only / discovery mode for that
device rather than storing a secret anywhere insecure.
"""
from __future__ import annotations

import os
import re

try:  # keyring is optional; env-var fallback keeps Android/Termux working
    import keyring  # type: ignore
    _HAVE_KEYRING = True
except Exception:  # pragma: no cover - import guard
    keyring = None  # type: ignore
    _HAVE_KEYRING = False

_SERVICE = "ghost-netmanager"


def _env_name(device_key: str, field: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9]", "_", device_key).upper()
    return f"GNM_CRED_{safe}_{field.upper()}"


def _keyring_usable() -> bool:
    if not _HAVE_KEYRING:
        return False
    try:
        backend = keyring.get_keyring()
        name = backend.__class__.__name__.lower()
        # The "fail"/"null" backends don't actually store anything.
        return "fail" not in name and "null" not in name
    except Exception:
        return False


def set_credential(device_key: str, field: str, value: str) -> str:
    """Store a secret. Returns which backend was used ('keyring' or 'env')."""
    if _keyring_usable():
        keyring.set_password(_SERVICE, f"{device_key}:{field}", value)
        return "keyring"
    # Fallback: set only in this process's environment. We refuse to write it
    # to disk. The user is told to export it themselves for persistence.
    os.environ[_env_name(device_key, field)] = value
    return "env"


def get_credential(device_key: str, field: str) -> str | None:
    """Fetch a secret from keyring first, then the environment."""
    if _keyring_usable():
        val = keyring.get_password(_SERVICE, f"{device_key}:{field}")
        if val is not None:
            return val
    return os.environ.get(_env_name(device_key, field))


def delete_credential(device_key: str, field: str) -> None:
    if _keyring_usable():
        try:
            keyring.delete_password(_SERVICE, f"{device_key}:{field}")
        except Exception:
            pass
    os.environ.pop(_env_name(device_key, field), None)


def backend_status() -> str:
    return "keyring" if _keyring_usable() else "env-vars (no OS secret store found)"

"""Ghost NetManager — discover and manage the devices you own on your own network.

Legal / safety boundary (also in SECURITY.md and the README):
  * Discovery is passive / standard-protocol only, on a network you control.
  * Management and the security-audit / auto-fix modes only ever act on devices
    you own or have written authorization to test, declared in the Scope.
  * No unauthorized access, password brute-forcing, exploits, or taking control
    of anything you are not authorized to use. Scanning networks you don't own
    can be illegal — keep it to your own.
"""
from .models import Device, Service, Finding          # noqa: F401
from .scope import Scope, ScopeEntry, OutOfScope       # noqa: F401
from .discovery import discover                         # noqa: F401
from .audit import audit_device, audit_inventory        # noqa: F401

__version__ = "0.1.0"

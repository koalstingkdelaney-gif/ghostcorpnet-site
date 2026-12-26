"""Security-audit mode: ACTIVE checks against the user's OWN in-scope devices.

Every function here takes a Scope and refuses to touch anything not authorized.
It performs standard, non-destructive checks (TCP connect port scan, a single
pass default-credential check on opted-in gear, firmware/CVE lookup). There are
no exploit payloads and nothing is aimed off the local network.
"""
from .auditor import audit_device, audit_inventory  # noqa: F401

"""Passive / standard-protocol discovery of the local network.

Everything in this package is read-only listening or a plain sweep of the subnet
you are attached to: mDNS/Bonjour, SSDP/UPnP, an ONVIF probe for cameras, and an
ARP sweep. None of it tries to authenticate, guess passwords, or exploit anything.
"""
from .scanner import discover, Scanner  # noqa: F401

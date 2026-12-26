"""Manage devices the user owns: view a camera stream, read a printer's status.

Management is gated on scope (you own it) and uses credentials you supplied,
fetched from the secure store. Nothing here guesses passwords or logs in to gear
you have not provided credentials for.
"""
from .camera import rtsp_url, camera_info  # noqa: F401
from .printer import printer_status  # noqa: F401

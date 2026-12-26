"""Captured-style sample data so the parsers can be tested without a live LAN."""

# `ip neigh` style output
ARP_IP_NEIGH = """\
192.168.1.1 dev wlan0 lladdr d8:0d:17:aa:bb:cc REACHABLE
192.168.1.20 dev wlan0 lladdr e0:50:8b:11:22:33 STALE
192.168.1.45 dev wlan0 lladdr 00:1b:a9:44:55:66 REACHABLE
192.168.1.99 dev wlan0 lladdr 00:00:00:00:00:00 FAILED
"""

# `arp -a` style output
ARP_DASH_A = """\
router.lan (192.168.1.1) at d8:0d:17:aa:bb:cc [ether] on en0
camera.lan (192.168.1.20) at e0:50:8b:11:22:33 [ether] on en0
"""

# One SSDP M-SEARCH reply (router / IGD)
SSDP_ROUTER = (
    "HTTP/1.1 200 OK\r\n"
    "CACHE-CONTROL: max-age=1800\r\n"
    "LOCATION: http://192.168.1.1:5000/rootDesc.xml\r\n"
    "SERVER: Linux/3.14 UPnP/1.0 MiniUPnPd/1.9\r\n"
    "ST: urn:schemas-upnp-org:device:InternetGatewayDevice:1\r\n"
    "\r\n"
)

# ONVIF ProbeMatch (camera)
ONVIF_PROBEMATCH = (
    '<?xml version="1.0"?><SOAP-ENV:Envelope>'
    "<SOAP-ENV:Body><d:ProbeMatches><d:ProbeMatch>"
    "<d:XAddrs>http://192.168.1.20/onvif/device_service</d:XAddrs>"
    "</d:ProbeMatch></d:ProbeMatches></SOAP-ENV:Body></SOAP-ENV:Envelope>"
)

# mDNS-like record pieces (service_type, name, addresses, port, properties)
MDNS_PRINTER = (
    "_ipp._tcp.local.",
    "Brother HL-L2350DW._ipp._tcp.local.",
    ["192.168.1.45"],
    631,
    {b"ty": b"Brother HL-L2350DW"},
)
MDNS_CAMERA = (
    "_rtsp._tcp.local.",
    "FrontDoorCam._rtsp._tcp.local.",
    ["192.168.1.20"],
    554,
    {b"md": b"Hikvision DS-2CD"},
)

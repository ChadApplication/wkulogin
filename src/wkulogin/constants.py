"""Constants for WKU Login app."""

# Portal
LOGIN_URL = "https://login.wku.edu.cn:444/ac_portal/login.php"
PORTAL_CHECK_URL = "https://login.wku.edu.cn:444/"
INTERNET_CHECK_URL = "https://www.baidu.com"

# Network SSIDs by role
SSID_MAP = {
    "student": "WKU",
    "faculty": "WKU-FACULTY",
    "vpn": "WKU-VPN",
}

# Proxy tunnel
PROXY_PORT = 1080
PROXY_HOST = "127.0.0.1"
GCE_HOST = "nlm-proxy"

# Polling
POLL_INTERVAL_SECONDS = 10

# Config
CONFIG_DIR = "~/.wkulogin"
CONFIG_FILE = "config.yaml"

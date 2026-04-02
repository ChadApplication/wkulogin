"""Shared network utilities for macOS."""

import shutil
import subprocess

import httpx

from wkulogin.constants import INTERNET_CHECK_URL, PORTAL_CHECK_URL

NETWORKSETUP = shutil.which("networksetup") or "/usr/sbin/networksetup"


def get_wifi_interface() -> str | None:
    """Find the Wi-Fi interface (en0 or en1)."""
    for iface in ("en1", "en0"):
        try:
            result = subprocess.run(
                [NETWORKSETUP, "-getairportpower", iface],
                capture_output=True, text=True, timeout=5,
            )
            if "Wi-Fi Power" in result.stdout:
                return iface
        except (subprocess.TimeoutExpired, OSError):
            continue
    return None


def is_wifi_on() -> bool:
    iface = get_wifi_interface()
    if not iface:
        return False
    try:
        result = subprocess.run(
            [NETWORKSETUP, "-getairportpower", iface],
            capture_output=True, text=True, timeout=5,
        )
        return "On" in result.stdout
    except (subprocess.TimeoutExpired, OSError):
        return False


def set_wifi_on(on: bool) -> bool:
    iface = get_wifi_interface()
    if not iface:
        return False
    try:
        subprocess.run(
            [NETWORKSETUP, "-setairportpower", iface, "on" if on else "off"],
            capture_output=True, text=True, timeout=10,
        )
        return True
    except (subprocess.TimeoutExpired, OSError):
        return False


def has_ip() -> bool:
    iface = get_wifi_interface()
    if not iface:
        return False
    try:
        result = subprocess.run(
            ["ipconfig", "getifaddr", iface],
            capture_output=True, text=True, timeout=5,
        )
        return result.returncode == 0 and result.stdout.strip() != ""
    except (subprocess.TimeoutExpired, OSError):
        return False


def check_internet() -> bool:
    try:
        r = httpx.get(INTERNET_CHECK_URL, timeout=5, verify=False)
        return r.status_code == 200
    except Exception:
        return False


def portal_reachable() -> bool:
    try:
        r = httpx.get(PORTAL_CHECK_URL, timeout=5, verify=False, follow_redirects=False)
        return r.status_code in (200, 302)
    except Exception:
        return False


def connect_to_ssid(ssid: str) -> bool:
    """Try to connect to a specific Wi-Fi network."""
    iface = get_wifi_interface()
    if not iface:
        return False
    try:
        subprocess.run(
            [NETWORKSETUP, "-setairportnetwork", iface, ssid],
            capture_output=True, text=True, timeout=20,
        )
        return True
    except (subprocess.TimeoutExpired, OSError):
        return False

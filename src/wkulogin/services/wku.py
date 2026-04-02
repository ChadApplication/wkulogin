"""WKU campus portal login/logout service."""

import time

import httpx

from wkulogin import config
from wkulogin.constants import LOGIN_URL, SSID_MAP
from wkulogin.services import network


def get_target_ssid() -> str:
    """Get target SSID based on user role."""
    role = config.get("role", "student")
    return SSID_MAP.get(role, "WKU")


def status() -> dict:
    """Get current WKU login status."""
    wifi_on = network.is_wifi_on()
    has_ip = network.has_ip() if wifi_on else False
    internet = network.check_internet() if has_ip else False
    portal = network.portal_reachable() if has_ip else False
    on_campus = portal

    return {
        "wifi_on": wifi_on,
        "has_ip": has_ip,
        "on_campus": on_campus,
        "portal_captive": portal and not internet,
        "internet": internet,
        "logged_in": internet and on_campus,
        "target_ssid": get_target_ssid(),
    }


def login() -> dict:
    """Full login flow: Wi-Fi on -> connect SSID -> portal auth."""
    username = config.get("username", "")
    password = config.get("password", "")

    if not username or not password:
        return {"success": False, "message": "credentials_required"}

    # Step 1: Wi-Fi on
    if not network.is_wifi_on():
        network.set_wifi_on(True)
        time.sleep(3)
        if not network.is_wifi_on():
            return {"success": False, "message": "wifi_failed"}

    # Step 2: Connect to target SSID
    ssid = get_target_ssid()
    if not network.has_ip():
        network.connect_to_ssid(ssid)
        for _ in range(10):
            time.sleep(2)
            if network.has_ip():
                break
        if not network.has_ip():
            return {"success": False, "message": "no_network"}
    time.sleep(3)

    # Step 3: Already connected?
    if network.check_internet():
        return {"success": True, "message": "already_connected"}

    # Step 4: Portal reachable?
    if not network.portal_reachable():
        return {"success": False, "message": "not_on_campus"}

    # Step 5: Portal login
    time.sleep(2)
    payload = {
        "opr": "pwdLogin",
        "userName": username,
        "pwd": password,
        "rememberPwd": "0",
    }

    for attempt in range(1, 4):
        try:
            resp = httpx.post(LOGIN_URL, data=payload, verify=False, timeout=10)
            result = resp.json()
            if result.get("success"):
                time.sleep(2)
                return {
                    "success": True,
                    "message": result.get("msg", "OK"),
                    "internet": network.check_internet(),
                }
        except httpx.ConnectError:
            pass
        except Exception:
            pass
        if attempt < 3:
            time.sleep(2)

    return {"success": False, "message": "login_failed"}


def logout() -> dict:
    """Logout from WKU portal."""
    username = config.get("username", "")
    try:
        resp = httpx.post(
            LOGIN_URL,
            data={"opr": "logout", "userName": username},
            verify=False,
            timeout=10,
        )
        result = resp.json()
        return {"success": True, "message": result.get("msg", "done")}
    except Exception as e:
        return {"success": False, "message": str(e)}

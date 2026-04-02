"""GCE SOCKS5 proxy tunnel + browser proxy service."""

import shutil
import subprocess
import time

from wkulogin.constants import GCE_HOST, PROXY_HOST, PROXY_PORT

LSOF = shutil.which("lsof") or "/usr/sbin/lsof"
PKILL = shutil.which("pkill") or "/usr/bin/pkill"
KILL = shutil.which("kill") or "/bin/kill"
AUTOSSH = shutil.which("autossh") or "/opt/homebrew/bin/autossh"
NETWORKSETUP = shutil.which("networksetup") or "/usr/sbin/networksetup"
ROUTE = shutil.which("route") or "/usr/sbin/route"


def _detect_network_service() -> str:
    try:
        route_result = subprocess.run(
            [ROUTE, "-n", "get", "default"],
            capture_output=True, text=True, timeout=5,
        )
        iface = ""
        for line in route_result.stdout.splitlines():
            if "interface:" in line:
                iface = line.split("interface:")[-1].strip()
                break
        if iface:
            hw_result = subprocess.run(
                [NETWORKSETUP, "-listallhardwareports"],
                capture_output=True, text=True, timeout=5,
            )
            lines = hw_result.stdout.splitlines()
            for i, line in enumerate(lines):
                if f"Device: {iface}" in line and i > 0:
                    return lines[i - 1].replace("Hardware Port: ", "")
    except (subprocess.TimeoutExpired, OSError):
        pass
    return "Wi-Fi"


def tunnel_running() -> bool:
    try:
        result = subprocess.run(
            [LSOF, "-i", f":{PROXY_PORT}", "-sTCP:LISTEN", "-t"],
            capture_output=True, text=True, timeout=5,
        )
        return result.returncode == 0 and result.stdout.strip() != ""
    except (subprocess.TimeoutExpired, OSError):
        return False


def tunnel_pid() -> str | None:
    try:
        result = subprocess.run(
            [LSOF, "-i", f":{PROXY_PORT}", "-sTCP:LISTEN", "-t"],
            capture_output=True, text=True, timeout=5,
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip().split("\n")[0]
    except (subprocess.TimeoutExpired, OSError):
        pass
    return None


def browser_proxy_on() -> bool:
    svc = _detect_network_service()
    try:
        result = subprocess.run(
            [NETWORKSETUP, "-getsocksfirewallproxy", svc],
            capture_output=True, text=True, timeout=5,
        )
        for line in result.stdout.splitlines():
            if line.startswith("Enabled:"):
                return "Yes" in line
    except (subprocess.TimeoutExpired, OSError):
        pass
    return False


def status() -> dict:
    tun = tunnel_running()
    browser = browser_proxy_on()

    # Failsafe: tunnel dead + browser on = blackout
    auto_disabled = False
    if not tun and browser:
        set_browser_proxy(False)
        browser = False
        auto_disabled = True

    return {
        "tunnel_alive": tun,
        "browser_proxy": browser,
        "port": PROXY_PORT,
        "pid": tunnel_pid() if tun else None,
        "auto_disabled": auto_disabled,
    }


def start_tunnel() -> dict:
    if tunnel_running():
        return {"success": True, "message": "already_running"}
    try:
        subprocess.Popen(
            [AUTOSSH, "-M", "0", "-f", "-N", "-D", str(PROXY_PORT),
             "-o", "ServerAliveInterval=30",
             "-o", "ServerAliveCountMax=3",
             "-o", "ExitOnForwardFailure=yes",
             GCE_HOST],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        for _ in range(10):
            time.sleep(0.5)
            if tunnel_running():
                return {"success": True, "message": "tunnel_started"}
        return {"success": False, "message": "tunnel_timeout"}
    except OSError as e:
        return {"success": False, "message": str(e)}


def stop_tunnel() -> dict:
    if not tunnel_running():
        return {"success": True, "message": "already_stopped"}
    try:
        subprocess.run([PKILL, "-f", f"autossh.*-D {PROXY_PORT}"],
                       timeout=5, capture_output=True)
        subprocess.run([PKILL, "-f", f"ssh.*-D {PROXY_PORT}"],
                       timeout=5, capture_output=True)
        time.sleep(0.5)
        if not tunnel_running():
            return {"success": True, "message": "tunnel_stopped"}
        pid = tunnel_pid()
        if pid:
            subprocess.run([KILL, "-9", pid], timeout=5, capture_output=True)
        return {"success": True, "message": "tunnel_stopped_forced"}
    except (subprocess.TimeoutExpired, OSError) as e:
        return {"success": False, "message": str(e)}


def set_browser_proxy(on: bool) -> dict:
    svc = _detect_network_service()
    try:
        if on:
            if not tunnel_running():
                return {"success": False, "message": "tunnel_not_running"}
            subprocess.run(
                [NETWORKSETUP, "-setsocksfirewallproxy", svc, PROXY_HOST, str(PROXY_PORT)],
                timeout=5, capture_output=True,
            )
            subprocess.run(
                [NETWORKSETUP, "-setsocksfirewallproxystate", svc, "on"],
                timeout=5, capture_output=True,
            )
            subprocess.run(
                [NETWORKSETUP, "-setproxybypassdomains", svc,
                 "*.local", "169.254/16", "127.0.0.1", "localhost",
                 "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"],
                timeout=5, capture_output=True,
            )
            return {"success": True, "message": "browser_proxy_on"}
        else:
            subprocess.run(
                [NETWORKSETUP, "-setsocksfirewallproxystate", svc, "off"],
                timeout=5, capture_output=True,
            )
            return {"success": True, "message": "browser_proxy_off"}
    except (subprocess.TimeoutExpired, OSError) as e:
        return {"success": False, "message": str(e)}

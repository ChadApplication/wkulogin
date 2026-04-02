"""WKU Login - Web UI server."""

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

from wkulogin import config, constants
from wkulogin.services import wku, proxy

app = FastAPI(title="WKU Login", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

HTML_FILE = Path(__file__).parent / "web" / "index.html"


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML_FILE.read_text(encoding="utf-8")


@app.get("/api/status")
def status():
    ws = wku.status()
    ps = proxy.status()
    cfg = config.load()
    return {
        "wku": ws,
        "proxy": ps,
        "config": {
            "role": cfg.get("role", "student"),
            "language": cfg.get("language", "en"),
            "auto_login": cfg.get("auto_login", False),
            "has_credentials": config.has_credentials(),
            "target_ssid": constants.SSID_MAP.get(cfg.get("role", "student"), "WKU"),
        },
    }


@app.post("/api/wku/login")
def wku_login():
    return wku.login()


@app.post("/api/wku/logout")
def wku_logout():
    return wku.logout()


@app.post("/api/proxy/tunnel/{action}")
def tunnel_control(action: str):
    if action == "start":
        return proxy.start_tunnel()
    elif action == "stop":
        return proxy.stop_tunnel()
    return {"success": False, "message": f"Invalid: {action}"}


@app.post("/api/proxy/browser/{action}")
def browser_control(action: str):
    if action in ("on", "off"):
        return proxy.set_browser_proxy(action == "on")
    return {"success": False, "message": f"Invalid: {action}"}


@app.post("/api/config")
def update_config(data: dict):
    for key in ("role", "language", "auto_login", "username", "password"):
        if key in data:
            config.set_value(key, data[key])
    return {"success": True}


@app.post("/api/auto/{action}")
def auto_toggle(action: str):
    config.set_value("auto_login", action == "on")
    return {"success": True, "auto_login": action == "on"}

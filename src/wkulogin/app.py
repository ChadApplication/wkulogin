"""WKU Login - macOS menubar app.

Manages WKU campus portal login and GCE proxy tunnel from the menu bar.
"""

import threading

import rumps

from wkulogin import config, constants, i18n
from wkulogin.i18n import t
from wkulogin.services import network, proxy, wku

# Status icons (Unicode circles)
ON = "\U0001F7E2"   # green circle
WARN = "\U0001F7E1" # yellow circle
OFF = "\u26AA"       # white/gray circle


class WKULoginApp(rumps.App):

    def __init__(self):
        cfg = config.load()
        i18n.set_language(cfg.get("language", "en"))
        super().__init__(t("app_name"), quit_button=None)

        # State
        self._auto_login = cfg.get("auto_login", False)

        # Build menu
        self._build_menu()

        # Start background monitor
        self._timer = rumps.Timer(self._poll, 10)
        self._timer.start()

        # First-run: prompt credentials
        if not config.has_credentials():
            rumps.Timer(self._prompt_credentials_delayed, 1).start()

    def _prompt_credentials_delayed(self, _):
        """Show credentials dialog after app starts."""
        self._show_preferences(None)
        _.stop()

    def _build_menu(self):
        """Build the dropdown menu."""
        cfg = config.load()
        role = cfg.get("role", "student")
        ssid = wku.get_target_ssid()

        self.menu.clear()

        # -- Campus Login section --
        self._campus_header = rumps.MenuItem(
            f"{t('campus_login')} ({ssid})", callback=None
        )
        self._campus_header.set_callback(None)
        self._campus_status = rumps.MenuItem(f"  {OFF} --")
        self._campus_status.set_callback(None)
        self._btn_login = rumps.MenuItem(f"  {t('action.login')}", callback=self._do_login)
        self._btn_logout = rumps.MenuItem(f"  {t('action.logout')}", callback=self._do_logout)

        # -- Proxy section --
        self._proxy_header = rumps.MenuItem(t("proxy_tunnel"), callback=None)
        self._proxy_header.set_callback(None)
        self._tunnel_status = rumps.MenuItem(f"  {OFF} --")
        self._tunnel_status.set_callback(None)
        self._btn_tunnel = rumps.MenuItem(f"  {t('action.start')} Tunnel", callback=self._toggle_tunnel)
        self._browser_status = rumps.MenuItem(f"  {OFF} --")
        self._browser_status.set_callback(None)
        self._btn_browser = rumps.MenuItem(f"  {t('action.enable')} Browser", callback=self._toggle_browser)

        # -- Auto-login toggle --
        self._btn_auto = rumps.MenuItem(
            t("auto_login"),
            callback=self._toggle_auto,
        )
        self._btn_auto.state = self._auto_login

        # -- Role selector --
        role_labels = {
            "student": t("settings.student"),
            "faculty": t("settings.faculty"),
            "vpn": "VPN",
        }
        self._role_menu = rumps.MenuItem(t("settings.role"))
        for r, label in role_labels.items():
            item = rumps.MenuItem(f"  {label} ({constants.SSID_MAP[r]})", callback=self._make_role_callback(r))
            item.state = (r == role)
            self._role_menu.add(item)

        # -- Language selector --
        self._lang_menu = rumps.MenuItem(t("menu.language"))
        for code, label in [("en", "English"), ("ko", "한국어"), ("zh", "中文")]:
            item = rumps.MenuItem(f"  {label}", callback=self._make_lang_callback(code))
            item.state = (code == i18n.current())
            self._lang_menu.add(item)

        # -- Preferences --
        self._btn_prefs = rumps.MenuItem(t("menu.preferences"), callback=self._show_preferences)
        self._btn_quit = rumps.MenuItem(t("menu.quit"), callback=self._quit)

        # Assemble
        self.menu = [
            self._campus_header,
            self._campus_status,
            self._btn_login,
            self._btn_logout,
            None,  # separator
            self._proxy_header,
            self._tunnel_status,
            self._btn_tunnel,
            self._browser_status,
            self._btn_browser,
            None,
            self._btn_auto,
            None,
            self._role_menu,
            self._lang_menu,
            self._btn_prefs,
            None,
            self._btn_quit,
        ]

        # Initial poll
        self._update_status()

    def _update_status(self):
        """Update all status displays."""
        # WKU status
        ws = wku.status()
        if ws["logged_in"]:
            self._campus_status.title = f"  {ON} {t('status.authenticated')}"
            self.icon = None  # default
            self.title = f"{ON}"
        elif ws["portal_captive"]:
            self._campus_status.title = f"  {WARN} {t('status.portal_required')}"
            self.title = f"{WARN}"
        elif ws["on_campus"]:
            self._campus_status.title = f"  {WARN} {t('status.on_campus')}"
            self.title = f"{WARN}"
        elif not ws["wifi_on"]:
            self._campus_status.title = f"  {OFF} {t('status.wifi_off')}"
            self.title = f"{OFF}"
        elif not ws["has_ip"]:
            self._campus_status.title = f"  {OFF} {t('status.no_network')}"
            self.title = f"{OFF}"
        else:
            self._campus_status.title = f"  {OFF} {t('status.off_campus')}"
            self.title = f"{OFF}"

        # Proxy status
        ps = proxy.status()
        if ps["tunnel_alive"]:
            self._tunnel_status.title = f"  {ON} {t('status.tunnel_up')} :{ps['port']}"
            self._btn_tunnel.title = f"  {t('action.stop')} Tunnel"
        else:
            self._tunnel_status.title = f"  {OFF} {t('status.tunnel_down')}"
            self._btn_tunnel.title = f"  {t('action.start')} Tunnel"

        if ps["browser_proxy"]:
            self._browser_status.title = f"  {ON} {t('status.browser_on')}"
            self._btn_browser.title = f"  {t('action.disable')} Browser"
        else:
            self._browser_status.title = f"  {OFF} {t('status.browser_off')}"
            self._btn_browser.title = f"  {t('action.enable')} Browser"

        # Composite icon
        if ws["logged_in"] and ps["tunnel_alive"]:
            self.title = f"{ON}"
        elif ws["logged_in"] or ps["tunnel_alive"]:
            self.title = f"{WARN}"

    def _poll(self, _):
        """Background polling: update status + auto-login."""
        self._update_status()

        # Auto-login logic
        if self._auto_login:
            ws = wku.status()
            if ws["on_campus"] and ws["portal_captive"]:
                threading.Thread(target=wku.login, daemon=True).start()

    # --- Actions ---

    def _do_login(self, _):
        if not config.has_credentials():
            rumps.alert(t("settings.credentials_required"))
            return
        threading.Thread(target=self._login_thread, daemon=True).start()

    def _login_thread(self):
        result = wku.login()
        if result["success"]:
            rumps.notification(t("app_name"), "", result["message"])
        else:
            rumps.notification(t("app_name"), "", result["message"])
        self._update_status()

    def _do_logout(self, _):
        threading.Thread(target=self._logout_thread, daemon=True).start()

    def _logout_thread(self):
        result = wku.logout()
        rumps.notification(t("app_name"), "", result["message"])
        self._update_status()

    def _toggle_tunnel(self, _):
        if proxy.tunnel_running():
            result = proxy.stop_tunnel()
        else:
            result = proxy.start_tunnel()
        rumps.notification(t("app_name"), "", result["message"])
        self._update_status()

    def _toggle_browser(self, _):
        on = proxy.browser_proxy_on()
        result = proxy.set_browser_proxy(not on)
        rumps.notification(t("app_name"), "", result["message"])
        self._update_status()

    def _toggle_auto(self, sender):
        self._auto_login = not self._auto_login
        sender.state = self._auto_login
        config.set_value("auto_login", self._auto_login)

    def _make_role_callback(self, role):
        def callback(_):
            config.set_value("role", role)
            self._build_menu()
        return callback

    def _make_lang_callback(self, code):
        def callback(_):
            config.set_value("language", code)
            i18n.set_language(code)
            self._build_menu()
        return callback

    def _show_preferences(self, _):
        """Prompt for username and password."""
        cfg = config.load()

        w = rumps.Window(
            message=t("settings.username"),
            title=t("settings.title"),
            default_text=cfg.get("username", ""),
            ok=t("settings.save"),
            cancel=t("settings.cancel"),
        )
        resp = w.run()
        if not resp.clicked:
            return
        username = resp.text.strip()

        w2 = rumps.Window(
            message=t("settings.password"),
            title=t("settings.title"),
            default_text="",
            ok=t("settings.save"),
            cancel=t("settings.cancel"),
        )
        resp2 = w2.run()
        if not resp2.clicked:
            return
        password = resp2.text.strip()

        if username and password:
            config.set_value("username", username)
            config.set_value("password", password)
            rumps.notification(t("app_name"), "", t("settings.saved"))

    def _quit(self, _):
        rumps.quit_application()


def main():
    WKULoginApp().run()


if __name__ == "__main__":
    main()

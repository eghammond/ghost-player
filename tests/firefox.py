"""Drives a throwaway headless Firefox with the extension loaded.

Your own Firefox profile is never touched.
"""
import json
import os
import shutil
import socket
import subprocess
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIREFOX = "/Applications/Firefox.app/Contents/MacOS/firefox"
PREFS = {
    "browser.aboutwelcome.enabled": False,
    "browser.shell.checkDefaultBrowser": False,
    "datareporting.policy.dataSubmissionEnabled": False,
    "toolkit.telemetry.enabled": False,
    "app.update.enabled": False,
    "widget.macos.native-context-menus": False,
    "media.autoplay.default": 0,
}

class Firefox:
    def __init__(self, extension=os.path.join(ROOT, "extension")):
        self.extension = extension

    def __enter__(self):
        self.dir = tempfile.mkdtemp(prefix="quiet-player-test-")
        self.process = None
        try:
            self._start()
        except BaseException:
            self.__exit__()
            raise
        return self

    def __exit__(self, *_):
        if self.process:
            if hasattr(self, "socket"):
                self.socket.close()
            self.process.terminate()
            self.process.wait(20)
        shutil.rmtree(self.dir, ignore_errors=True)

    def _start(self):
        with open(os.path.join(self.extension, "manifest.json")) as file:
            self.id = json.load(file)["browser_specific_settings"]["gecko"]["id"]
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        profile = os.path.join(self.dir, "profile")
        os.makedirs(profile)
        with open(os.path.join(profile, "user.js"), "w") as file:
            for name, value in {**PREFS, "marionette.port": port}.items():
                file.write(f"user_pref({json.dumps(name)}, {json.dumps(value)});\n")
        self.process = subprocess.Popen(
            [FIREFOX, "--headless", "--no-remote", "--marionette", "--profile", profile],
            env={**os.environ, "MOZ_REMOTE_ALLOW_SYSTEM_ACCESS": "1"},
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        self.buffer, self.message_id = b"", 0
        for _ in range(60):
            try:
                self.socket = socket.create_connection(("127.0.0.1", port))
                break
            except OSError:
                time.sleep(0.5)
        else:
            raise RuntimeError("Firefox did not start")
        self.socket.settimeout(60)
        self._receive()
        self.command("WebDriver:NewSession", capabilities={"alwaysMatch": {"pageLoadStrategy": "none"}})
        self.command("Addon:Install", path=self.extension, temporary=True)
        time.sleep(1)

    def _receive(self):
        while b":" not in self.buffer:
            self.buffer += self.socket.recv(65536)
        size, rest = self.buffer.split(b":", 1)
        while len(rest) < int(size):
            rest += self.socket.recv(65536)
        self.buffer = rest[int(size):]
        return json.loads(rest[:int(size)])

    def command(self, name, **parameters):
        self.message_id += 1
        body = json.dumps([0, self.message_id, name, parameters]).encode()
        self.socket.sendall(str(len(body)).encode() + b":" + body)
        _, _, error, result = self._receive()
        if error:
            raise RuntimeError(f"{name}: {error['message']}")
        return result

    def page(self, script, *args):
        """Runs a script in the selected tab's page."""
        self._switch_to_selected_tab()
        return self.command("WebDriver:ExecuteScript", script=script, args=list(args))["value"]

    def chrome(self, script, *args):
        """Runs a script in Firefox's own window."""
        self.command("Marionette:SetContext", value="chrome")
        try:
            return self.command("WebDriver:ExecuteScript", script=script, args=list(args))["value"]
        finally:
            self.command("Marionette:SetContext", value="content")

    def _switch_to_selected_tab(self):
        index = self.chrome("return gBrowser.tabs.indexOf(gBrowser.selectedTab)")
        self.command("WebDriver:SwitchToWindow", handle=self.command("WebDriver:GetWindowHandles")[index], focus=False)

    def go(self, url, wait=3):
        """Loads a URL in the selected tab, like the address bar."""
        self.chrome("""gBrowser.selectedBrowser.fixupAndLoadURIString(arguments[0], {
            triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal() })""", url)
        time.sleep(wait)

    def open_link(self, url):
        """Opens a URL in a new tab, like a link from another app."""
        self.chrome("window.openTrustedLinkIn(arguments[0], 'tab', { inBackground: false })", url)
        time.sleep(2)

    def click(self, x, y, button=0):
        self._switch_to_selected_tab()
        self.command("WebDriver:PerformActions", actions=[{
            "type": "pointer", "id": "mouse", "parameters": {"pointerType": "mouse"},
            "actions": [{"type": "pointerMove", "x": x, "y": y, "duration": 50},
                        {"type": "pointerDown", "button": button}, {"type": "pointerUp", "button": button}]}])
        time.sleep(1)

    def tabs(self):
        return self.chrome("return gBrowser.tabs.map(tab => tab.linkedBrowser.currentURI.spec)")

    def reset(self):
        """Back to one tab on example.com, with no cookies."""
        self.chrome("while (gBrowser.tabs.length > 1) gBrowser.removeTab(gBrowser.tabs[gBrowser.tabs.length - 1])")
        self.go("https://example.com/", 1.5)
        self.chrome("Services.cookies.removeAll()")

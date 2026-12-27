"""End-to-end tests in a throwaway Firefox. Run: python3 tests/test_firefox.py (needs internet)

YouTube cuts embedded playback short in automated browsers, so these only watch the first seconds of a
video. docs/checklist.md covers longer playback in a normal Firefox.
"""
import time
import unittest

from firefox import Firefox

A, B = "jNQXAC9IVRw", "aqz-KE-bpKQ"
YOUTUBE_ONLY = "Und6KgNjUcM"  # an NFL video that refuses to be embedded
WATCH = "https://www.youtube.com/watch?v="
HOME = "https://example.com/"
RESTORE = """SessionStore.setBrowserState(JSON.stringify({ windows: [{ selected: 1, tabs: arguments[0].map(
    url => ({ entries: [{ url, triggeringPrincipal_base64: null }], index: 1 })) }] }))"""


class GhostPlayerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.firefox = cls.enterClassContext(Firefox())
        cls.base = cls.extension("return extension.baseURI.spec")

    def setUp(self):
        self.set_state(enabled=True, pausedUntil=0)
        self.firefox.reset()

    @classmethod
    def extension(cls, script):
        return cls.firefox.chrome("""
            const { ExtensionParent } = ChromeUtils.importESModule(
              "resource://gre/modules/ExtensionParent.sys.mjs");
            const extension = ExtensionParent.GlobalManager.getExtension(arguments[0]);
        """ + script, cls.firefox.id)

    def button_title(self):
        return self.extension("""return extension.apiManager.global.browserActionFor(extension)
            .action.getProperty(null, "title")""")

    def open_page(self, page):
        self.firefox.chrome("gBrowser.selectedTab = gBrowser.addTrustedTab(arguments[0])", self.base + page)
        time.sleep(1.5)

    def set_state(self, **state):
        self.open_page("popup.html")
        self.firefox.page("browser.storage.local.set(arguments[0])", state)
        time.sleep(0.5)

    def text(self):
        return self.firefox.page("return document.body.innerText")

    def select(self, index):
        self.firefox.chrome("gBrowser.selectedTab = gBrowser.tabs[arguments[0]]", index)

    def in_player(self, script):
        """Runs a script inside YouTube's player in the selected tab."""
        self.firefox.page("return 1")
        frame = self.firefox.command("WebDriver:FindElement", using="css selector", value="iframe")["value"]
        self.firefox.command("WebDriver:SwitchToFrame", element=next(iter(frame.values())))
        try:
            return self.firefox.command("WebDriver:ExecuteScript", script=script, args=[])["value"]
        finally:
            self.firefox.command("WebDriver:SwitchToFrame", id=None)

    def wait_for_position(self, seconds):
        for _ in range(20):
            position = self.in_player("return document.querySelector('video')?.currentTime || 0")
            if position > seconds:
                return position
            time.sleep(1)
        self.fail(f"the video did not get past {seconds} seconds")

    def assertPlayer(self, tab, video):
        self.assertTrue(self.firefox.tabs()[tab].startswith(f"{self.base}player.html?v={video}"), self.firefox.tabs())

    def add_link(self, url):
        self.firefox.page("""document.body.innerHTML = "";
            const link = document.createElement("a"); link.href = arguments[0]; link.textContent = "video";
            link.style = "position:fixed;left:0;top:0;width:200px;height:200px"; document.body.append(link)""", url)

    def choose_from_menu(self, label):
        self.firefox.click(50, 50, button=2)
        chosen = self.firefox.chrome("""
            const menu = document.getElementById("contentAreaContextMenu");
            const item = [...menu.querySelectorAll("menuitem")].find(i => i.label === arguments[0] && !i.hidden);
            item?.doCommand(); menu.hidePopup(); return Boolean(item)""", label)
        self.assertTrue(chosen, f"{label} is not in the right-click menu")
        time.sleep(3)

    # Playing

    def test_plays_from_timestamp_without_cookies(self):
        self.firefox.go(f"https://youtu.be/{B}?t=20")
        self.assertPlayer(0, B)
        self.assertLess(self.wait_for_position(21), 40)
        self.assertIn("Big Buck Bunny", self.text())
        self.assertIn("Blender", self.text())
        self.assertEqual(self.firefox.chrome("return Services.cookies.cookies.map(c => c.host)"), [])

    def test_back_returns_to_previous_page(self):
        self.firefox.go(WATCH + A)
        self.firefox.chrome("gBrowser.goBack()")
        time.sleep(3)
        self.assertEqual(self.firefox.tabs(), [HOME])

    def test_shorts_link_in_new_tab(self):
        self.firefox.open_link(f"http://www.youtube.com/shorts/{B}")
        self.assertPlayer(1, B)

    def test_click_inside_youtube(self):
        self.firefox.go("https://www.youtube.com/@Blender/videos", 7)
        self.assertIn("@Blender", self.firefox.tabs()[0])
        find = """const link = [...document.querySelectorAll('a[href*="/watch?v="]')]
            .find(a => a.getBoundingClientRect().width > 50);"""
        self.firefox.page(find + "link.scrollIntoView({ block: 'center' })")
        time.sleep(1)
        x, y = self.firefox.page(find + """const box = link.getBoundingClientRect();
            return [Math.round(box.x + box.width / 2), Math.round(box.y + box.height / 2)]""")
        self.firefox.click(x, y)
        time.sleep(2)
        self.assertIn("player.html", self.firefox.tabs()[0])

    def test_watch_on_youtube_keeps_position(self):
        self.firefox.go(f"https://youtu.be/{B}?t=20")
        self.wait_for_position(22)
        self.firefox.page("document.getElementById('watch').click()")
        time.sleep(4)
        url = self.firefox.tabs()[0]
        self.assertTrue(url.startswith(WATCH + B), url)
        self.assertGreaterEqual(int(url.split("t=")[1].rstrip("s")), 21)

    # Problems

    def test_video_that_refuses_offers_youtube(self):
        self.firefox.go(WATCH + YOUTUBE_ONLY, 8)
        self.assertIn("only allows this video to play on YouTube", self.text())
        self.assertNotIn("Try again", self.text())
        self.firefox.page("document.getElementById('watch').click()")
        time.sleep(4)
        self.assertTrue(self.firefox.tabs()[0].startswith(WATCH + YOUTUBE_ONLY))

    def test_offline(self):
        self.firefox.chrome("Services.io.offline = true")
        self.addCleanup(self.firefox.chrome, "Services.io.offline = false")
        self.open_page(f"player.html?v={A}")
        time.sleep(15)
        self.assertIn("Check your connection", self.text())
        self.assertIn("Try again", self.text())

    def test_bad_address(self):
        self.open_page("player.html?v=nonsense")
        self.assertIn("isn't a YouTube video link", self.text())
        self.assertNotIn("Watch on YouTube", self.text())

    # Tabs Firefox brings back

    def test_restored_youtube_tabs_stay_on_youtube(self):
        self.firefox.chrome(RESTORE, [WATCH + A, HOME, WATCH + B])
        time.sleep(5)
        self.select(2)
        time.sleep(4)
        self.assertEqual(self.firefox.tabs(), [WATCH + A, HOME, WATCH + B])

    # Menus

    def test_menu_opens_on_youtube(self):
        self.add_link(f"https://youtu.be/{A}")
        self.choose_from_menu("Open on YouTube Instead")
        self.assertIn("youtube.com", self.firefox.tabs()[1])

    def test_menus_open_player_while_off(self):
        self.set_state(enabled=False)
        self.firefox.reset()
        self.add_link(f"https://youtu.be/{A}")
        self.choose_from_menu("Open in Ghost Player")
        self.assertEqual(self.firefox.tabs()[0], HOME)
        self.assertPlayer(1, A)

    def test_switch_and_pause(self):
        self.open_page("popup.html")
        press = lambda id: (self.firefox.page("document.getElementById(arguments[0]).click()", id), time.sleep(1))
        press("pause")
        self.assertIn("Paused until", self.text())
        self.assertTrue(self.button_title().endswith("paused"))
        self.firefox.open_link(WATCH + A)
        self.assertTrue(self.firefox.tabs()[2].startswith(WATCH + A))
        self.select(1)
        press("pause")
        self.assertTrue(self.button_title().endswith("on"))
        press("enabled")
        self.assertIn("Videos open on YouTube", self.text())
        self.assertTrue(self.button_title().endswith("off"))

    def test_pause_runs_out(self):
        self.set_state(pausedUntil=int(time.time() * 1000) + 3000)
        self.assertTrue(self.button_title().endswith("paused"))
        time.sleep(4)
        self.assertTrue(self.button_title().endswith("on"))
        self.firefox.open_link(WATCH + A)
        self.assertPlayer(-1, A)


if __name__ == "__main__":
    unittest.main(verbosity=2)

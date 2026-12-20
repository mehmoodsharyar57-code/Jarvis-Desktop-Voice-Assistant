"""Headless background website automation for 59 KING JARVIS."""
from __future__ import annotations
from pathlib import Path
from urllib.parse import urlparse


class BackgroundBrowser:
    """A user-started, headless browser session. Requires Playwright and a browser binary."""
    def __init__(self):
        self._playwright = None
        self._browser = None
        self._page = None

    @staticmethod
    def _valid_url(url):
        parsed = urlparse(str(url).strip())
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("صرف مکمل HTTP یا HTTPS ویب سائٹ لنک دیں۔")
        return str(url).strip()

    def open(self, url, timeout_ms=30000):
        url = self._valid_url(url)
        try:
            from playwright.sync_api import sync_playwright
        except Exception as exc:
            raise RuntimeError("Background browser کے لیے playwright انسٹال کریں: pip install playwright") from exc
        self.close()
        self._playwright = sync_playwright().start()
        try:
            try:
                self._browser = self._playwright.chromium.launch(headless=True, channel="chrome")
            except Exception:
                self._browser = self._playwright.chromium.launch(headless=True)
            self._page = self._browser.new_page()
            self._page.set_default_timeout(max(1000, min(int(timeout_ms), 60000)))
            self._page.goto(url, wait_until="domcontentloaded")
            return self.status()
        except Exception:
            self.close()
            raise

    def _require_page(self):
        if self._page is None or self._page.is_closed():
            raise RuntimeError("پہلے بیک گراؤنڈ براؤزر میں ویب سائٹ کھولیں۔")
        return self._page

    def status(self):
        page = self._require_page()
        return {"url": page.url, "title": page.title(), "open": True}

    def read_text(self, max_chars=12000):
        page = self._require_page()
        text = page.locator("body").inner_text()
        return text[:max(100, min(int(max_chars), 50000))]

    def scroll(self, direction="down", pixels=650):
        page = self._require_page()
        amount = max(50, min(abs(int(pixels)), 3000))
        page.evaluate("(v) => window.scrollBy(0, v)", amount if direction == "down" else -amount)
        return page.evaluate("() => ({x: window.scrollX, y: window.scrollY})")

    def click(self, selector):
        if not str(selector).strip():
            raise ValueError("بٹن یا عنصر کا CSS selector لکھیں۔")
        self._require_page().locator(selector).first.click()
        return True

    def keyboard(self, keys):
        """Send a Playwright keyboard shortcut, e.g. Control+A or Enter."""
        if not str(keys).strip():
            raise ValueError("کی بورڈ کمانڈ خالی ہے۔")
        self._require_page().keyboard.press(str(keys).strip())
        return True

    def type_text(self, text, selector=None):
        page = self._require_page()
        if selector:
            page.locator(selector).first.fill(str(text))
        else:
            page.keyboard.type(str(text))
        return True

    def fill_form(self, fields):
        """Fill a mapping of CSS selectors to values; never submits automatically."""
        if not isinstance(fields, dict) or not fields:
            raise ValueError("فارم فیلڈز کی selector/value فہرست درکار ہے۔")
        page = self._require_page()
        completed = []
        for selector, value in fields.items():
            page.locator(str(selector)).first.fill(str(value))
            completed.append(str(selector))
        return {"filled": completed, "submitted": False}

    def submit(self, selector):
        """Submit only the explicitly selected form/button."""
        if not str(selector).strip():
            raise ValueError("Submit بٹن کا selector درکار ہے۔")
        self._require_page().locator(selector).first.click()
        return True

    def fill(self, selector, value):
        if not str(selector).strip():
            raise ValueError("فارم فیلڈ کا CSS selector لکھیں۔")
        self._require_page().locator(selector).first.fill(str(value))
        return True

    def screenshot(self, output_path):
        page = self._require_page()
        path = Path(output_path).expanduser()
        path.parent.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(path), full_page=True)
        return str(path)

    def back(self):
        page = self._require_page()
        page.go_back(wait_until="domcontentloaded")
        return self.status()

    def forward(self):
        page = self._require_page()
        page.go_forward(wait_until="domcontentloaded")
        return self.status()

    def wait(self, seconds=2):
        page = self._require_page()
        page.wait_for_timeout(max(0, min(int(float(seconds) * 1000), 30000)))
        return self.status()

    def close(self):
        try:
            if self._browser:
                self._browser.close()
        finally:
            self._browser = None
            self._page = None
            if self._playwright:
                self._playwright.stop()
                self._playwright = None
        return True

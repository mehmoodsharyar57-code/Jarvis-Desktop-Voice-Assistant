"""Background browser automation for SHEHARYAR JARVIS AI — 59 KING Edition.

This module keeps browser work off the Tkinter UI thread. Call its public methods
from a worker thread (or use submit_* helpers). It uses a persistent Playwright
Chromium context so a user can sign in manually and then ask JARVIS to work on
the currently open site. It does not bypass logins, CAPTCHAs, paywalls, or site
security controls. Sensitive actions should be confirmed by the calling UI.
"""
from __future__ import annotations

import queue
import threading
from pathlib import Path
from typing import Callable, Optional

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
except ImportError:  # Keep the desktop app launchable when the optional extra is absent.
    sync_playwright = None
    PlaywrightTimeoutError = TimeoutError


class BrowserAutomation:
    """One persistent browser session, operated from a dedicated worker thread."""

    def __init__(self, user_data_dir: str = "data/browser-profile",
                 headless: bool = False, status_callback: Optional[Callable[[str], None]] = None):
        self.user_data_dir = Path(user_data_dir)
        self.headless = headless
        self.status_callback = status_callback or (lambda _message: None)
        self._jobs: queue.Queue = queue.Queue()
        self._thread = threading.Thread(target=self._worker, daemon=True, name="JarvisBrowser")
        self._ready = threading.Event()
        self._stopped = threading.Event()
        self._startup_error: Optional[BaseException] = None
        self._playwright = self._context = self._page = None
        self._thread.start()

    def _status(self, message: str) -> None:
        try:
            self.status_callback(message)
        except Exception:
            pass

    def _worker(self) -> None:
        if sync_playwright is None:
            self._startup_error = RuntimeError(
                "Browser automation is optional. Install requirements including Playwright, "
                "then run: python -m playwright install chromium"
            )
            self._ready.set()
            self._stopped.set()
            return
        try:
            self.user_data_dir.mkdir(parents=True, exist_ok=True)
            self._playwright = sync_playwright().start()
            self._context = self._playwright.chromium.launch_persistent_context(
                user_data_dir=str(self.user_data_dir),
                headless=self.headless,
                viewport={"width": 1365, "height": 900},
                accept_downloads=True,
            )
            self._page = self._context.pages[0] if self._context.pages else self._context.new_page()
            self._status("براؤزر تیار ہے")
        except BaseException as exc:
            self._startup_error = exc
        finally:
            self._ready.set()

        if self._startup_error:
            self._stopped.set()
            return

        while True:
            job = self._jobs.get()
            if job is None:
                break
            fn, args, kwargs, done, result = job
            try:
                result["value"] = fn(*args, **kwargs)
            except BaseException as exc:
                result["error"] = exc
            finally:
                done.set()

        try:
            if self._context:
                self._context.close()
            if self._playwright:
                self._playwright.stop()
        finally:
            self._stopped.set()
            self._status("براؤزر بند ہوگیا")

    def _call(self, fn, *args, timeout: float = 45, **kwargs):
        self._ready.wait(timeout=timeout)
        if self._startup_error:
            raise RuntimeError(str(self._startup_error)) from self._startup_error
        if self._stopped.is_set():
            raise RuntimeError("Browser session is closed")
        done, result = threading.Event(), {}
        self._jobs.put((fn, args, kwargs, done, result))
        if not done.wait(timeout):
            raise TimeoutError("Browser task timed out")
        if "error" in result:
            raise result["error"]
        return result.get("value")

    def _current(self):
        if self._page is None or self._page.is_closed():
            pages = self._context.pages
            self._page = pages[-1] if pages else self._context.new_page()
        return self._page

    def open(self, url: str):
        if not url.startswith(("https://", "http://")):
            raise ValueError("صرف http:// یا https:// ویب سائٹ کھولی جا سکتی ہے")
        return self._call(lambda: self._current().goto(url, wait_until="domcontentloaded").url)

    def read_page_text(self, limit: int = 12000):
        return self._call(lambda: self._current().locator("body").inner_text(timeout=15000)[:max(1, limit)])

    def fill_form(self, selector: str, value: str):
        """Fill one field selected by a CSS selector; caller should confirm submission separately."""
        return self._call(lambda: self._current().locator(selector).first.fill(value, timeout=15000))

    def click(self, selector: str):
        return self._call(lambda: self._current().locator(selector).first.click(timeout=15000))

    def scroll(self, pixels: int = 650):
        return self._call(lambda: self._current().evaluate("(y) => window.scrollBy(0, y)", int(pixels)))

    def back(self):
        return self._call(lambda: self._current().go_back(wait_until="domcontentloaded"))

    def forward(self):
        return self._call(lambda: self._current().go_forward(wait_until="domcontentloaded"))

    def wait(self, milliseconds: int = 1000):
        return self._call(lambda: self._current().wait_for_timeout(max(0, min(int(milliseconds), 60000))))

    def screenshot(self, path: str = "data/screenshots/website.png"):
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        return self._call(lambda: self._current().screenshot(path=str(target), full_page=True))

    def close_background_browser(self):
        if not self._stopped.is_set():
            self._jobs.put(None)
            self._stopped.wait(timeout=15)

    def submit(self, method: str, *args, callback: Optional[Callable] = None, **kwargs):
        """Run a public method in a separate task thread; callback(result, error)."""
        allowed = {"open", "read_page_text", "fill_form", "click", "scroll",
                   "back", "forward", "wait", "screenshot"}
        if method not in allowed:
            raise ValueError("Unsupported browser task")
        def run():
            value, error = None, None
            try:
                value = getattr(self, method)(*args, **kwargs)
            except BaseException as exc:
                error = exc
            if callback:
                callback(value, error)
        threading.Thread(target=run, daemon=True, name=f"JarvisBrowser-{method}").start()

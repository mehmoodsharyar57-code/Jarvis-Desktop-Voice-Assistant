"""Permission-aware Windows desktop controls for JARVIS 59 KING Edition.

All operations are explicit method calls. The UI/assistant must ask for consent
before sensitive actions such as typing into an active window or moving files.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Optional


class PCControl:
    def open_program(self, command: str):
        if not command.strip():
            raise ValueError("Program command is empty")
        return subprocess.Popen(command, shell=True)

    def open_folder(self, path: str):
        target = Path(path).expanduser().resolve()
        if not target.is_dir():
            raise NotADirectoryError(str(target))
        if sys.platform == "win32":
            os.startfile(str(target))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(target)])
        else:
            subprocess.Popen(["xdg-open", str(target)])
        return str(target)

    def screenshot(self, path: str = "data/screenshots/desktop.png"):
        try:
            import pyautogui
        except ImportError as exc:
            raise RuntimeError("Install pyautogui and pillow for screenshots") from exc
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        pyautogui.screenshot().save(target)
        return str(target)

    def read_screen_ocr(self, image_path: Optional[str] = None):
        try:
            import pytesseract
            from PIL import Image
            import pyautogui
        except ImportError as exc:
            raise RuntimeError("Install pytesseract, pillow, and Tesseract OCR") from exc
        image = Image.open(image_path) if image_path else pyautogui.screenshot()
        return pytesseract.image_to_string(image)

    def running_programs(self):
        try:
            import psutil
        except ImportError as exc:
            raise RuntimeError("Install psutil") from exc
        items = []
        for proc in psutil.process_iter(["pid", "name", "status"]):
            try:
                items.append(proc.info)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return items

    def type_text(self, text: str, consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before typing into the active window")
        import pyautogui
        pyautogui.write(text, interval=0.01)

    def keyboard_shortcut(self, *keys: str, consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before sending a keyboard shortcut")
        import pyautogui
        if not keys:
            raise ValueError("At least one key is required")
        pyautogui.hotkey(*keys)

    def mouse_click(self, x: Optional[int] = None, y: Optional[int] = None,
                    button: str = "left", consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before mouse clicks")
        import pyautogui
        pyautogui.click(x=x, y=y, button=button)

    def mouse_scroll(self, amount: int, consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before mouse scrolling")
        import pyautogui
        pyautogui.scroll(int(amount))

    def open_windows_settings(self, page: str = ""):
        if sys.platform != "win32":
            raise OSError("Windows Settings is available only on Windows")
        allowed = {"", "display", "sound", "network", "bluetooth", "apps", "windowsupdate"}
        if page not in allowed:
            raise ValueError("Unsupported Settings page")
        uri = "ms-settings:" + (page if page else "")
        return subprocess.Popen(["cmd", "/c", "start", "", uri], shell=False)

    def copy_file(self, source: str, destination: str, consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before copying files")
        src, dst = Path(source).expanduser().resolve(), Path(destination).expanduser().resolve()
        if not src.is_file():
            raise FileNotFoundError(str(src))
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return str(dst)

    def move_file(self, source: str, destination: str, consent: bool = False):
        if not consent:
            raise PermissionError("User confirmation is required before moving files")
        src, dst = Path(source).expanduser().resolve(), Path(destination).expanduser().resolve()
        if not src.exists():
            raise FileNotFoundError(str(src))
        if dst.exists():
            raise FileExistsError(f"Destination already exists: {dst}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(src), str(dst))
        return str(dst)

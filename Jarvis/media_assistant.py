"""YouTube playback and permission-aware video downloads for 59 KING JARVIS."""
from __future__ import annotations
import re
import subprocess
import sys
import webbrowser
from pathlib import Path
from urllib.parse import quote_plus, urlparse


class MediaAssistant:
    RESOLUTIONS = (360, 420, 480, 720, 1080, 1440, 2160)

    @staticmethod
    def play_youtube(query):
        query = str(query).strip()
        if not query:
            raise ValueError("گانے یا ویڈیو کا نام لکھیں۔")
        url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
        webbrowser.open(url, new=2)
        return url

    @staticmethod
    def is_youtube(url):
        host = (urlparse(str(url)).hostname or "").lower()
        return host == "youtube.com" or host.endswith(".youtube.com") or host == "youtu.be" or host.endswith(".youtu.be")

    def download_authorized_video(self, url, height, destination=None):
        url = str(url).strip()
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("درست HTTP یا HTTPS ویڈیو لنک دیں۔")
        if self.is_youtube(url):
            raise PermissionError(
                "YouTube ویڈیو کو بیرونی ڈاؤنلوڈر سے حاصل کرنا یہاں بند ہے۔ "
                "YouTube کی اپنی Download سہولت استعمال کریں، جہاں دستیاب ہو، "
                "یا اپنی/اجازت یافتہ اصل ویڈیو فائل کا براہِ راست لنک دیں۔"
            )
        height = int(height)
        if height not in self.RESOLUTIONS:
            raise ValueError("یہ ویڈیو کوالٹی منتخب فہرست میں موجود نہیں۔")
        try:
            import yt_dlp
        except Exception as exc:
            raise RuntimeError("ویڈیو ڈاؤنلوڈر کے لیے yt-dlp انسٹال کریں۔") from exc
        folder = Path(destination or (Path.home() / "Downloads" / "JARVIS Videos"))
        folder.mkdir(parents=True, exist_ok=True)
        options = {
            "format": f"bestvideo[height<={height}]+bestaudio/best[height<={height}]",
            "outtmpl": str(folder / "%(title).150B [%(height)sp].%(ext)s"),
            "merge_output_format": "mp4",
            "noplaylist": True,
            "restrictfilenames": True,
        }
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            return {"title": info.get("title", "Video"), "height": info.get("height"),
                    "folder": str(folder), "message": "ڈاؤنلوڈ مکمل ہو گیا۔"}

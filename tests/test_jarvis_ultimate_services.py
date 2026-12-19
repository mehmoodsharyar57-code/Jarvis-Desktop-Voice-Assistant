import tempfile
import unittest
from pathlib import Path

from Jarvis.jarvis_ultimate_services import (
    FileTransfer, DirectMediaDownloader, SelfDevelopmentStager, BrowserLauncher
)


class UltimateActionTests(unittest.TestCase):
    def test_copy_file_to_selected_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "media.txt"
            dst = root / "usb"
            dst.mkdir()
            src.write_text("59 KING", encoding="utf-8")
            copied = FileTransfer.copy_file(src, dst)
            self.assertEqual(copied.read_text(encoding="utf-8"), "59 KING")

    def test_reject_youtube_page_download(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                DirectMediaDownloader.download("https://www.youtube.com/watch?v=example",
                                               Path(tmp) / "video.mp4")

    def test_self_development_requires_approval_and_hash_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = root / "sample.py"
            target.write_text("old = True\n", encoding="utf-8")
            stager = SelfDevelopmentStager(root)
            proposal = stager.stage("sample.py", "new = True\n", "unit test")
            with self.assertRaises(PermissionError):
                stager.apply_approved(proposal, False)
            stager.apply_approved(proposal, True)
            self.assertEqual(target.read_text(encoding="utf-8"), "new = True\n")
            self.assertTrue((root / "sample.py.jarvis-prechange.bak").exists())

    def test_browser_rejects_invalid_scheme(self):
        with self.assertRaises(ValueError):
            BrowserLauncher.open_website("file:///C:/Windows")


if __name__ == "__main__":
    unittest.main()

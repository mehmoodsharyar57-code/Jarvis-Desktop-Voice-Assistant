import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "Jarvis"))
from safe_ai_capabilities import (
    CapabilityError, apply_reviewed_files, restore_project_files
)


class SafeCodeChangeTests(unittest.TestCase):
    def test_apply_and_rollback_existing_and_new_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            home.mkdir()
            project = Path(tmp) / "project"
            jarvis = project / "Jarvis"
            jarvis.mkdir(parents=True)
            existing = jarvis / "existing.py"
            existing.write_text("before = True\n", encoding="utf-8")
            with patch.object(Path, "home", return_value=home):
                result = apply_reviewed_files(project, [
                    {"path": "Jarvis/existing.py", "content": "after = True\n"},
                    {"path": "Jarvis/new_module.py", "content": "created = True\n"},
                ], approved=True)
                backup = result[0]
                self.assertIn("after = True", existing.read_text(encoding="utf-8"))
                new_file = jarvis / "new_module.py"
                self.assertTrue(new_file.exists())
                restored = restore_project_files(project, backup, approved=True)
                self.assertIn(existing, restored)
                self.assertEqual(existing.read_text(encoding="utf-8"), "before = True\n")
                self.assertFalse(new_file.exists())

    def test_requires_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "Jarvis").mkdir()
            with self.assertRaises(CapabilityError):
                apply_reviewed_files(project, [
                    {"path": "Jarvis/test.py", "content": "pass\n"}
                ], approved=False)

    def test_rejects_paths_outside_jarvis(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "Jarvis").mkdir()
            with self.assertRaises(CapabilityError):
                apply_reviewed_files(project, [
                    {"path": "../outside.py", "content": "pass\n"}
                ], approved=True)


if __name__ == "__main__":
    unittest.main()

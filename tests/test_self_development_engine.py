import tempfile
import unittest
from pathlib import Path

from Jarvis.king59.self_development.engine import SelfDevelopmentEngine


class SelfDevelopmentEngineTests(unittest.TestCase):
    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as root:
            engine = SelfDevelopmentEngine(root)
            with self.assertRaises(ValueError):
                engine._safe_path("../outside.py")

    def test_rejects_secrets(self):
        with tempfile.TemporaryDirectory() as root:
            engine = SelfDevelopmentEngine(root)
            with self.assertRaises(ValueError):
                engine._safe_path(".env")

    def test_preview_does_not_write_files(self):
        with tempfile.TemporaryDirectory() as root:
            engine = SelfDevelopmentEngine(root)
            plan = {"summary": "add a file", "files": {"Jarvis/new_feature.py": "VALUE = 1\n"}}
            report = engine.apply_plan(plan, approved=False)
            self.assertEqual(report.status, "approval_required")
            self.assertFalse((Path(root) / "Jarvis/new_feature.py").exists())

    def test_approved_plan_writes_and_validates(self):
        with tempfile.TemporaryDirectory() as root:
            engine = SelfDevelopmentEngine(root)
            plan = {"summary": "add a file", "files": {"Jarvis/new_feature.py": "VALUE = 1\n"}}
            report = engine.apply_plan(plan, approved=True, test_command=[
                __import__("sys").executable, "-m", "py_compile",
                str(Path(root) / "Jarvis/new_feature.py")
            ])
            self.assertEqual(report.status, "applied")
            self.assertTrue((Path(root) / "Jarvis/new_feature.py").exists())

    def test_failed_validation_rolls_back_new_file(self):
        with tempfile.TemporaryDirectory() as root:
            engine = SelfDevelopmentEngine(root)
            target = Path(root) / "Jarvis/new_feature.py"
            plan = {"summary": "bad file", "files": {"Jarvis/new_feature.py": "VALUE = 1\n"}}
            report = engine.apply_plan(plan, approved=True, test_command=[
                __import__("sys").executable, "-c", "raise SystemExit(1)"
            ])
            self.assertEqual(report.status, "rolled_back")
            self.assertFalse(target.exists())


if __name__ == "__main__":
    unittest.main()

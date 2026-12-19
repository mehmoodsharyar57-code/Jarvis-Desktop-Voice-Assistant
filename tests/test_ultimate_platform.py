import tempfile
import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Jarvis'))
from ultimate_platform import BackupManager, AIProviderConfig, PluginManifestValidator, FeatureRegistry, Feature

class UltimatePlatformTests(unittest.TestCase):
    def test_backup_and_restore(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"src"; source.mkdir()
            (source/"hello.txt").write_text("59 KING",encoding="utf-8")
            manager=BackupManager(root/"backups")
            snap=manager.create(source)
            target=root/"restored"
            manager.restore(snap,target)
            self.assertEqual((target/"hello.txt").read_text(encoding="utf-8"),"59 KING")

    def test_provider_config_does_not_store_key(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg=AIProviderConfig(tmp); cfg.save_provider("ollama","llama3",True)
            data=cfg.list_providers()
            self.assertEqual(data["ollama"]["model"],"llama3")
            self.assertNotIn("api_key",data["ollama"])

    def test_plugin_manifest_validation(self):
        errors=PluginManifestValidator().validate({"id":"demo","name":"Demo","version":"1","entrypoint":"main.py","permissions":[]})
        self.assertEqual(errors,[])

    def test_feature_registry(self):
        with tempfile.TemporaryDirectory() as tmp:
            reg=FeatureRegistry(tmp); reg.register(Feature("x","Example","Test"))
            self.assertEqual(reg.summary().get("planned"),1)

if __name__=="__main__": unittest.main()

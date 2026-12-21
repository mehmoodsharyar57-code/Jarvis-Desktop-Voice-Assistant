import unittest
from unittest.mock import patch

from Jarvis.59king.core.model_router import ModelRouter, ProviderConfig, ProviderError


class ModelRouterTests(unittest.TestCase):
    def test_cloud_provider_success(self):
        router = ModelRouter([
            ProviderConfig("openai", "test-model", api_key="test-key")
        ])
        with patch.object(router, "_ask_provider", return_value="Hello, sir"):
            result = router.chat("Hello")
        self.assertEqual(result.text, "Hello, sir")
        self.assertTrue(result.online)
        self.assertEqual(result.provider, "openai")

    def test_falls_back_to_local_ollama(self):
        router = ModelRouter([
            ProviderConfig("openai", "test-model", api_key="bad-key")
        ])
        def fake_ask(config, prompt, history):
            if config.name == "openai":
                raise ProviderError("simulated cloud outage")
            return "Offline response"
        with patch.object(router, "_ask_provider", side_effect=fake_ask):
            result = router.chat("Open a text editor")
        self.assertEqual(result.text, "Offline response")
        self.assertFalse(result.online)
        self.assertEqual(result.provider, "ollama")
        self.assertEqual(result.attempts[0]["provider"], "openai")

    def test_empty_prompt_is_rejected(self):
        router = ModelRouter([])
        with self.assertRaises(ValueError):
            router.chat("   ")

    def test_offline_can_be_disabled(self):
        router = ModelRouter([])
        with patch.object(router, "_ask_provider", side_effect=ProviderError("offline")):
            with self.assertRaises(ProviderError):
                router.chat("hello", allow_offline=False)


if __name__ == "__main__":
    unittest.main()

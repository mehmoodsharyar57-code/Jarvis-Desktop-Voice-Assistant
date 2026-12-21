import unittest
from unittest.mock import patch

from Jarvis.king59.github_client import GitHubClient
from Jarvis.king59.voice.live_voice_session import LiveVoiceSession, PROVIDER_ALIASES


class LiveVoiceTests(unittest.TestCase):
    def test_provider_aliases(self):
        self.assertEqual(PROVIDER_ALIASES["openai / chatgpt"], "openai")
        self.assertEqual(PROVIDER_ALIASES["google gemini"], "gemini")
        self.assertEqual(PROVIDER_ALIASES["grok"], "grok")

    def test_live_voice_requires_ai_key_and_voice_id(self):
        session = LiveVoiceSession(
            provider="ChatGPT", model="gpt-4o-mini", api_key="",
            base_url="https://api.openai.com/v1", voice_api_key="",
            voice_id="", on_status=lambda _s: None,
        )
        with self.assertRaises(ValueError):
            session.start()

    def test_github_requires_token(self):
        with self.assertRaises(ValueError):
            GitHubClient(" ")


if __name__ == "__main__":
    unittest.main()

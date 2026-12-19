import json
import unittest
from unittest.mock import patch

from Jarvis.offline_ai import OfflineAIClient


class OfflineAIClientTests(unittest.TestCase):
    def test_chat_uses_local_ollama_endpoint(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self):
                return json.dumps({"message": {"content": "وعلیکم السلام"}}).encode()
        client = OfflineAIClient(model="qwen2.5:0.5b")
        with patch("urllib.request.urlopen", return_value=Response()) as mocked:
            answer = client.chat([{"role": "user", "content": "سلام"}], system="Reply in Urdu")
        self.assertEqual(answer, "وعلیکم السلام")
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:11434/api/chat")
        payload = json.loads(request.data.decode())
        self.assertEqual(payload["model"], "qwen2.5:0.5b")

    def test_empty_local_reply_is_rejected(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): return False
            def read(self): return b'{"message":{"content":""}}'
        with patch("urllib.request.urlopen", return_value=Response()):
            with self.assertRaises(RuntimeError):
                OfflineAIClient().chat([{"role": "user", "content": "hello"}])


if __name__ == "__main__":
    unittest.main()

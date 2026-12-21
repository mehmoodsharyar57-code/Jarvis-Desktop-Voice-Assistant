import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from Jarvis.king59.avatar.meshy_client import MeshyClient, AvatarGenerationError
from Jarvis.king59.voice.elevenlabs_client import ElevenLabsClient, VoiceProviderError


class MeshyClientTests(unittest.TestCase):
    def test_requires_api_key(self):
        with self.assertRaises(ValueError):
            MeshyClient(" ")

    def test_image_data_uri_and_validation(self):
        with tempfile.TemporaryDirectory() as folder:
            photo = Path(folder) / "face.png"
            photo.write_bytes(b"png-reference")
            value = MeshyClient._image_data_uri(photo)
            self.assertTrue(value.startswith("data:image/png;base64,"))
            bad = Path(folder) / "face.gif"
            bad.write_bytes(b"gif")
            with self.assertRaises(AvatarGenerationError):
                MeshyClient._image_data_uri(bad)

    def test_task_requires_result_id(self):
        client = MeshyClient("test-key")
        with patch.object(client, "_request", return_value={"status": "PENDING"}):
            with tempfile.TemporaryDirectory() as folder:
                photo = Path(folder) / "face.jpg"
                photo.write_bytes(b"jpg")
                with self.assertRaises(AvatarGenerationError):
                    client.create_task(photo)


class VoiceClientTests(unittest.TestCase):
    def test_requires_api_key(self):
        with self.assertRaises(ValueError):
            ElevenLabsClient(" ")

    def test_clone_requires_consent_before_network(self):
        client = ElevenLabsClient("test-key")
        with patch.object(client, "_call") as network:
            with self.assertRaises(VoiceProviderError):
                client.clone_voice("test", [], speaker_authorized=False,
                                   consent_statement="")
            network.assert_not_called()

    def test_synthesis_requires_text(self):
        client = ElevenLabsClient("test-key")
        with self.assertRaises(ValueError):
            client.synthesize("voice-id", " ", "out.mp3")


if __name__ == "__main__":
    unittest.main()

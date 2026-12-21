import tempfile
import unittest
from pathlib import Path

from Jarvis.king59.voice.language_manager import choose_language, get_language, speech_settings
from Jarvis.king59.voice.voice_profiles import VoiceProfile, VoiceProfileError, VoiceProfileStore
from Jarvis.king59.avatar.avatar_profiles import AvatarLibrary, AvatarProfileError


class LanguageTests(unittest.TestCase):
    def test_detected_language_overrides_preference(self):
        self.assertEqual(choose_language("pa", "en").code, "pa")

    def test_preference_used_when_detection_disabled(self):
        self.assertEqual(choose_language("pa", "ur", False).code, "ur")

    def test_urdu_locale(self):
        self.assertEqual(speech_settings("ur")["tts_locale"], "ur-PK")

    def test_unknown_language_rejected(self):
        with self.assertRaises(ValueError):
            get_language("xx")


class VoiceProfileTests(unittest.TestCase):
    def test_requires_explicit_consent(self):
        with tempfile.TemporaryDirectory() as folder:
            store = VoiceProfileStore(Path(folder) / "voices.json")
            profile = VoiceProfile("voice_1", "Test", "provider", "id", "ur",
                                   False, "")
            with self.assertRaises(VoiceProfileError):
                store.add(profile)

    def test_add_and_list_authorized_profile(self):
        with tempfile.TemporaryDirectory() as folder:
            store = VoiceProfileStore(Path(folder) / "voices.json")
            profile = VoiceProfile("voice_1", "My Voice", "provider", "id", "ur",
                                   True, "I own this voice and authorize its use.")
            store.add(profile)
            self.assertEqual(store.list_profiles(), [profile])


class AvatarTests(unittest.TestCase):
    def test_imports_supported_photo(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            photo = root / "portrait.png"
            photo.write_bytes(b"not-an-image-payload-for-file-copy-test")
            library = AvatarLibrary(root / "avatars")
            profile = library.import_photo(photo, "avatar_1", "My Avatar")
            self.assertTrue(Path(profile.source_image).is_file())
            self.assertEqual(library.get("avatar_1"), profile)

    def test_rejects_unsupported_photo(self):
        with tempfile.TemporaryDirectory() as folder:
            photo = Path(folder) / "portrait.gif"
            photo.write_bytes(b"gif")
            library = AvatarLibrary(Path(folder) / "avatars")
            with self.assertRaises(AvatarProfileError):
                library.import_photo(photo, "avatar_1", "My Avatar")


if __name__ == "__main__":
    unittest.main()

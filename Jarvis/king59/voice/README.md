# 59 KING Voice and Avatar Profiles

## Languages
`language_manager.py` provides language codes and locale hints for Urdu
(`ur-PK`), Punjabi, English, Hindi, Arabic, French, German, Spanish and Turkish.
The STT/TTS adapters should use `choose_language()` and `speech_settings()`
so automatic detection and manual preference use the same mapping.

## Voice profiles
`voice_profiles.py` stores metadata for a voice provider profile. Enrollment
requires an explicit consent confirmation and a non-empty consent record.
It does not clone a voice by itself. A real voice-cloning provider must be
configured and must enforce speaker authorization. Do not use it to impersonate
someone or mislead listeners.

## Photo avatars
`Jarvis/king59/avatar/avatar_profiles.py` validates and imports source photos
and stores named avatar records. Image-to-3D generation and rigging require a
separate configured generation service or local model; an imported photo is not
represented as a completed 3D avatar.

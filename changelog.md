# Changelog

## feature/free-voiceover

### Multilingual free voiceover

- **Language first:** English or Hindi before writing the final VO path.
- **Upload or built-in:** user MP3/WAV, or open-source TTS.
- **Engines**
  - English: `kokoro`, `chatterbox-turbo` (emotion tags + Perth watermark)
  - Hindi: `kitten` (Kitten TTS 2 Mini), `kokoro`, `chatterbox-multi`
  - Optional: `chatterbox-nano` (English CPU)
- **Chatterbox scripts** must include event tags (`[chuckle]`, `[sigh]`, `[laugh]`, …) for better delivery — see `references/free-voice.md`.
- **Code:** `scripts/tts.py` facade + `scripts/voice/` (`kokoro`, `kitten`, `chatterbox` engines); TechCM `timing.json` for all engines.
- Docs: `SKILL.md`, `free-voice.md`, `voiceover-and-sound.md`, `engine.md`, `credits.md`, `README.md`, `doctor.py`.
- Zip rebuilt for Gemini upload.

### Prior (Kokoro-only path)

- Initial Kokoro free VO + upload dual path on this line of work.

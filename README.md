# TechCM Creative - 2D Animation (skill)

Skill id: **`techpm-2d-animation`** (renamed so it does not collide with an older `2d-animation` install).

One skill that makes four kinds of animated video from code: 2D water animation, documentary evidence-board videos, stickman stories, and Ottoman-Empire-style map history videos — with **English or Hindi** narration.

## Download

### [⬇️ Download techpm-2d-animation.zip](https://github.com/Ravi-Moliya/2d-animation/raw/feature/free-voiceover/techpm-2d-animation.zip)

Click the link above and the zip saves straight to your computer.

> This package currently lives on the **`feature/free-voiceover`** branch (not `main`). After the branch is merged, switch this link back to `.../raw/main/techpm-2d-animation.zip`.

> Do not use the green **Code → Download ZIP** button. That zip puts everything inside an extra folder, so the upload in Gemini will not find `SKILL.md`.

## Add it to Gemini

1. Open gemini.google.com on a computer and go to Skills.
2. Choose Create, then Upload, and select the `techpm-2d-animation.zip` you just downloaded (do not unzip it).
3. In a chat, type `@` or `/`, pick **techpm-2d-animation**, and say what you want, or just say "start".

If an older skill named `2d-animation` is already installed, leave it or remove it — this package uses the new id and will not overwrite it by name.

## How a video gets made

Pick a style → topic → length → **English or Hindi** → script → then narrate with either:

1. **Upload your own** MP3/WAV, or  
2. **Free built-in voice** — open-source engines (no account):
   - **English:** Kokoro, Chatterbox Turbo (emotion tags)
   - **Hindi:** Kitten TTS 2 Mini, Kokoro, Chatterbox Multilingual

Then it renders the finished 1080p video with sound effects.

## What is inside

- `SKILL.md` — instructions the assistant follows (`name: techpm-2d-animation`).
- `references/` — script, topics, motion, free-voice and per-style guides.
- `scripts/techcm/` — rendering engine (Python, numpy, pycairo, ffmpeg).
- `scripts/tts.py` + `scripts/voice/` — free multi-engine voiceover (Kokoro / Kitten / Chatterbox).
- `examples/` — one short worked film per style.
- `assets/` — fonts, SFX and map data (text-friendly for skill upload).

Licence: MIT. Third-party material is listed in `references/credits.md`.

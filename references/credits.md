# Credits and licences

TechCM Creative - 2D Animation is released under the MIT licence (`LICENSE.txt`). It is written from scratch in Python so that it runs offline. The parts below are bundled or were studied, and keep their own licences.

## Bundled

| What | Where | Licence |
|---|---|---|
| Sound effects by Kenney (kenney.nl), "RPG Audio" and "Impact Sounds" packs | `assets/sfx.json` | Creative Commons Zero (CC0). Credit optional |
| Map data from Natural Earth (naturalearthdata.com): 1:50m land, lakes, rivers; country shapes from the India point-of-view edition; Indian states | `assets/geo.json` (simplified) | Public domain |
| Poppins (c) 2020 The Poppins Project Authors | `assets/fonts.json` | SIL Open Font License 1.1 |
| Anton (c) 2020 The Anton Project Authors | `assets/fonts.json` | SIL OFL 1.1 |
| Barlow Condensed (c) 2017 The Barlow Project Authors | `assets/fonts.json` | SIL OFL 1.1 |
| IM Fell English and IM Fell English SC (c) 2010 Igino Marini | `assets/fonts.json` | SIL OFL 1.1 |
| Cinzel Decorative (c) 2012 Natanael Gama, Reserved Font Name 'Cinzel' | `assets/fonts.json` | SIL OFL 1.1 |
| Share Tech Mono (c) 2012 Carrois Type Design, Reserved Font Name 'Share' | `assets/fonts.json` | SIL OFL 1.1 |
| Kalam (c) 2014 Indian Type Foundry | `assets/fonts.json` | SIL OFL 1.1 |
| Special Elite (c) 2010 Brian J. Bonislawsky DBA Astigmatic | `assets/fonts.json` | Apache License 2.0 |

Licence texts: `licenses/OFL-1.1.txt`, `licenses/Apache-2.0.txt`.

## Optional free voiceover (not bundled; downloaded on first use)

| What | Where | Licence |
|---|---|---|
| Kokoro-82M voice weights | `scripts/tts.py --engine kokoro` → `~/.cache/techcm-voice` (or `TECHCM_VOICE_DIR`) | Apache-2.0 ([hexgrad/kokoro](https://github.com/hexgrad/kokoro)) |
| `kokoro-onnx` runner | pip | MIT ([thewh1teagle/kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx)) |
| espeak-ng phonemizer (kokoro-onnx dependency) | pip transitive | GPL-3.0, used unchanged as a separate component |
| Kitten TTS 2 Mini | `scripts/tts.py --engine kitten` (HF `KittenML/kitten-tts-2-mini`) | Apache-2.0 (models, voice packs, G2P). Not the larger KittenTTS 2 1.7B community licence |
| `kittenml` runner | pip | follow package / model card |
| Chatterbox Turbo / Nano / Multilingual | `scripts/tts.py --engine chatterbox-turbo\|chatterbox-multi` | MIT ([resemble-ai/chatterbox](https://github.com/resemble-ai/chatterbox)); every output has an inaudible Perth watermark |
| Chatterbox demo reference WAV | downloaded once for Turbo default speaker | Resemble demo sample (use `--ref` only with consent for other voices) |

These weights allow commercial use (including monetised YouTube) under Apache-2.0 / MIT as published. They are licensed open weights, not public domain. Keep this credits file when redistributing the skill. The free-voice CLI design was adapted from the stickman skill's free-voice addition (MIT).

## Adapted

- Stickman look, motion rules, one-world method and the fable script structure are adapted from the `/stickman` skill, MIT licence, (c) 2026 michxlai (`licenses/stickman-MIT.txt`). The stick-figure renderer here is a new Python implementation; the original's browser engine and 3D mode are not included because this skill must run without a browser. Free multilingual voiceover (`scripts/tts.py` + `scripts/voice/`) was added so narrated films do not require an uploaded MP3.
- The evidence-board grammar, beat names and vintage-insert recipe come from the TechCM Documentary skill.
- The five water modes, palette and Hinglish rules come from the Documentary 2D Animation (Depth Theory style) skill.

## Techniques studied (ideas re-implemented, no code copied)

| Project | Licence | What this skill learned from it |
|---|---|---|
| Manim (3Blue1Brown; Manim Community) | MIT | Rate functions (`smooth`, there-and-back), lagged starts, draw-on "Create/Write" reveals |
| rough.js (Preet Shihn) | MIT | Hand-drawn wobble: jittered double strokes for marker circles and lines |
| perfect-freehand (Steve Ruiz) | MIT | Pressure-style variable-width ink strokes for underlines, arrows and brush marks |
| motion-skills (iart.ai) | MIT | Motion-design fundamentals for agents: timing, typography, map animation habits |
| Robert Penner's easing equations | BSD | The standard ease-in, ease-out, back, elastic and bounce curves |
| The twelve principles of animation (Thomas and Johnston) | - | Anticipation, overshoot, follow-through, secondary action, arcs |

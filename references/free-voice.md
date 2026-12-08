# Free built-in voiceover (multi-engine)

The skill can speak the script with open-source engines through `scripts/tts.py`. No ElevenLabs account. An uploaded MP3/WAV always wins when the user provides one.

## Engines by narration language

| Language | Engines | Licence (weights) | Notes |
|---|---|---|---|
| **English** | `kokoro` (default), `chatterbox-turbo` | Apache-2.0 / MIT | Turbo adds emotion tags + Perth watermark |
| **Hindi** | `kokoro`, `kitten` (recommended), `chatterbox-multi` | Apache-2.0 / MIT | Kitten has Priya/Ananya/Arjun/Vikram; Multi is heavier |

Optional: `chatterbox-nano` (English, CPU-oriented, same tags/watermark as Turbo).

Commercial use of these weights for monetised YouTube is allowed under Apache-2.0 / MIT as published on their model cards. They are **licensed**, not public-domain. Keep notices in `credits.md` when redistributing the skill. Chatterbox files always include an inaudible **Perth watermark**.

## Commands

```bash
python3 SKILL/scripts/tts.py --engines
python3 SKILL/scripts/tts.py work work/script.txt --lang en --engine kokoro --voice am_michael
python3 SKILL/scripts/tts.py work work/script.txt --lang hi --engine kitten --voice Arjun
python3 SKILL/scripts/tts.py work work/script.txt --lang en --engine chatterbox-turbo --voice default
python3 SKILL/scripts/tts.py work work/script.txt --lang hi --engine chatterbox-multi --voice default
python3 SKILL/scripts/tts.py --engine kokoro --list-voices
```

Outputs: `vo.wav`, `vo.mp3`, `timing.json` (TechCM), `vo_lines.json`, `vo_meta.json`. Use `film.voice("vo.wav")`. Do not re-run `align.py` unless cross-checking (`--also-align`).

## Chatterbox emotion / event tags (required for best results)

When the user picks **chatterbox-turbo**, **chatterbox-nano**, or **chatterbox-multi**, you must feed a script that includes **inline emotion/event tags**. Plain text still works, but delivery is flatter.

**Official event tags** (prefer these):

`[laugh]` `[chuckle]` `[sigh]` `[gasp]` `[cough]` `[clear throat]` `[groan]` `[sniff]` `[shush]`

**Optional delivery tags** (use sparingly):  
`[happy]` `[dramatic]` `[narration]` `[whispering]` `[surprised]` `[sarcastic]` `[angry]` `[fear]` `[crying]`

### How to prepare the Chatterbox script

1. Start from the clean voiceover text (no timestamps).
2. Write a **second copy** with tags at natural moments — roughly one tag every few sentences where emotion lands, not on every line.
3. Save as `work/script.txt` (tagged version) before `tts.py`.
4. Keep a clean copy as `work/script_plain.txt` for the shot plan / upload fallback.

Example:

```text
The night is quiet over the harbour. [sigh]
Then the signal light snaps on. [gasp]
He laughs under his breath. [chuckle] This was never a drill.
```

Tags stay in the audio path; `tts.py` preserves them for Chatterbox and strips unknown `[stage notes]`. `[pause 1.5]` still means silence.

Turbo needs a short **reference WAV** (default demo narrator is downloaded once). Pass `--ref own.wav` only for a voice the user has the right to use — never clone a celebrity or private person without consent.

## Hindi / Hinglish

- Prefer **Kitten** (`Arjun` / `Priya`) for Hindi built-in.
- Write Hindi words in **Devanagari**; leave English tokens (`AI`, `app`) in Latin.
- Kokoro Hindi voices: `hm_omega`, `hf_alpha`, etc. (lighter, often less natural than Kitten).

## Defaults if nobody answers

| Lang | Engine | Voice |
|---|---|---|
| en | kokoro | `am_michael` |
| hi | kitten | `Arjun` |

## Failures

If an engine will not install or download, say so and fall back: other built-in engine → then upload-MP3 path. `kokoro-onnx` needs Python 3.10–3.13. Chatterbox may need more RAM/CPU time than Kokoro/Kitten.

## Licence pointers

| Engine | Weights | Notes |
|---|---|---|
| Kokoro-82M | Apache-2.0 | via kokoro-onnx (MIT) |
| Kitten TTS 2 Mini | Apache-2.0 | Not the 1.7B KittenTTS 2 community licence |
| Chatterbox Turbo / Nano / Multilingual | MIT | Perth watermark; project archived/unmaintained — still usable |

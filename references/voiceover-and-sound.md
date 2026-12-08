# Voiceover timing and sound

The voiceover is the clock. Everything on screen is pinned to it.

## Paths

1. **Upload** — user MP3/WAV from ElevenLabs / any TTS / recording.
2. **Free built-in** — `scripts/tts.py` with `--lang en|hi` and `--engine kokoro|kitten|chatterbox-turbo|chatterbox-multi` (see `free-voice.md`).

An uploaded file always wins when both are available.

## 1. Time the voiceover

### Upload path

```
python3 SKILL/scripts/align.py voice.mp3 work/script.txt --out work/timing.json
```

`script.txt` must be the exact text that was spoken. Check sentence starts if you can listen. Hinglish may need `--d 0.15`. Film length = VO length + 1–2 s tail.

### Free built-in path

```
python3 SKILL/scripts/tts.py work work/script.txt --lang hi --engine kitten --voice Arjun
```

Writes `vo.wav`, `vo.mp3`, and TechCM `timing.json` with exact TTS line starts. Use `film.voice("vo.wav")`. For **Chatterbox**, `script.txt` must include emotion tags (`[chuckle]`, `[sigh]`, …) — see `free-voice.md`.

## 2. Use the timings

```python
T = Timing.load("timing.json")
T[3].start, T[3].end, T[3].dur
T.at("Constantinople")
```

- Scene boundaries on sentence starts (or 0.1–0.2 s early).
- Marks finish on the word: `t0 = T.at("midnight") - 0.3`.
- Long `pause_after` (> 0.6 s) → transition / hold.
- Never time from word-count once audio exists.

## 3. Sound design

Every visible event gets a sound on the same clock, 1–2 frames before contact.

| Event | Sound |
|---|---|
| Camera move, card slide, whip | `whoosh`, `swish` |
| Text typing, HUD | `keys`, `tick`, `blip`, `data` |
| Marker, underline, ink | `scratch`, `ink` |
| Stamp, slam | `stamp`, `impact`, `boom` |
| Reveal coming | `riser` ending on the reveal |
| Water | `bubbles`, `splash`, `sonar`, bed `underwater` / `surface` |
| Map pops | `pop`, `ding` (light only) |
| Battle / march | `swords`, `hooves`, `cannon`, `drums`, bed `battle` |
| Paper | `paper`, `shutter` |
| Footsteps / doors | `step`, `sfx(file=...)` |
| Vintage insert | bed `projector` |
| Glitch title | `glitch` + `boom` |

Mood: tense scenes → lower `pitch`, no bright bells, optional `wet=.2`. One clear sound per event.

| Style | Ambience | Music bed |
|---|---|---|
| Water | `underwater`, `surface`, `room` | none by default |
| Documentary | `room` | `drone` / `pulse`; `projector` in vintage |
| Stickman | `street`, `rain`, `room`, … | none by default |
| Empire | `wind`, `battle`, `fire` | `epic` at low gain |

User music: `film.music_file("track.mp3", gain=.25)`. Never download music.

## 4. The mix

`film.audio()` (in `all`) builds `audio.wav` with ducking under speech, then normalises toward about -14 LUFS. Report measured numbers; say they were not heard. Remix with `python3 film.py mux` after gain tweaks.

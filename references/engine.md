# Engine guide

Everything renders with `python3 + numpy + pycairo + ffmpeg`, offline. The engine is the package `scripts/techcm/`. A video is one short Python file (`film.py`) that composes engine functions; the engine files are never edited.

## Commands

| Command | Does |
|---|---|
| `python3 SKILL/scripts/doctor.py` | Checks the machine, fonts and speed; prints READY or exactly what is missing |
| `python3 SKILL/scripts/new_film.py <style> work` | Creates `work/film.py` from that style's worked example |
| `python3 SKILL/scripts/align.py voice.mp3 script.txt --out timing.json` | Sentence timings from an uploaded voiceover |
| `python3 SKILL/scripts/tts.py work script.txt --lang en\|hi --engine kokoro\|kitten\|chatterbox-turbo\|chatterbox-multi` | Free built-in VO → `vo.wav`, `vo.mp3`, `timing.json` (see `free-voice.md`) |
| `python3 SKILL/scripts/tts.py --engines` | Engines allowed per language |
| `python3 SKILL/scripts/tts.py --engine kokoro --list-voices` | Lists voices for that engine |
| `python3 film.py storyboard` | One frame per scene -> `storyboard.png`, plus a scene table |
| `python3 film.py stills 3,8.5,12` | Those moments -> `stills/*.png` and `sheet.png` |
| `python3 film.py all --out final.mp4` | Render + sound + final MP4 + `qc_sheet.jpg` |
| `python3 film.py render` / `audio` / `mux` | The three steps on their own |
| options | `--jobs N` (default: all cores, max 8), `--chunk 8` (seconds per chunk), `--redo 42-50` (re-render those seconds), `--fresh` (throw away chunks), `--crf 22` |

Run commands from inside the project folder. Outputs are written next to `film.py`.

## Long videos (3 and 6 minutes)

- Rendering is chunked (8 s each, one file per chunk in `parts/`). If a command is cut off by a time limit, **run exactly the same command again**: finished chunks are kept. Repeat until it prints `FINAL`.
- Speed is about 0.10-0.30 s per frame per core. A 6-minute film is 10,800 frames. `doctor.py` prints an estimate for this machine. Tell the user the wait before starting.
- If the environment limits a single command's runtime, run in the background and poll, or use a smaller `--chunk 4` so more progress survives each cut.
- After changing a scene, `--redo a-b` re-renders only the chunks that overlap those seconds. Changing the film's total length or scene order invalidates chunks after the change: use `--redo` from that point to the end.
- Write the film scene by scene and check each with `stills` as you go. Do not write 60 scenes and render blind.
- Size: about 2-6 Mbps, so roughly 20-45 MB per minute.

## A film file

```python
import sys
from pathlib import Path
SKILL = Path(r"...")                               # set by new_film.py
sys.path.insert(0, str(SKILL / "scripts"))
from techcm import *                               # core: motion, drawing, text, Cam, Film, Timing
from techcm import water as wt                     # or board, vintage, stick, empire, geo

T = Timing.load("timing.json")                     # T[i].start / .end / .dur / .text ; T.at("spoken phrase")
film = Film(finish="water")                        # finish preset = the style: water | board | stick | empire

cam = Cam([(0, 960, 540, 1.0, 0), (6, 1000, 560, 1.12, 0, "io")], hand=6)

@film.scene(T[0].start, T[2].start, name="opening", trans="fade", td=.5)
def opening(ctx, t, S):                            # t = seconds since this scene began; S.u = 0..1; S.T = film time
    cam.apply(ctx, t)
    wt.ocean(ctx, t, 190)
    ...

film.voice("voice.mp3")
film.bed("underwater", 0, T[5].start, .8)
film.cue(T.at("jaws") - .05, "impact")

if __name__ == "__main__":
    film.run()
```

Rules: scenes must cover the whole timeline with no gaps (each scene's end is the next one's start). Everything a scene draws is a pure function of `t`: no `random`, no clocks. Use `rng(seed)` for scatter and `noise1` for wobble, so every frame is reproducible in any order.

`trans` is how a scene arrives: `cut`, `fade`, `dip` (through black), `white` (flash), `whip` / `whipr` (fast slide with smear), `push`, `wipe` (soft edge), `iris`, `zoom`. `td` is its length in seconds. During the transition the previous scene keeps animating past its end, so do not rely on a scene stopping exactly at its end time.

## Core toolkit (`from techcm import *`)

**Timing and motion:** `seg(t, a, b)` progress 0..1 between two times (the workhorse). `kf(t, [(time, value, ease)...])` keyframes for numbers or tuples; eases: `linear smooth io out in expo back elastic bounce`. `smooth ease_in ease_out ease_io expo_out back_out elastic_out bounce_out there_and_back spring(seconds) pulse(t, t0, attack, release)`. `stagger(u, i, n, lag)`. `lerp clamp`. `noise1(x, seed)` and `fbm(x, seed)` smooth noise in -1..1. `rng(seed)`. `count(v0, v1, u, fmt)` rolling number.

**Colour:** `rgb("#hex")`, `mix(a, b, t)`, `shade(c, k)` (-1 dark .. +1 light), `src(ctx, colour, alpha)`.

**Shapes:** `poly(ctx, pts, close)`, `blob(ctx, pts)` smooth closed shape, `spline_pts(pts, n, closed)` smooth curve through points, `rrect`, `ell(ctx, cx, cy, rx, ry)`, then `fill(ctx, c, a)`, `stroke(ctx, c, lw, a)`, `fs(ctx, fill, outline, lw)`. Gradients: `lin(x0, y0, x1, y1, stops)`, `rad(cx, cy, r0, r1, stops)` with stops `(pos, colour, alpha)`.

**Draw-on and hand-made marks:** `part(pts, u)` the first `u` of a path; `at(pts, u)` point + heading; `hand_line(ctx, pts, c, lw, u)`; `hand_circle(ctx, cx, cy, rx, ry, c, lw, u)`; `brush(ctx, pts, c, width, u)` thick-thin ink; `arrow(ctx, pts, c, width, u)`; `dashes(ctx, pts, c, lw, u)`.

**Text:** `text(ctx, s, x, y, size, colour, role, bold, italic, align, a, track, max_w, shadow)` (y = baseline; `max_w` shrinks to fit). `typed(s, u)` typewriter. `text_block(...)` wrapped paragraph with type-on. `text_w`, `fit`, `wrap`. Font roles: `sans` Poppins, `display` Anton, `cond` Barlow Condensed, `serif` and `sc` IM Fell English, `title` Cinzel Decorative, `type` Special Elite, `mono` Share Tech Mono, `hand` Kalam.

**Camera:** `Cam(keys, hand, seed, bounds)` with keys `(t, cx, cy, zoom, rot_deg[, ease])`; `cam.apply(ctx, t, parallax)`; `cam.shake(t0, amp, dur)`; `cam.to_screen(t, x, y)`; reset with `ctx.identity_matrix()` between parallax layers.

**Light and finish:** `glow(ctx, x, y, r, c, a)`, `soft(ctx, draw_fn, blur)` (draw something out of focus), `drop_shadow`, `flash(ctx, a, c)`, `grade(ctx, c, a, op)`, `letterbox`, `layer()` / `paint()` for off-screen work. Grain, vignette and bloom come from the finish preset.

## Sound names

Effects (`film.cue(t, name, gain=1, pan=0, pitch=None, wet=0, **options)`): `whoosh swish impact boom riser tick keys stamp scratch paper shutter bubbles splash sonar blip data lock heartbeat sword swords hooves cannon drum drums bell horn crowd thunder glitch pop ding arrow_fly ink gunshot step sfx`.
- `step(surface="concrete"|"wood"|"carpet"|"grass", i=n)` and `sfx(file="impactmetal-heavy-002")` play the real recordings in the bundled set (footsteps, doors `dooropen-1`, `doorclose-1`, `creak1`, `cloth1`, impacts in wood, metal, glass, plate, tin, plank, punch, soft, bell).
- Useful options: `whoosh(dur, lo, hi)`, `keys(n, rate)`, `scratch(dur)`, `riser(dur)`, `impact(weight)`, `boom(weight)`, `hooves(dur, bpm)`, `data(dur)`, `crowd(dur)`.

Beds (`film.bed(name, t0, t1, gain)`): ambience `underwater surface wind room air rain night street battle fire projector`; music `drone pulse warm sad tense hopeful epic`.

Voice: `film.voice("voice.mp3", at=0.0, gain_db=0)`. Effects and beds duck under it automatically.

## Gotchas

- **Zero scale crashes cairo.** Any pop-in scale must be clamped: `k = max(.05, back_out(u))`.
- **Arcs after text.** Use `ell()` for circles, or call `ctx.new_path()` before `ctx.arc(...)`; otherwise a stray line can appear from the last text position.
- **Text overflow.** Always pass `max_w=` for text inside a card, stamp or plate.
- **Devanagari on screen.** Cairo's simple text call does not join Devanagari letters. Default to Roman-script labels. If the user insists, `doctor.py` must show `gi yes`; then draw that text with Pango (`gi.repository.PangoCairo`), render a test still, and check matras and conjuncts before the full render. If `gi` is missing, say Devanagari labels are not possible here.
- **Camera edges.** `Cam` keeps the view inside its world (`bounds`, default one 1920x1080 screen). A zoom below 1 on a screen-sized scene is ignored; build wider worlds with the kit's own scrolling (`cam_x`) or the board.
- **Transitions need overlap.** A scene must still draw sensibly for `td` seconds after its end.
- **Pictures from files.** `board.load_image()` converts any image through ffmpeg. Only use images the user supplied or that you generated.
- **Do not hard-code paths.** Use the folder the film file sits in; voice and timing files go beside it.

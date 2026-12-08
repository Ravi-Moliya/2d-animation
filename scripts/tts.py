#!/usr/bin/env python3
"""Free multilingual voiceover for TechCM films (no ElevenLabs required).

Engines (commercial-friendly Apache-2.0 / MIT weights):
  kokoro              English + Hindi, light CPU (default)
  kitten              Kitten TTS 2 Mini — strong Hindi presets, CPU ONNX
  chatterbox-turbo    English, expressive + emotion tags (Perth watermark)
  chatterbox-multi    Hindi via Chatterbox Multilingual (Perth watermark)
  chatterbox-nano     English CPU-oriented Chatterbox (optional)

usage:
  tts.py <folder> <script.txt> --lang en|hi --engine kokoro|kitten|chatterbox-turbo|chatterbox-multi [--voice NAME]
  tts.py <folder> <script.txt> --engine chatterbox-turbo --audition default
  tts.py --engine kokoro --list-voices
  tts.py --engines

Writes: vo.wav, vo.mp3, timing.json, vo_lines.json, vo_script.txt, pauses.json
Line cache: voice_parts/  (resume-friendly)

Chatterbox scripts MUST include emotion/event tags inline, e.g. [chuckle] [sigh] [laugh].
See references/free-voice.md.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))

from voice import common as C  # noqa: E402
from voice.common import ENGINES_BY_LANG, DEFAULT_VOICE  # noqa: E402


def load_engine(name, **kw):
    if name == "kokoro":
        from voice.kokoro_engine import Engine
        return Engine(**kw)
    if name == "kitten":
        from voice.kitten_engine import Engine
        return Engine(**kw)
    if name in ("chatterbox-turbo", "chatterbox-nano", "chatterbox-multi"):
        from voice.chatterbox_engine import Engine
        return Engine(kind=name, ref=kw.pop("ref", None), **kw)
    sys.exit(f"unknown engine {name}. Run: tts.py --engines")


def resolve_default_voice(engine, lang):
    table = DEFAULT_VOICE.get(engine, {})
    if lang.startswith("hi"):
        return table.get("hi") or table.get("en") or "default"
    return table.get("en") or table.get("hi") or "default"


def main():
    ap = argparse.ArgumentParser(description="TechCM free voiceover (multi-engine).")
    ap.add_argument("folder", nargs="?")
    ap.add_argument("script", nargs="?")
    ap.add_argument("--engine", default="kokoro",
                    help="kokoro | kitten | chatterbox-turbo | chatterbox-multi | chatterbox-nano")
    ap.add_argument("--lang", default="auto", help="en | hi | auto")
    ap.add_argument("--voice", default="", help="engine-specific voice / preset name")
    ap.add_argument("--speed", type=float, default=.9)
    ap.add_argument("--cast", default="", help='Name=voice pairs for "Name: line" scripts')
    ap.add_argument("--audition", default="", help="comma list of voices; first beat only")
    ap.add_argument("--ref", default="", help="Chatterbox reference WAV (consent required if a real person)")
    ap.add_argument("--small", action="store_true", help="smaller/quantized weights when the engine supports it")
    ap.add_argument("--model-dir")
    ap.add_argument("--list-voices", action="store_true")
    ap.add_argument("--engines", action="store_true", help="print engines by language")
    ap.add_argument("--also-align", action="store_true")
    o = ap.parse_args()

    if o.engines:
        print("Engines by narration language:")
        print("  en:", ", ".join(ENGINES_BY_LANG["en"]))
        print("  hi:", ", ".join(ENGINES_BY_LANG["hi"]))
        print("optional:", "chatterbox-nano (English, CPU-oriented)")
        return

    if o.list_voices:
        if o.engine == "kokoro":
            from voice.kokoro_engine import list_voices
            list_voices(o.model_dir, o.small)
        elif o.engine == "kitten":
            from voice.kitten_engine import list_voices
            list_voices(o.model_dir, o.small)
        else:
            from voice.chatterbox_engine import list_voices
            list_voices(o.engine, o.model_dir, o.small)
        return

    if not (o.folder and o.script):
        ap.error("give a film folder and a script file")
    if not 0.5 <= o.speed <= 2.0:
        sys.exit("--speed must be between 0.5 and 2.0")

    lang = o.lang.lower()
    if lang in ("hindi", "hin"):
        lang = "hi"
    if lang in ("english", "en-us", "en-gb"):
        lang = "en"

    engine_name = o.engine.lower()
    if lang in ENGINES_BY_LANG and engine_name not in ENGINES_BY_LANG[lang] and engine_name != "chatterbox-nano":
        print(f"NOTE: --engine {engine_name} is unusual for --lang {lang}. Allowed: {ENGINES_BY_LANG.get(lang)}", flush=True)

    voice = o.voice or resolve_default_voice(engine_name, lang if lang != "auto" else "en")
    preserve = engine_name.startswith("chatterbox")

    import numpy as np
    eng = load_engine(
        engine_name,
        model_dir=o.model_dir,
        small=o.small,
        speed=o.speed,
        lang=lang,
        ref=o.ref or None,
    )

    folder = Path(o.folder)
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / "film.py").exists():
        print("note: no film.py yet. Run new_film.py for a full project, or continue for voice-only.", flush=True)

    raw = Path(o.script).read_text(encoding="utf8")
    cast = {a.split("=")[0].strip().lower(): a.split("=")[1].strip() for a in o.cast.split(",") if "=" in a}
    lines = C.parse_script(raw, cast, voice, preserve_chatterbox_tags=preserve)
    if not lines:
        sys.exit("the script has no spoken words")

    if preserve and not any(t in raw for t in C.CHATTERBOX_EVENT_TAGS):
        print(
            "NOTE: Chatterbox works best with emotion/event tags in the script "
            "(e.g. [chuckle], [sigh], [laugh], [gasp]). See references/free-voice.md.",
            flush=True,
        )

    parts = folder / "voice_parts"
    parts.mkdir(exist_ok=True)

    def speak(text, v):
        return eng.speak(text, v, parts)

    if o.audition:
        first = " ".join(l["text"] for l in lines if l["beat"] == lines[0]["beat"])[:400]
        out = folder / "audition"
        out.mkdir(exist_ok=True)
        for v in [v.strip() for v in o.audition.split(",") if v.strip()]:
            a, _ = speak(first, v)
            w = out / f"{engine_name}_{v.replace(':', '-').replace('+', '_')}.wav"
            a = C.loudness_match(w, a)
            C.save_wav(w, a)
            C.to_mp3(w, w.with_suffix(".mp3"))
            print("audition", w.with_suffix(".mp3"), flush=True)
        return

    pieces, rows, t, warned = [], [], 0.0, False
    for i, ln in enumerate(lines):
        print(f"line {i + 1}/{len(lines)} [{engine_name}]", flush=True)
        a, spoken_lang = speak(ln["text"], ln["voice"])
        if (spoken_lang or "").startswith("hi") and not warned and not re.search(r"[\u0900-\u097F]", ln["text"]):
            print(
                "NOTE: Hindi engine reading mostly Roman text — convert Hindi words to Devanagari for natural Hindi.",
                flush=True,
            )
            warned = True
        if i:
            pieces.append(np.zeros(int(ln["gap"] * C.SR), np.float32))
            t += ln["gap"]
        rows.append({
            "n": i, "beat": ln["beat"], "voice": ln["voice"], "engine": engine_name,
            "start": round(t, 3), "end": round(t + len(a) / C.SR, 3), "text": ln["text"],
        })
        pieces.append(a)
        t += len(a) / C.SR
    pieces.append(np.zeros(int(.3 * C.SR), np.float32))
    vo = np.concatenate(pieces)
    wav = folder / "vo.wav"
    vo = C.loudness_match(wav, vo)
    C.save_wav(wav, vo)
    mp3 = folder / "vo.mp3"
    has_mp3 = C.to_mp3(wav, mp3)

    json.dump(rows, open(folder / "vo_lines.json", "w", encoding="utf8"), ensure_ascii=False, indent=1)
    beats = {}
    for r in rows:
        beats.setdefault(r["beat"], []).append(r["text"])
    # strip emotion tags from vo_script used for human reading / optional align
    plain = []
    for v in beats.values():
        plain.append(" ".join(C.clean_text(s, preserve_chatterbox_tags=False) for s in v))
    (folder / "vo_script.txt").write_text("\n\n".join(plain) + "\n", encoding="utf8")
    json.dump([[a["end"], b["start"]] for a, b in zip(rows, rows[1:])], open(folder / "pauses.json", "w"))

    dur = len(vo) / C.SR
    timing_path = C.write_timing(folder, rows, dur, engine=engine_name)

    meta = {
        "engine": engine_name, "lang": lang, "voice": voice,
        "watermark": engine_name.startswith("chatterbox"),
        "emotion_tags": preserve,
    }
    json.dump(meta, open(folder / "vo_meta.json", "w"), indent=1)

    if o.also_align:
        aligned = folder / "timing_aligned.json"
        print("also running silence-based align.py ->", aligned.name, flush=True)
        subprocess.run(
            [sys.executable, str(SCRIPTS / "align.py"), str(wav), str(folder / "vo_script.txt"), "--out", str(aligned)],
            check=False,
        )

    words = sum(len(C.clean_text(r["text"], False).split()) for r in rows) or 1
    print(f"\nengine {engine_name} | voice {dur:.2f} s | {len(rows)} lines | {len(beats)} beats | ~{words / dur * 60:.0f} wpm")
    print("timing.json: exact TTS line starts. film.voice('vo.wav')")
    if preserve:
        print("Chatterbox: Perth watermark present; emotion tags were preserved in synthesis.")
    print("OUTPUT", wav.resolve(), "|", mp3.resolve() if has_mp3 else "(mp3 skipped)", "|", timing_path.resolve())


if __name__ == "__main__":
    main()

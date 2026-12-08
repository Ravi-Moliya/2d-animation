"""Shared helpers for TechCM free voiceover engines."""
import json, os, re, shutil, subprocess, sys, urllib.request, wave
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
SR = 24000

# Language -> engines offered in the skill UX
ENGINES_BY_LANG = {
    "en": ["kokoro", "chatterbox-turbo"],
    "hi": ["kokoro", "kitten", "chatterbox-multi"],
}
DEFAULT_VOICE = {
    "kokoro": {"en": "am_michael", "hi": "hm_omega"},
    "kitten": {"en": "Eleanor", "hi": "Arjun"},
    "chatterbox-turbo": {"en": "default"},
    "chatterbox-multi": {"hi": "default"},
}

# Official Chatterbox Turbo/Nano event tags (Resemble AI). Keep these in the spoken script.
CHATTERBOX_EVENT_TAGS = [
    "[clear throat]", "[sigh]", "[shush]", "[cough]", "[groan]",
    "[sniff]", "[gasp]", "[chuckle]", "[laugh]",
]
# Extra delivery tokens present in Turbo tokenizer (use sparingly; official demos highlight event tags)
CHATTERBOX_DELIVERY_TAGS = [
    "[angry]", "[fear]", "[surprised]", "[whispering]", "[advertisement]",
    "[dramatic]", "[narration]", "[crying]", "[happy]", "[sarcastic]",
]
CHATTERBOX_TAGS = set(CHATTERBOX_EVENT_TAGS + CHATTERBOX_DELIVERY_TAGS)

GAPS = {"sentence": .3, "reveal": .65, "line": .5, "beat": .95}
PAUSE = re.compile(
    r"\[\s*pause\s*([\d.]+)\s*s?\s*\]|<break\s+time=\"([\d.]+)\s*s\"\s*/?>|\[\s*(short|long)\s*pause\s*\]",
    re.I,
)
ABBR = re.compile(r"(?:\b(?:Mr|Mrs|Ms|Dr|St|Sr|Jr|vs|etc|No)|\b[A-Z])\.$")
# Match a bracket tag; used to preserve Chatterbox emotion tags while stripping other [notes]
TAG_RE = re.compile(r"\[[^\]]*\]")


def ffmpeg():
    found = shutil.which("ffmpeg")
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found. Run scripts/doctor.py first.")


def pip(*pkgs):
    for extra in ([], ["--user"], ["--break-system-packages"]):
        if subprocess.run([sys.executable, "-m", "pip", "install", "-q", *extra, *pkgs], capture_output=True).returncode == 0:
            return True
    return False


def model_dir(arg=None):
    chosen = arg or os.environ.get("TECHCM_VOICE_DIR")
    if chosen:
        Path(chosen).mkdir(parents=True, exist_ok=True)
        return Path(chosen)
    cands = [Path.home() / ".cache" / "techcm-voice", SKILL / ".voice-models", Path.cwd() / ".voice-models"]
    for d in cands:
        if d.exists():
            return d
    for d in cands:
        try:
            d.mkdir(parents=True, exist_ok=True)
            (d / ".w").write_text("ok")
            (d / ".w").unlink()
            return d
        except OSError:
            continue
    sys.exit("no writable folder for voice models. Pass --model-dir.")


def download(url, dest, min_bytes=1000):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size >= min_bytes:
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    print("downloading", dest.name, "(one time)", flush=True)
    try:
        with urllib.request.urlopen(url, timeout=180) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, 1 << 20)
    except Exception as e:
        if not (shutil.which("curl") and subprocess.run(["curl", "-sSLf", "-o", str(tmp), url]).returncode == 0):
            if tmp.exists():
                tmp.unlink()
            sys.exit(f"could not download {url}: {e}\nFallback: upload your own MP3, or try another --engine.")
    if tmp.stat().st_size < min_bytes:
        tmp.unlink(missing_ok=True)
        sys.exit(f"download too small for {url}")
    os.replace(tmp, dest)
    return dest


def clean_text(t, preserve_chatterbox_tags=False):
    t = re.sub(r"<[^>]+>", " ", t)
    if preserve_chatterbox_tags:
        def keep_or_drop(m):
            tag = m.group(0)
            # keep emotion/event tags; drop pause (handled separately) and stage notes
            low = tag.lower()
            if low.startswith("[pause") or "short pause" in low or "long pause" in low:
                return " "
            if tag in CHATTERBOX_TAGS or tag.lower() in {x.lower() for x in CHATTERBOX_TAGS}:
                return tag
            # normalize case for known tags
            for known in CHATTERBOX_TAGS:
                if known.lower() == low:
                    return known
            return " "
        t = TAG_RE.sub(keep_or_drop, t)
    else:
        t = TAG_RE.sub(" ", t)
    t = re.sub(r"[*_`~#]", "", t).replace("…", "...")
    return re.sub(r"\s+", " ", t).strip()


def sentences(t):
    out = []
    for piece in re.split(r"(?<=[.!?।])\s+", t):
        if out and ABBR.search(out[-1]):
            out[-1] += " " + piece
        else:
            out.append(piece)
    return [s for s in out if re.search(r"[\w\u0900-\u097F]", s)]


def parse_script(raw, cast, voice0, preserve_chatterbox_tags=False):
    """Script -> spoken lines with the gap before each one."""
    stream = []
    for b, para in enumerate(p for p in re.split(r"\n\s*\n", raw.replace("\r", "")) if p.strip()):
        stream.append(("beat",))
        for k, row in enumerate(r.strip() for r in para.split("\n") if r.strip() and not r.strip().startswith("#")):
            if k:
                stream.append(("line",))
            voice, m = voice0, re.match(r"([^:\[\]<>]{1,30}):\s*(.*)$", row)
            if m and m.group(1).strip().lower() in cast:
                voice, row = cast[m.group(1).strip().lower()], m.group(2)
            pos = 0
            for pm in list(PAUSE.finditer(row)) + [None]:
                chunk = clean_text(row[pos: pm.start() if pm else len(row)], preserve_chatterbox_tags)
                for s in sentences(chunk):
                    stream.append(("text", s, voice, b))
                if pm:
                    num = pm.group(1) or pm.group(2)
                    secs = float(num) if num else (.6 if pm.group(3).lower() == "short" else 1.5)
                    stream.append(("pause", secs))
                    pos = pm.end()
    lines, kinds, extra, reveal = [], set(), 0.0, False
    for tok in stream:
        if tok[0] == "text":
            gap = 0.0
            if lines:
                gap = extra if extra else max([GAPS[x] for x in kinds] + [GAPS["reveal" if reveal else "sentence"]])
            lines.append({"text": tok[1], "voice": tok[2], "beat": tok[3], "gap": round(gap, 3)})
            kinds, extra, reveal = set(), 0.0, tok[1].endswith("...")
        elif tok[0] == "pause":
            extra += tok[1]
        else:
            kinds.add(tok[0])
    return lines


def trim(a, floor=.004):
    import numpy as np
    idx = np.where(np.abs(a) > floor)[0]
    if not len(idx):
        return a
    pad = int(.02 * SR)
    return a[max(0, idx[0] - pad): idx[-1] + pad]


def save_wav(path, a, sr=SR):
    import numpy as np
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())


def to_mp3(wav, mp3):
    return subprocess.run([ffmpeg(), "-y", "-v", "error", "-i", str(wav), "-c:a", "libmp3lame", "-b:a", "192k", str(mp3)]).returncode == 0


def loudness_match(path, a, target=-16.0, sr=SR):
    import numpy as np
    save_wav(path, a, sr=sr)
    tmp = path.with_name(path.stem + "_ln.wav")
    chain = f"acompressor=threshold=0.125:ratio=2.5:attack=8:release=120,loudnorm=I={target}:TP=-1.5:LRA=9"
    if subprocess.run([ffmpeg(), "-y", "-v", "error", "-i", str(path), "-af", chain, "-ar", str(sr), "-ac", "1", str(tmp)]).returncode == 0:
        with wave.open(str(tmp)) as w:
            b = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2").astype(np.float32) / 32767
        tmp.unlink()
        if abs(len(b) - len(a)) < sr // 100:
            return np.pad(b, (0, max(0, len(a) - len(b))))[: len(a)]
    return a * min(10 ** (-1.5 / 20) / max(np.abs(a).max(), 1e-6), 4.0)


def resample_to(a, sr_in, sr_out=SR):
    import numpy as np
    if sr_in == sr_out:
        return np.asarray(a, dtype=np.float32)
    # linear resample (good enough for VO; avoids requiring scipy)
    x = np.asarray(a, dtype=np.float32)
    n_out = int(round(len(x) * sr_out / sr_in))
    if n_out <= 1 or len(x) <= 1:
        return x
    t_old = np.linspace(0.0, 1.0, len(x), endpoint=False)
    t_new = np.linspace(0.0, 1.0, n_out, endpoint=False)
    return np.interp(t_new, t_old, x).astype(np.float32)


def write_timing(folder, rows, duration, engine="tts"):
    sentences_out = []
    for i, r in enumerate(rows):
        nxt = rows[i + 1]["start"] if i + 1 < len(rows) else duration
        pause = round(max(0.0, nxt - r["end"]), 2)
        sentences_out.append({
            "i": i,
            "text": r["text"],
            "start": round(r["start"], 2),
            "end": round(nxt, 2),
            "pause_after": pause,
        })
    silences = [[round(a["end"], 2), round(b["start"], 2)] for a, b in zip(rows, rows[1:]) if b["start"] > a["end"] + 0.02]
    data = {"duration": round(duration, 2), "sentences": sentences_out, "silences": silences, "source": engine}
    out = Path(folder) / "timing.json"
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return out


def pick_device():
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"

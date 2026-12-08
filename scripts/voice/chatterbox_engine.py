"""Chatterbox Turbo (EN) and Multilingual (HI) — MIT. Outputs include Perth watermark.

Turbo/Nano need a short reference WAV (default: Resemble demo sample). Multilingual uses language_id.
Emotion/event tags in the script are spoken as effects — do not strip them.
"""
import hashlib, sys
from pathlib import Path

from . import common as C

REF_EN = "https://storage.googleapis.com/chatterbox-demo-samples/turbo/2.wav"
GUIDE_TURBO = """Chatterbox Turbo (MIT, English). Built-in Perth watermark on every file.
Requires a reference WAV (default narrator sample is downloaded once). Pass --ref path.wav to use your own
(only with consent for that person's voice).

Emotion / event tags (put these IN the spoken script for better delivery):
  [laugh] [chuckle] [sigh] [gasp] [cough] [clear throat] [groan] [sniff] [shush]
Optional delivery tags: [happy] [dramatic] [narration] [whispering] [surprised] [sarcastic] [angry] [fear] [crying]

Example: Oh, that's wild! [chuckle] Anyway… the map starts spreading from Anatolia.
"""
GUIDE_MULTI = """Chatterbox Multilingual (MIT). Use for Hindi with --lang hi.
Same Perth watermark. Prefer Devanagari for Hindi words. Emotion tags as for Turbo when supported.
Pass --ref for a speaker reference (optional; consent required for a real person's voice).
"""


def _load_turbo(nano=False):
    try:
        from chatterbox.tts_turbo import ChatterboxTurboTTS
    except ImportError:
        print("installing chatterbox-tts (one time)", flush=True)
        if not C.pip("chatterbox-tts"):
            sys.exit("chatterbox-tts would not install. Try --engine kokoro or upload an MP3.")
        from chatterbox.tts_turbo import ChatterboxTurboTTS
    return ChatterboxTurboTTS


def _load_multi():
    try:
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    except ImportError:
        print("installing chatterbox-tts (one time)", flush=True)
        if not C.pip("chatterbox-tts"):
            sys.exit("chatterbox-tts would not install. Try --engine kitten/kokoro or upload an MP3.")
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    return ChatterboxMultilingualTTS


def list_voices(kind="chatterbox-turbo", model_dir=None, small=False):
    print(GUIDE_MULTI if kind == "chatterbox-multi" else GUIDE_TURBO)
    print("voice presets: default (uses --ref / bundled demo reference). Custom: pass --ref your.wav")
    print("event tags:", " ".join(C.CHATTERBOX_EVENT_TAGS))


def ensure_ref(ref, model_dir, lang="en"):
    if ref:
        p = Path(ref)
        if not p.exists():
            sys.exit(f"reference WAV not found: {ref}")
        return p
    d = C.model_dir(model_dir) / "chatterbox_refs"
    # Official Resemble demo sample (not a private person's voice you must clear)
    dest = d / "en_turbo_default.wav"
    return C.download(REF_EN, dest, min_bytes=5000)


class Engine:
    preserve_emotion_tags = True

    def __init__(self, kind="chatterbox-turbo", model_dir=None, small=False, speed=0.9, lang="auto", ref=None, device=None):
        self.np = __import__("numpy")
        self.kind = kind
        self.name = kind
        self.speed = speed  # Chatterbox has no direct speed; kept for cache key / future
        self.lang = "hi" if lang in ("hi", "hin", "hindi", "auto") and kind == "chatterbox-multi" else (
            "en" if lang in ("auto", "en", "en-us", "en-gb") else lang
        )
        self.device = device or C.pick_device()
        self.model_dir = model_dir
        print(f"loading {kind} on {self.device}…", flush=True)
        if kind == "chatterbox-turbo":
            TTS = _load_turbo()
            try:
                self.m = TTS.from_pretrained(device=self.device, nano=False)
            except TypeError:
                self.m = TTS.from_pretrained(device=self.device)
            self.ref = ensure_ref(ref, model_dir, "en")
            self.sr = getattr(self.m, "sr", 24000)
        elif kind == "chatterbox-nano":
            TTS = _load_turbo()
            try:
                self.m = TTS.from_pretrained(device=self.device, nano=True)
            except TypeError:
                sys.exit("this chatterbox-tts build has no nano=True; use --engine chatterbox-turbo")
            self.ref = ensure_ref(ref, model_dir, "en")
            self.sr = getattr(self.m, "sr", 24000)
            self.name = "chatterbox-nano"
        else:
            TTS = _load_multi()
            self.m = TTS.from_pretrained(device=self.device)
            self.ref = Path(ref) if ref else None
            if self.ref and not self.ref.exists():
                sys.exit(f"reference WAV not found: {ref}")
            self.sr = getattr(self.m, "sr", 24000)
        print("NOTE: Chatterbox adds an inaudible Perth watermark to every file (MIT; commercial use OK).", flush=True)

    def speak(self, text, voice, cache_dir: Path):
        ref_key = str(self.ref) if self.ref else "none"
        key = hashlib.sha1(f"{self.name}|{self.device}|{ref_key}|{self.lang}|{text}".encode()).hexdigest()[:16]
        f = Path(cache_dir) / f"{key}.npy"
        if f.exists():
            return self.np.load(f), self.lang
        kw = {}
        if self.kind in ("chatterbox-turbo", "chatterbox-nano"):
            kw["audio_prompt_path"] = str(self.ref)
            wav = self.m.generate(text, **kw)
        else:
            kw["language_id"] = "hi" if self.lang.startswith("hi") else self.lang
            if self.ref:
                kw["audio_prompt_path"] = str(self.ref)
            try:
                wav = self.m.generate(text, **kw)
            except TypeError:
                # older API: positional language
                wav = self.m.generate(text, language_id=kw["language_id"])
        # tensor or ndarray
        if hasattr(wav, "detach"):
            a = wav.squeeze().detach().cpu().numpy().astype("float32")
        else:
            a = self.np.asarray(wav, dtype=self.np.float32).reshape(-1)
        a = C.trim(a)
        if int(self.sr) != C.SR:
            a = C.resample_to(a, int(self.sr), C.SR)
        self.np.save(f, a)
        return a, self.lang

"""Kokoro-82M via kokoro-onnx (Apache-2.0 weights)."""
import hashlib, sys
from pathlib import Path

from . import common as C

REL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL = {"full": "kokoro-v1.0.onnx", "small": "kokoro-v1.0.int8.onnx"}
VOICES = "voices-v1.0.bin"
LANG = {"a": "en-us", "b": "en-gb", "h": "hi", "e": "es", "f": "fr-fr", "i": "it", "j": "ja", "p": "pt-br", "z": "cmn"}
GUIDE = """Kokoro voices (Apache-2.0):
  am_michael   warm US male (default EN)     bm_george   calm UK male
  bm_fable     soft UK male                  am_onyx     deep US male
  af_heart     strongest US female           bf_emma     clear UK female
Hindi (Devanagari for Hindi words): hm_omega, hm_psi (male)  hf_alpha, hf_beta (female)
Blend: --voice "am_michael:0.6+bm_george:0.4"
"""


def _load():
    try:
        from kokoro_onnx import Kokoro
    except ImportError:
        print("installing kokoro-onnx (one time)", flush=True)
        if not C.pip("kokoro-onnx"):
            sys.exit("kokoro-onnx would not install (needs Python 3.10-3.13). Try --engine kitten or upload an MP3.")
        from kokoro_onnx import Kokoro
    return Kokoro


def list_voices(model_dir=None, small=False):
    Kokoro = _load()
    d = C.model_dir(model_dir)
    mname = MODEL["small" if small else "full"]
    k = Kokoro(str(C.download(REL + mname, d / mname, 1_000_000)), str(C.download(REL + VOICES, d / VOICES, 1_000_000)))
    print(GUIDE)
    print("all voices:", " ".join(sorted(k.get_voices())))


def _style(k, spec):
    parts = [(p.split(":")[0].strip(), float(p.split(":")[1]) if ":" in p else 1.0) for p in spec.split("+")]
    for n, _ in parts:
        if n not in k.get_voices():
            sys.exit(f"unknown Kokoro voice {n}. Run: tts.py --engine kokoro --list-voices")
    lang = LANG.get(parts[0][0][0], "en-us")
    if len(parts) == 1:
        return parts[0][0], lang
    tot = sum(w for _, w in parts)
    return sum(k.get_voice_style(n) * (w / tot) for n, w in parts), lang


class Engine:
    name = "kokoro"
    preserve_emotion_tags = False

    def __init__(self, model_dir=None, small=False, speed=0.9, lang="auto"):
        import numpy as np  # noqa: F401
        self.np = __import__("numpy")
        self.speed = speed
        self.lang_override = lang
        self.mname = MODEL["small" if small else "full"]
        Kokoro = _load()
        d = C.model_dir(model_dir)
        self.k = Kokoro(str(C.download(REL + self.mname, d / self.mname, 1_000_000)),
                        str(C.download(REL + VOICES, d / VOICES, 1_000_000)))
        self._styles = {}

    def speak(self, text, voice, cache_dir: Path):
        if voice not in self._styles:
            self._styles[voice] = _style(self.k, voice)
        style, lang = self._styles[voice]
        lang = lang if self.lang_override == "auto" else self.lang_override
        key = hashlib.sha1(f"kokoro|{self.mname}|{voice}|{self.speed}|{lang}|{text}".encode()).hexdigest()[:16]
        f = Path(cache_dir) / f"{key}.npy"
        if f.exists():
            return self.np.load(f), lang
        a, _ = self.k.create(text, voice=style, speed=self.speed, lang=lang)
        a = C.trim(self.np.asarray(a, dtype=self.np.float32))
        self.np.save(f, a)
        return a, lang

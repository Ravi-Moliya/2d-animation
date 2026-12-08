"""Kitten TTS 2 Mini (Apache-2.0) — CPU ONNX, strong Hindi presets."""
import hashlib, sys
from pathlib import Path

from . import common as C

GUIDE = """Kitten TTS 2 Mini voices (Apache-2.0, ONNX CPU):
English: Eleanor, Martha, Serena, Iris, Grace, Edith, Diana, Otis, Vincent, Max, Danny
Hindi:   Priya, Ananya (female)   Arjun, Vikram (male)   ← preferred for Hindi VO
Pass --voice Arjun  (or Priya). Language follows the voice.
"""

HINDI = {"Priya", "Ananya", "Arjun", "Vikram"}
DEFAULTS = {"en": "Eleanor", "hi": "Arjun"}


def _load():
    try:
        from kittenml import KittenTTS
    except ImportError:
        try:
            from kitten_tts import KittenTTS  # older package name fallback
        except ImportError:
            print("installing kittenml (one time)", flush=True)
            if not C.pip("kittenml") and not C.pip("kitten-tts"):
                sys.exit("kittenml would not install. Try --engine kokoro or upload an MP3.")
            try:
                from kittenml import KittenTTS
            except ImportError:
                from kitten_tts import KittenTTS
    return KittenTTS


def list_voices(model_dir=None, small=False):
    print(GUIDE)
    try:
        KittenTTS = _load()
        m = KittenTTS("KittenML/kitten-tts-2-mini", weights="int4" if small else "int8")
        voices = getattr(m, "available_voices", None)
        if callable(voices):
            voices = voices()
        if isinstance(voices, dict):
            for lang, names in voices.items():
                print(f"  {lang}:", ", ".join(names) if isinstance(names, (list, tuple)) else names)
        else:
            print("  (see GUIDE above; package did not return available_voices)")
    except Exception as e:
        print("could not load model to list voices:", e)
        print(GUIDE)


class Engine:
    name = "kitten"
    preserve_emotion_tags = False

    def __init__(self, model_dir=None, small=False, speed=0.9, lang="auto"):
        self.np = __import__("numpy")
        self.speed = speed
        self.lang = "hi" if lang in ("hi", "hin", "hindi") else ("en" if lang in ("en", "en-us", "en-gb") else lang)
        KittenTTS = _load()
        # Cache HF downloads under TECHCM_VOICE_DIR when possible
        d = C.model_dir(model_dir)
        try:
            import os
            os.environ.setdefault("HF_HOME", str(d / "hf"))
        except Exception:
            pass
        weights = "int4" if small else "int8"
        print(f"loading Kitten TTS 2 Mini ({weights})…", flush=True)
        self.m = KittenTTS("KittenML/kitten-tts-2-mini", weights=weights)
        self.sr = 24000

    def speak(self, text, voice, cache_dir: Path):
        v = voice or DEFAULTS.get(self.lang if self.lang != "auto" else "en", "Eleanor")
        if v.lower() == "default":
            v = DEFAULTS["hi" if self.lang == "hi" else "en"]
        # title-case common names
        if v.lower() in {x.lower() for x in HINDI | {"Eleanor", "Martha", "Serena", "Iris", "Grace", "Edith", "Diana", "Otis", "Vincent", "Max", "Danny"}}:
            v = next(x for x in (list(HINDI) + ["Eleanor", "Martha", "Serena", "Iris", "Grace", "Edith", "Diana", "Otis", "Vincent", "Max", "Danny"]) if x.lower() == v.lower())
        key = hashlib.sha1(f"kitten|{v}|{self.speed}|{text}".encode()).hexdigest()[:16]
        f = Path(cache_dir) / f"{key}.npy"
        if f.exists():
            a = self.np.load(f)
            return a, "hi" if v in HINDI else "en"
        kw = {"voice": v, "speed": self.speed}
        try:
            audio = self.m.generate(text, **kw)
        except TypeError:
            audio = self.m.generate(text, voice=v)
        a = C.trim(self.np.asarray(audio, dtype=self.np.float32).reshape(-1))
        if getattr(self.m, "sample_rate", self.sr) and getattr(self.m, "sample_rate", self.sr) != C.SR:
            a = C.resample_to(a, int(self.m.sample_rate), C.SR)
        self.np.save(f, a)
        return a, "hi" if v in HINDI else "en"

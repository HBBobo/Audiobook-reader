# main_tts.py
# XTTS v2 HU TTS – style priming (silent), nagyobb chunkok, crossfade,
# guard tail (őrszó) + utólagos levágás a chunk végéről, opcionális echo.

import warnings, re
import numpy as np
import soundfile as sf

# --- PyTorch / torchaudio patchek (ha szükséges a rendszeredhez) ---
import torch
_original_load = torch.load
torch.load = lambda *a, **k: _original_load(*a, **({**k, "weights_only": False} if "weights_only" not in k else k))

warnings.filterwarnings("ignore", category=UserWarning, module="jieba")

import torchaudio
import soundfile as _sf
import numpy as _np
__orig_ta_load = torchaudio.load
def __patched_ta_load(path, *a, **k):
    try:
        y, sr = _sf.read(path, dtype="float32")
        if y.ndim == 1:
            y = y[_np.newaxis, :]
        else:
            y = y.T
        return torch.from_numpy(y), sr
    except Exception:
        return __orig_ta_load(path, *a, **k)
torchaudio.load = __patched_ta_load
# -------------------------------------------------------------------

from TTS.api import TTS
from tqdm import tqdm


# ---------- helpers ----------
def split_into_chunks(text: str, max_chars: int = 900):
    """Bekezdés + mondat szerinti darabolás, max hossz korláttal."""
    parts = re.split(r"\n{2,}", text.strip())
    chunks = []
    for part in parts:
        sentences = re.split(r'(?<=[\.\!\?\…])\s+', part.strip())
        cur = ""
        for s in sentences:
            if not s:
                continue
            if len(s) > max_chars:
                words, tmp = s.split(), ""
                for w in words:
                    if len(tmp) + 1 + len(w) > max_chars:
                        chunks.append(tmp.strip())
                        tmp = w
                    else:
                        tmp = (tmp + " " + w).strip()
                if tmp:
                    chunks.append(tmp.strip())
            else:
                if len(cur) + 1 + len(s) > max_chars and cur:
                    chunks.append(cur.strip())
                    cur = s
                else:
                    cur = (cur + " " + s).strip()
        if cur:
            chunks.append(cur.strip())
    return [c for c in chunks if c]


def fade_out(wav: np.ndarray, sr: int, fade_ms: float = 8.0) -> np.ndarray:
    """Rövid lineáris fade-out a kattogás ellen."""
    n = int(sr * (fade_ms / 1000.0))
    if n <= 0 or wav.size <= n:
        return wav
    wav[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
    return wav


def crossfade_join(a: np.ndarray, b: np.ndarray, sr: int, xfade_ms: float = 25.0) -> np.ndarray:
    """Overlap-add crossfade a->b."""
    if a.ndim == 1: a = a[:, None]
    if b.ndim == 1: b = b[:, None]
    nfade = max(1, int(sr * (xfade_ms / 1000.0)))
    n_a, ch = a.shape
    n_b = b.shape[0]
    if nfade >= min(n_a, n_b):
        nfade = max(1, min(n_a, n_b) // 2)
    out = np.zeros((n_a + n_b - nfade, ch), dtype=np.float32)
    out[:n_a] += a
    fo = np.linspace(1.0, 0.0, nfade, dtype=np.float32)[:, None]
    fi = np.linspace(0.0, 1.0, nfade, dtype=np.float32)[:, None]
    out[n_a - nfade:n_a] = out[n_a - nfade:n_a] * fo + b[:nfade] * fi
    out[n_a:] += b[nfade:]
    return out.squeeze(-1)


def add_echo(x: np.ndarray, sr: int,
             taps=((0.080, 0.18), (0.160, 0.12)),
             wet=0.20, dry=1.0) -> np.ndarray:
    """Nagyon finom multi-tap echo beszédre."""
    if x.ndim == 1: x = x[:, None]
    n, ch = x.shape
    max_delay = int(max(d for d, _ in taps) * sr) if taps else 0
    out = np.zeros((n + max_delay, ch), dtype=np.float32)
    out[:n] += dry * x
    for d_sec, g in taps:
        d = int(d_sec * sr)
        out[d:d + n] += wet * g * x
    peak = np.max(np.abs(out)) + 1e-9
    if peak > 1.0: out /= peak * 1.02
    return out.squeeze(-1)
# ----------------------------


def synthesize_tts(
    text: str,
    speaker_wav,                      # str vagy list[str]
    out: str = "magyar_tts.wav",
    *,
    instruction: str | None = None,   # pl. "calm, thoughtful narration with natural pauses"
    language: str = "hu",
    model: str = "tts_models/multilingual/multi-dataset/xtts_v2",
    max_chars: int = 900,             # nagyobb chunkok a folyamatosságért
    continuous: bool = True,          # split_sentences kikapcs (ha támogatott) + crossfade
    xfade_ms: float = 25.0,           # chunk-összefésülés
    fade_ms: float = 8.0,             # apró fade a chunk végén

    # --- HEAD GUARD (eleje lenyelés ellen) ---
    head_guard_text: str = " igen,",
    head_cut_ms: int = 300,           # ennyit vágunk le a generált chunk ELEJÉRŐL

    # --- TAIL GUARD (vége lenyelés ellen) ---
    tail_guard_text: str = " igen.",
    tail_cut_ms: int = 320,           # ennyit vágunk le a generált chunk VÉGÉRŐL

    # --- Extra szünet (ha tényleges pausz kell a chunk elejére) ---
    preroll_silence_ms: int = 120,    # ennyi csendet beszúrunk a vágás UTÁN a chunk elejére

    # --- Echo opció ---
    echo: bool = False,
    echo_wet: float = 0.20,
    echo_taps: tuple[tuple[float, float], ...] = ((0.08, 0.18), (0.16, 0.12)),
) -> tuple[str, str | None]:
    """
    XTTS v2 szintézis folytonos beszéddel és head/tail guard védelemmel.
    - Stílus-priming külön, nem mentjük.
    - Minden chunk elejére és végére guard szöveg kerül; a generált audió ELEJÉBŐL és VÉGÉBŐL
      fix ms-okat levágunk, így a modell „harapásai” a guardon csattannak.
    - Opcionális preroll csend a chunk elejére, ha biztos szünetet akarsz induláskor.
    - Crossfade illesztés, enyhe normalizálás, opcionális echo.
    """
    print(f"Loading model: {model}")
    tts = TTS(model)
    sr = getattr(getattr(tts, "synthesizer", None), "output_sample_rate", 24000)
    print(f"Output sample rate: {sr} Hz")

    # 1) Stílus priming – külön, NEM rögzítjük
    if instruction:
        prime = f"[Style: {instruction}]"
        print(f"Priming style (not recorded): {prime}")
        try:
            _ = tts.tts(text=prime, speaker_wav=speaker_wav, language=language)
        except Exception as e:
            print(f"(Warning) priming failed, continue: {e}")

    # 2) Chunkolás
    chunks = split_into_chunks(text, max_chars=max_chars)
    print(f"Generating {len(chunks)} chunk(s)...")

    # 3) Folyamatos generálás
    full = None
    tts_kwargs = {}
    if continuous:
        tts_kwargs["split_sentences"] = False  # ha nem támogatott, TypeError -> retry

    def ms2samp(ms: int) -> int:
        return max(0, int(sr * (ms / 1000.0)))

    headN = ms2samp(head_cut_ms)
    tailN = ms2samp(tail_cut_ms)
    prerollN = ms2samp(preroll_silence_ms)

    for c in tqdm(chunks, desc="TTS", unit="chunk"):
        # guard szöveg hozzáadása
        c_aug = f"{(head_guard_text or '')} {c}{(tail_guard_text or '')}"

        # TTS hívás (split_sentences kompat.)
        try:
            w = tts.tts(text=c_aug, speaker_wav=speaker_wav, language=language, **tts_kwargs)
        except TypeError:
            w = tts.tts(text=c_aug, speaker_wav=speaker_wav, language=language)

        w = np.asarray(w, dtype=np.float32).flatten()

        # ELEJE vágás (head guard levágása + modell esetleges lenyelése)
        if headN > 0 and w.size > headN:
            w = w[headN:]

        # VÉGE vágás (tail guard levágása + modell esetleges lenyelése)
        if tailN > 0 and w.size > tailN:
            w = w[:-tailN]

        # opcionális preroll csend a chunk ELEJÉRE (kényszerített pausz)
        if prerollN > 0:
            w = np.concatenate([np.zeros(prerollN, dtype=np.float32), w], dtype=np.float32)

        # kis fade a chunk végén
        if fade_ms > 0:
            w = fade_out(w, sr, fade_ms=fade_ms)

        # összefűzés
        if full is None:
            full = w
        else:
            if continuous:
                full = crossfade_join(full, w, sr, xfade_ms=xfade_ms)
            else:
                full = np.concatenate([full, w], dtype=np.float32)

    if full is None:
        raise RuntimeError("No audio generated.")

    # 4) Enyhe normalizálás
    peak = float(np.max(np.abs(full)) + 1e-9)
    if peak > 0:
        full = 0.97 * full / peak

    sf.write(out, full, sr, subtype="PCM_16")
    print(f"Wrote: {out}")

    out_echo = None
    if echo:
        echoed = add_echo(full, sr, taps=echo_taps, wet=echo_wet, dry=1.0)
        out_echo = out.replace(".wav", "_echo.wav")
        peak_e = float(np.max(np.abs(echoed)) + 1e-9)
        if peak_e > 0:
            echoed = 0.97 * echoed / peak_e
        sf.write(out_echo, echoed, sr, subtype="PCM_16")
        print(f"Wrote (echo): {out_echo}")

    return out, out_echo


# ---- gyors minta (CLI nélkül) ----
if __name__ == "__main__":
    demo_text = """
        ELSŐ RÉSZ

        Szombat hajnalban, amikor mentem ki a reptérre, még nem szállt fel a köd. Ahogy a városszéli mezőn befordult a taxi a kettes terminál felé, egy fekete kutya feküdt az út közepén. Még rángatózott. Az előttünk száguldó kocsi gázolhatta el. A taxis fékezett, félrehúzott, kiszállt. A dzsekije alól elővett egy darab acélkábelt, kétszer homlokon vágta az állatot, aztán a hátsó lábától fogva kihúzta az útszélre. Elnézést, mondta, amikor visszaült. Semmi baj, mondtam. Szabad András vagyok, ötvenkét éves, fotográfus. Elég ismert. Pontosabban nagyon. Persze, ez önmagában még aligha ok arra, hogy az ember leírja az életét. Azért mentem Stockholmba, hogy elvégezzenek egy vizsgálatot. Két éve nem fényképezek. Amióta Éva meghalt. Elöljáróban annyit még tisztáznom kell, hogy nem hiszek Istenben. Sokáig nem így gondoltam, de ezt most már tisztán látom. Ez természetesen nem Istenről szól, hanem rólam. Nincs bennem hit. A hit nélküli remény pedig nem több, mint bizonyos esélyek számolgatása. S így, mint minden számolgatás, kissé nevetséges. Például: összecserélt-e Pesten az orvos véletlenül két leletet. Vagy igen, vagy nem. Ennek ellenére látnom kell azt is, hogy hiába nem vagyok alkalmas annak okát kétségbevonhatatlanul Istenben találni, a világban mégiscsak jelen van valamiféle gondviselés. Lehet, hogy hatalmasabb nálunk, lehet, hogy belőlünk fakad. Ezt senki nem fogja eldönteni. Kornél azt mondta, írjam le az életem, ha az ember ránéz egyben az egészre, az ilyesmi el szokott dőlni magától.

    """
    # Use multiple speaker reference files for better voice cloning
    demo_speaker = [
        r"data\macsai\01.wav",
        r"data\macsai\02.wav",
        r"data\macsai\03.wav",
        r"data\macsai\04.wav",
        r"data\macsai\05.wav",
    ]

    synthesize_tts(
        text=demo_text,
        speaker_wav=demo_speaker,
        instruction="calm, thoughtful narration with natural pauses",
        language="hu",

        # --- beszéd folytonosság ---
        continuous=True,
        max_chars=224,
        xfade_ms=25.0,
        fade_ms=8.0,

        # --- őrszavak és vágás KIKAPCSOLVA ---
        head_guard_text="",      # nincs őrszó az elején
        head_cut_ms=0,           # nincs vágás az elejéről
        tail_guard_text="",      # nincs őrszó a végén
        tail_cut_ms=0,           # nincs vágás a végéről

        # --- extra szünet az elejére (pausz) ---
        preroll_silence_ms=250,  # 0.25 másodperc csend

        # --- opcionális echo ---
        echo=True,
        echo_wet=0.20,
        echo_taps=((0.08, 0.18), (0.16, 0.12)),
    )

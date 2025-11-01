import torch
import warnings

# Fix for PyTorch 2.6+ compatibility
# This tells PyTorch to trust the TTS model classes
torch.serialization.add_safe_globals([
    "TTS.tts.configs.xtts_config.XttsConfig",
])

# Alternative approach: temporarily disable weights_only for this session
import torch._C as _C_
_C_._set_default_load_endianness('native')
torch.load = lambda *args, **kwargs: torch.load(*args, **{**kwargs, 'weights_only': False})

from TTS.api import TTS

# Suppress the deprecation warning from jieba
warnings.filterwarnings("ignore", category=UserWarning, module="jieba")

# Magyarul is tudó többnyelvű modell betöltése
try:
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
    print("TTS model loaded successfully!")

    # Szöveg magyarul
    text = "Szia! Ez egy magyar nyelvű szöveg, amit most hanggá alakítok."

    # Hangfájl generálása
    tts.tts_to_file(
        text=text,
        file_path="magyar_tts.wav",
        language="hu"  # magyar nyelv megadása
    )

    print("Audio file generated successfully: magyar_tts.wav")

except Exception as e:
    print(f"Error occurred: {e}")
    print("\nIf the error persists, try downgrading PyTorch:")
    print("pip install torch==2.5.1")
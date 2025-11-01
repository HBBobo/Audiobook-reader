import torch
import warnings

# Fix for PyTorch 2.6+ - override torch.load to use weights_only=False
original_load = torch.load
torch.load = lambda *args, **kwargs: original_load(*args, **{**kwargs, 'weights_only': False} if 'weights_only' not in kwargs else kwargs)

# Suppress the jieba warning
warnings.filterwarnings("ignore", category=UserWarning, module="jieba")

from TTS.api import TTS

# Magyarul is tudó többnyelvű modell betöltése
tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")

# Szöveg magyarul
text = "Szia! Ez egy magyar nyelvű szöveg, amit most hanggá alakítok."

# Hangfájl generálása
# XTTS v2 requires a speaker voice reference
tts.tts_to_file(
    text=text,
    file_path="magyar_tts.wav",
    language="hu",  # magyar nyelv megadása
    speaker_wav="D:/Programozas/AI/AI-API/TTS/tts/speaker.wav"  # Add your reference voice file here
)

print("Audio file generated successfully: magyar_tts.wav")
# TTS Fix Documentation

## Issues Fixed

### 1. PyTorch 2.6+ Compatibility Issue
**Error:** `_pickle.UnpicklingError: Weights only load failed`

**Solution:** Added torch.load override before importing TTS:
```python
import torch
original_load = torch.load
torch.load = lambda *args, **kwargs: original_load(*args, **{**kwargs, 'weights_only': False} if 'weights_only' not in kwargs else kwargs)
```

This fixes the PyTorch 2.6 security change that sets `weights_only=True` by default.

### 2. XTTS v2 Speaker Requirement
**Error:** `ValueError: Model is multi-speaker but no speaker is provided`

**Solution:** Added `speaker_wav` parameter to `tts_to_file()`:
```python
tts.tts_to_file(
    text=text,
    file_path="magyar_tts.wav",
    language="hu",
    speaker_wav="speaker.wav"  # Reference voice file
)
```

## How to Use

### Step 1: Create a Speaker Reference File
You need a WAV file with 6-10 seconds of clear speech from the voice you want to clone. This can be:
- Your own voice recording
- Any voice you want the TTS to mimic
- Download a sample from the internet

Save it as `speaker.wav` in the same directory as the script.

### Step 2: Run the Script
```bash
env\Scripts\python.exe tts_main.py
```

## Alternative: Use a Different Model
If you don't want to provide a speaker reference, use a different model:

```python
# Single speaker model (no speaker_wav needed)
tts = TTS("tts_models/en/ljspeech/tacotron2-DDC")
tts.tts_to_file(text="Hello world", file_path="output.wav")
```

## Notes
- XTTS v2 is a voice cloning model, so it requires a reference voice
- The reference audio should be clean, clear, and 6-10 seconds long
- Supported languages include Hungarian (hu), English (en), Spanish (es), French (fr), and many more

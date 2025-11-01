# Quick Start Guide

Get up and running with Hungarian TTS in 5 minutes!

## Step 1: Activate Environment

```bash
# Windows
env\Scripts\activate

# Linux/Mac
source env/bin/activate
```

## Step 2: Install Dependencies (if needed)

```bash
pip install -r requirements.txt
```

## Step 3: Run Your First Example

### Simple Test

```bash
python examples\example_simple.py
```

This will generate `output/simple_example.wav` with a short test message.

### Advanced Example (Longer Text)

```bash
python examples\example_macsai.py
```

This uses 5 reference audio files and generates `output/macsai_example.wav`.

## Step 4: Create Your Own Script

Create a new file `my_tts.py`:

```python
from src.xtts_synthesizer import synthesize_tts

# Your text
text = "Helló! Ez az én első szintetizált magyar hangom."

# Generate
synthesize_tts(
    text=text,
    speaker_wav=r"data\macsai\01.wav",
    out=r"output\my_voice.wav",
    language="hu"
)

print("Done! Check output/my_voice.wav")
```

Run it:

```bash
python my_tts.py
```

## Next Steps

- Read the full [README.md](README.md) for advanced options
- Try different speaker references from `data/`
- Experiment with the parameters in the examples
- Add your own voice samples to `data/`

## Tips

1. **Better voice quality:** Use multiple reference files (3-5 recommended)
2. **Longer text:** Adjust `max_chars` parameter for optimal chunking
3. **Natural pauses:** Use smaller chunks (150-250 chars)
4. **Clean audio:** Use the guard words feature to prevent cutoffs

## Troubleshooting

**Model not downloading?**
- Check internet connection
- Model downloads to: `C:\Users\[YourUser]\AppData\Local\tts\`

**Poor audio quality?**
- Use better reference audio (clear, 6-10 seconds)
- Try multiple reference files
- Adjust crossfade settings

**Too slow?**
- Reduce `max_chars` for smaller chunks
- Use GPU if available (automatic)

---

Happy synthesizing! 🎙️

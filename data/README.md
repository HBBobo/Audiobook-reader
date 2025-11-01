# Data Directory

This directory contains audio reference files and text files for TTS synthesis.

## Audio References

### Macsai Voice Samples
- **Location:** `macsai/01.wav` through `05.wav`
- **Purpose:** High-quality Hungarian voice cloning reference
- **Usage:** Used in `example_macsai.py` and `run_example.py`
- **Duration:** ~2-3 seconds each
- **Quality:** Clear, professional narration

### Other Voice Samples
- `orbanviktor_v2.wav` - Alternative voice reference
- `macsai.wav` - Full-length Macsai sample

## Text Files

### demo_text.txt
- **Content:** Excerpt from "Nincsen apám se anyám" by Závada Pál
- **Usage:** Used in `example_macsai.py`
- **Format:** UTF-8 encoded plain text
- **Length:** ~1200 characters

## Adding Your Own Files

### Adding Voice References

1. Place WAV files in this directory or `macsai/` subdirectory
2. Recommended: 6-10 seconds of clear speech
3. Format: WAV, MP3, or other common audio formats
4. Use in scripts:
   ```python
   speaker_wav = r"data\your_voice.wav"
   ```

### Adding Text Files

1. Create a `.txt` file in UTF-8 encoding
2. Use any text editor (Notepad++, VS Code, etc.)
3. Read in your script:
   ```python
   with open("data/your_text.txt", "r", encoding="utf-8") as f:
       text = f.read()
   ```

### Tips for Voice References

- **Quality:** Clear audio, minimal background noise
- **Length:** 6-10 seconds recommended, can be longer
- **Content:** Natural speech (not singing or whispered)
- **Multiple files:** Use 3-5 samples for better consistency
- **Format:** Any common audio format (WAV preferred)

### Tips for Text Files

- **Encoding:** Always use UTF-8 for Hungarian characters (á, é, í, ó, ő, ú, ű)
- **Structure:** Use paragraphs (double newlines) for natural pauses
- **Length:** Any length (will be automatically chunked)
- **Punctuation:** Use proper punctuation for natural prosody

## File Organization

```
data/
├── macsai/              # Organized voice samples
│   ├── 01.wav
│   ├── 02.wav
│   └── ...
├── demo_text.txt        # Example text
├── your_text.txt        # Your custom texts
└── your_voice.wav       # Your custom voice references
```

## Copyright & Credits

- **Macsai samples:** Macsai Pál
- **Demo text:** "Nincsen apám se anyám" by Závada Pál

Always obtain permission before cloning someone's voice and respect copyright for text content.

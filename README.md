# Hungarian TTS with XTTS v2

Advanced Hungarian Text-to-Speech synthesis using Coqui's XTTS v2 model with voice cloning capabilities.

## Features

- **High-quality Hungarian TTS** using XTTS v2 multi-lingual model
- **Voice cloning** from reference audio samples
- **Smart text chunking** with crossfade for natural-sounding long-form content
- **Customizable audio processing** (fade, echo, normalization)
- **PyTorch 2.6+ compatible** with automatic fixes
- **Multi-speaker support** for better voice cloning accuracy

## Project Structure

```
tts/
├── src/                          # Source code
│   └── xtts_synthesizer.py      # Main TTS library
├── examples/                     # Example scripts
│   ├── example_simple.py        # Quick start example
│   └── example_macsai.py        # Advanced example with Macsai voice
├── data/                         # Audio data and text files
│   ├── macsai/                  # Macsai voice samples (01-05.wav)
│   ├── demo_text.txt            # Sample text for examples
│   ├── orbanviktor_v2.wav       # Other voice samples
│   └── ...
├── output/                       # Generated audio files
├── env/                          # Python virtual environment
├── requirements.txt              # Dependencies
└── README.md                     # This file
```

## Installation

### 1. Python Environment

Ensure you have Python 3.9+ installed. This project uses a virtual environment:

```bash
# Activate the environment (Windows)
env\Scripts\activate
```

### 2. Dependencies

Install required packages:

```bash
pip install TTS torch torchaudio soundfile numpy tqdm
```

Or use the requirements file:

```bash
pip install -r requirements.txt
```

## Quick Start

### Simple Example

Create a basic Hungarian TTS output:

```python
from src.xtts_synthesizer import synthesize_tts

synthesize_tts(
    text="Szia! Ez egy magyar nyelvű szöveg.",
    speaker_wav=r"data\macsai\01.wav",
    out=r"output\test.wav",
    language="hu"
)
```

Run the simple example:

```bash
python examples\example_simple.py
```

### Advanced Example

For longer text with optimized settings:

```bash
python examples\example_macsai.py
```

This uses 5 reference audio files for better voice quality.

## Usage

### Basic Synthesis

```python
from src.xtts_synthesizer import synthesize_tts

synthesize_tts(
    text="Your Hungarian text here",
    speaker_wav="path/to/speaker.wav",  # Or list of paths
    out="output/result.wav",
    language="hu"
)
```

### Advanced Options

```python
synthesize_tts(
    text=long_text,
    speaker_wav=["ref1.wav", "ref2.wav", "ref3.wav"],  # Multiple references
    out="output/result.wav",

    # Style instruction (optional)
    instruction="calm, thoughtful narration with natural pauses",

    # Language
    language="hu",

    # Chunking and continuity
    max_chars=224,              # Chunk size
    continuous=True,            # Enable crossfade
    xfade_ms=25.0,             # Crossfade duration (ms)
    fade_ms=8.0,               # End fade (ms)

    # Guard words (to prevent model cutting off text)
    head_guard_text=" igen,",   # Text added before chunk
    head_cut_ms=300,            # Cut from start (ms)
    tail_guard_text=" igen.",   # Text added after chunk
    tail_cut_ms=320,            # Cut from end (ms)

    # Extra silence
    preroll_silence_ms=250,     # Silence at start

    # Optional echo effect
    echo=True,
    echo_wet=0.20,
    echo_taps=((0.08, 0.18), (0.16, 0.12)),
)
```

## Audio Specifications

- **Sample Rate:** 24,000 Hz (24 kHz)
- **Bit Depth:** 16-bit PCM
- **Format:** WAV
- **Channels:** Mono

## Speaker Reference Files

### Requirements for Voice Cloning

- **Duration:** 6-10 seconds of clear speech (recommended)
- **Quality:** Clean audio, minimal background noise
- **Format:** WAV, MP3, or other common audio formats
- **Content:** Natural speech, not singing or whispering

### Multiple References

Using multiple reference files (like the Macsai examples) improves:
- Voice consistency
- Prosody accuracy
- Overall naturalness

Example:
```python
speaker_wav = [
    "data/macsai/01.wav",
    "data/macsai/02.wav",
    "data/macsai/03.wav",
    "data/macsai/04.wav",
    "data/macsai/05.wav",
]
```

## Technical Details

### Compatibility Fixes

The code includes automatic fixes for:

1. **PyTorch 2.6+ weights_only issue**
   - Overrides `torch.load` to handle security changes

2. **torchaudio FFmpeg/torchcodec issues**
   - Patches `torchaudio.load` to use soundfile backend

### Text Processing

- **Smart chunking** by paragraphs and sentences
- **Maximum chunk size** configurable (default 900 chars)
- **Guard words** to prevent text truncation by model
- **Crossfade joining** for seamless audio

### Audio Processing

- **Fade out** to prevent clicks
- **Crossfade** between chunks for continuity
- **Normalization** to prevent clipping
- **Optional echo** for spatial effect

## Troubleshooting

### Model Download

First run will download the XTTS v2 model (~425 MB):
```
Downloading model to C:\Users\[User]\AppData\Local\tts\...
```

### Common Issues

**Import Error:**
```
ModuleNotFoundError: No module named 'TTS'
```
Solution: Activate virtual environment and install TTS:
```bash
env\Scripts\activate
pip install TTS
```

**FFmpeg Error:**
```
RuntimeError: Could not load libtorchcodec
```
Solution: The code automatically patches this - no action needed.

**Out of Memory:**
Reduce `max_chars` to process smaller chunks:
```python
max_chars=150  # Smaller chunks
```

## Examples Included

### 1. Simple Example (`examples/example_simple.py`)
- Basic usage
- Single reference file
- Minimal configuration
- Quick test

### 2. Macsai Example (`examples/example_macsai.py`)
- Advanced configuration
- Multiple reference files
- Long-form content
- Production-quality settings

## Performance

- **Processing time:** ~10-15 seconds per chunk (depends on hardware)
- **Real-time factor:** ~2x (2 seconds processing for 1 second audio)
- **GPU acceleration:** Automatic if CUDA available

## Credits

- **TTS Model:** Coqui TTS XTTS v2
- **Voice Samples:** Macsai Pál (data/macsai/)
- **Text Sample:** "Nincsen apám se anyám" by Závada Pál

## License

This project is for educational and personal use. The XTTS v2 model is licensed under CC BY-NC-ND 4.0.

Check: https://creativecommons.org/licenses/by-nc-nd/4.0/

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review example scripts
3. Consult TTS documentation: https://github.com/coqui-ai/TTS

---

**Note:** Always respect voice rights and obtain permission before cloning someone's voice.

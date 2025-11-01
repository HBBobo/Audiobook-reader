"""
Example: Hungarian TTS using Macsai voice samples
Uses 5 reference audio files for better voice cloning
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from xtts_synthesizer import synthesize_tts

# Text file path (from "Nincsen apám se anyám" by Závada Pál)
text_file = Path(__file__).parent.parent / "data" / "input_text.txt"

# Read text from file
print(f"Reading text from: {text_file}")
with open(text_file, "r", encoding="utf-8") as f:
    demo_text = f.read().strip()

# Multiple speaker reference files for better voice cloning
speaker_files = [
    r"data\macsai\01.wav",
    r"data\macsai\02.wav",
    r"data\macsai\03.wav",
    r"data\macsai\04.wav",
    r"data\macsai\05.wav",
]

# Output file
output_file = r"output\macsai_example.wav"

print("=" * 60)
print("XTTS v2 Hungarian TTS Example - Macsai Voice")
print("=" * 60)
print(f"\nText: {len(demo_text)} characters from {text_file.name}")
print(f"Using {len(speaker_files)} reference files for voice cloning")
print(f"Output: {output_file}\n")

# Synthesize with optimized settings
synthesize_tts(
    text=demo_text,
    speaker_wav=speaker_files,
    out=output_file,
    instruction="calm, thoughtful narration with natural pauses",
    language="hu",

    # Speech continuity settings
    continuous=True,         # Enable crossfade between chunks
    max_chars=224,           # Chunk size (smaller = more natural pauses)
    xfade_ms=25.0,           # Crossfade duration
    fade_ms=8.0,             # Fade out at chunk end

    # Guard words and trimming (DISABLED for this example)
    head_guard_text="",      # No guard word at start
    head_cut_ms=0,           # No trimming from start
    tail_guard_text="",      # No guard word at end
    tail_cut_ms=0,           # No trimming from end

    # Extra silence at the beginning
    preroll_silence_ms=250,  # 0.25 second silence at start

    # Optional echo effect
    echo=False,              # Disabled for clean output
    echo_wet=0.20,
    echo_taps=((0.08, 0.18), (0.16, 0.12)),
)

print("\n" + "=" * 60)
print("Generation complete!")
print("=" * 60)

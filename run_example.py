"""
Quick Demo Runner - Run this file directly to test the TTS system

This script demonstrates the Hungarian TTS system using Macsai voice samples.
It's a standalone example you can run from the project root.
"""

from src.xtts_synthesizer import synthesize_tts

print("=" * 70)
print("Hungarian TTS Demo - Macsai Voice")
print("=" * 70)
print()

# Short demo text
demo_text = """
Szombat hajnalban, amikor mentem ki a reptérre, még nem szállt fel a köd.
Szabad András vagyok, ötvenkét éves, fotográfus.
Elöljáróban annyit még tisztáznom kell, hogy nem hiszek Istenben.
"""

# Voice references (using all 5 Macsai samples)
speaker_files = [
    r"data\macsai\01.wav",
    r"data\macsai\02.wav",
    r"data\macsai\03.wav",
    r"data\macsai\04.wav",
    r"data\macsai\05.wav",
]

output_file = r"output\demo_output.wav"

print(f"Input text: {len(demo_text)} characters")
print(f"Voice references: {len(speaker_files)} files")
print(f"Output: {output_file}")
print()
print("Generating speech... (this may take 30-60 seconds)")
print("-" * 70)

# Generate with clean settings (no guards, no echo)
synthesize_tts(
    text=demo_text,
    speaker_wav=speaker_files,
    out=output_file,
    instruction="calm narration with natural pauses",
    language="hu",

    # Clean output settings
    continuous=True,
    max_chars=250,
    xfade_ms=25.0,
    fade_ms=8.0,

    # No guards (clean edges)
    head_guard_text="",
    head_cut_ms=0,
    tail_guard_text="",
    tail_cut_ms=0,

    # Small silence at start
    preroll_silence_ms=200,

    # No echo
    echo=False,
)

print()
print("=" * 70)
print(f"✅ Success! Audio saved to: {output_file}")
print("=" * 70)
print()
print("Next steps:")
print("  1. Listen to the generated audio")
print("  2. Try examples/example_simple.py for basic usage")
print("  3. Try examples/example_macsai.py for advanced features")
print("  4. Read README.md for full documentation")

"""
Simple example: Quick Hungarian TTS with minimal configuration
Perfect for getting started quickly
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from xtts_synthesizer import synthesize_tts

# Your text to synthesize
text = "Szia! Ez egy egyszerű példa a magyar nyelvű szöveg szintetizálására. A hang természetes és érthető."

# Speaker reference (you can use single file or multiple)
speaker_wav = r"data\macsai\01.wav"

# Generate speech with default settings
print("Generating speech...")
synthesize_tts(
    text=text,
    speaker_wav=speaker_wav,
    out=r"output\simple_example.wav",
    language="hu",
)

print("Done! Check output/simple_example.wav")

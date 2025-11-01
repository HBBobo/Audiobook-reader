# Technical Documentation

## Architecture Overview

### XTTS v2 Model

The system uses Coqui's XTTS v2 (Cross-lingual TTS) model:
- **Type:** Neural TTS with voice cloning
- **Architecture:** Transformer-based with speaker encoder
- **Languages:** 17+ languages including Hungarian
- **Size:** ~425 MB
- **Inference:** GPU accelerated (optional)

### Pipeline Flow

```
Text Input
    ↓
Text Chunking (paragraph/sentence aware)
    ↓
Style Priming (optional, discarded)
    ↓
Per-Chunk Processing:
    - Add guard words (optional)
    - TTS synthesis
    - Trim head/tail (optional)
    - Add preroll silence
    - Fade out
    ↓
Chunk Assembly (crossfade join)
    ↓
Normalization
    ↓
Optional Echo Processing
    ↓
WAV Output (16-bit PCM, 24kHz)
```

## Component Details

### 1. Text Chunking (`split_into_chunks`)

**Purpose:** Break long text into manageable chunks while preserving structure.

**Algorithm:**
1. Split by double newlines (paragraphs)
2. Within paragraphs, split by sentence boundaries (`.!?…`)
3. If sentence > max_chars, split by words
4. Accumulate sentences until max_chars reached

**Parameters:**
- `max_chars` (default 900): Maximum characters per chunk

**Benefits:**
- Preserves paragraph structure
- Avoids mid-sentence breaks
- Handles very long sentences gracefully

### 2. Style Priming

**Purpose:** Influence the model's prosody without recording the priming text.

**How it works:**
1. Send instruction text like `[Style: calm, thoughtful]` to model
2. Model adjusts internal state for subsequent generations
3. Priming output is discarded

**Usage:**
```python
instruction="calm, thoughtful narration with natural pauses"
```

**Effectiveness:** Experimental; results vary by model and language.

### 3. Guard Words

**Purpose:** Prevent model from truncating beginning/end of chunks.

**Problem:**
- XTTS v2 sometimes "swallows" first/last words of input
- Particularly with certain phonemes or short inputs

**Solution:**
1. Add guard text before chunk: `head_guard_text`
2. Add guard text after chunk: `tail_guard_text`
3. After generation, trim fixed duration from start/end
4. Guard text is sacrificed, actual content preserved

**Example:**
```python
head_guard_text=" igen,"    # Added before
head_cut_ms=300             # Cut 300ms from start
tail_guard_text=" igen."    # Added after
tail_cut_ms=320             # Cut 320ms from end
```

**Tuning:**
- Adjust cut_ms based on guard text duration
- Use simple, clear words in your target language
- Test with your specific voice samples

### 4. Crossfade Joining

**Purpose:** Seamless audio assembly without clicks or discontinuities.

**Algorithm:**
1. Overlap last N samples of chunk A with first N of chunk B
2. Apply fade-out envelope to A overlap region
3. Apply fade-in envelope to B overlap region
4. Sum the overlapping regions

**Implementation:**
```python
fo = np.linspace(1.0, 0.0, nfade)  # Fade out
fi = np.linspace(0.0, 1.0, nfade)  # Fade in
overlap = chunk_a_end * fo + chunk_b_start * fi
```

**Parameters:**
- `xfade_ms` (default 25.0): Crossfade duration in milliseconds

**Benefits:**
- Eliminates clicks between chunks
- Smooth transitions
- Maintains perceived continuity

### 5. Audio Normalization

**Purpose:** Maximize volume without clipping.

**Algorithm:**
1. Find peak absolute value in audio
2. Scale audio so peak = 0.97 (-0.26 dB)
3. Small headroom prevents clipping in lossy formats

**Implementation:**
```python
peak = max(abs(audio))
audio = 0.97 * audio / peak
```

### 6. Echo Effect

**Purpose:** Add spatial depth to voice (optional).

**Type:** Multi-tap delay

**Algorithm:**
1. Create delayed copies of audio
2. Scale each copy by gain factor
3. Sum original (dry) + delayed (wet) signals
4. Normalize to prevent clipping

**Parameters:**
```python
taps=((0.080, 0.18), (0.160, 0.12))
# (delay_seconds, gain)

wet=0.20   # Echo volume
dry=1.0    # Original volume
```

**Use cases:**
- Audiobook narration
- Dramatic effect
- Spatial presence

## Compatibility Fixes

### PyTorch 2.6+ weights_only

**Issue:**
PyTorch 2.6 changed default for `torch.load(weights_only=...)` from `False` to `True` for security.

**Problem:**
TTS models use custom classes that aren't allowed by default.

**Solution:**
```python
original_load = torch.load
torch.load = lambda *a, **k: original_load(
    *a,
    **({**k, 'weights_only': False} if 'weights_only' not in k else k)
)
```

**Effect:** Overrides all `torch.load` calls to use `weights_only=False`.

### torchaudio FFmpeg/torchcodec

**Issue:**
torchaudio 2.x tries to use torchcodec backend, which requires FFmpeg DLLs.

**Problem:**
DLLs often missing or incompatible on Windows.

**Solution:**
Patch `torchaudio.load` to use soundfile directly:

```python
import soundfile as sf

def patched_load(path, *args, **kwargs):
    audio, sr = sf.read(path, dtype='float32')
    if audio.ndim == 1:
        audio = audio[np.newaxis, :]  # Add channel dim
    else:
        audio = audio.T  # Transpose to (channels, samples)
    return torch.from_numpy(audio), sr

torchaudio.load = patched_load
```

**Effect:** Bypasses torchcodec completely.

## Performance Optimization

### GPU Acceleration

- Automatic if CUDA available
- ~3-5x speedup vs CPU
- Check: `torch.cuda.is_available()`

### Chunk Size Tuning

**Smaller chunks (150-250 chars):**
- Pros: More natural pauses, better prosody
- Cons: Slower generation, more transitions

**Larger chunks (500-1000 chars):**
- Pros: Faster generation, fewer transitions
- Cons: Less natural pauses, risk of monotone

**Recommended:** 200-300 for natural speech, 500-900 for fast generation.

### Memory Usage

- Model: ~2 GB GPU memory or ~4 GB RAM
- Processing: ~500 MB per chunk
- Cache: ~425 MB disk for model

### Batch Processing

Currently processes chunks sequentially. Future optimization:
- Parallel chunk generation
- Async audio assembly

## Audio Format Details

### Output Specifications

- **Format:** WAV (RIFF)
- **Encoding:** PCM signed 16-bit little-endian
- **Sample rate:** 24,000 Hz
- **Channels:** 1 (mono)
- **Bit rate:** 384 kbps

### Internal Processing

- **Format:** NumPy float32
- **Range:** -1.0 to +1.0
- **Precision:** 32-bit floating point

### Why 24 kHz?

- Nyquist frequency: 12 kHz (covers human speech spectrum)
- Optimal for speech (not music)
- Balance between quality and file size
- Standard for TTS/voice assistants

## Known Limitations

1. **Language mixing:** One language per synthesis call
2. **Prosody control:** Limited control over emphasis/emotion
3. **Long-form consistency:** Voice may drift slightly in very long texts
4. **Real-time:** Not suitable for live/interactive applications (2x real-time)
5. **Voice range:** Works best with clear, neutral speech samples

## Future Improvements

- [ ] Streaming synthesis (chunk-by-chunk output)
- [ ] Better prosody control (SSML support?)
- [ ] Voice consistency across very long texts
- [ ] Parallel chunk processing
- [ ] Web API/microservice mode
- [ ] Real-time optimization

## References

- [Coqui TTS GitHub](https://github.com/coqui-ai/TTS)
- [XTTS v2 Paper](https://arxiv.org/abs/2308.16127)
- [PyTorch Audio](https://pytorch.org/audio/)
- [SoundFile Library](https://pysoundfile.readthedocs.io/)

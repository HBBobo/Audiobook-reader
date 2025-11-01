import numpy as np
import soundfile as sf

def add_echo(
    x: np.ndarray,
    sr: int,
    taps=((0.080, 0.18), (0.160, 0.12)),  # (delay_sec, decay) pairs
    wet=0.18,                              # how loud the echoes are in the mix
    dry=1.0                                # original level
):
    """
    Simple multi-tap echo for mono or stereo.
    """
    if x.ndim == 1:
        x = x[:, None]  # to (samples, channels)

    y = x.astype(np.float32).copy()
    n = x.shape[0]

    # make a buffer long enough to hold the longest delay
    max_delay = int(max(d for d, _ in taps) * sr)
    out = np.zeros((n + max_delay, x.shape[1]), dtype=np.float32)
    out[:n] += dry * x

    for delay_sec, gain in taps:
        d = int(delay_sec * sr)
        # place the echo, scaled by wet and per-tap gain
        out[d:d + n] += wet * gain * x

    # simple anti-clip headroom
    peak = np.max(np.abs(out)) + 1e-9
    if peak > 1.0:
        out /= peak * 1.02

    return out

inp, sr = sf.read("magyar_tts.wav", dtype="float32", always_2d=False)

# try a natural, small-room feel for speech:
# short delays, low wet, low decay (keeps intelligibility)
echoed = add_echo(
    inp, sr,
    taps=((0.080, 0.18), (0.160, 0.12)),  # 80ms & 160ms
    wet=0.20,
    dry=1.0
)

sf.write("magyar_tts_echo_test.wav", echoed, sr, subtype="PCM_16")
print("Wrote magyar_tts_echo_test.wav")

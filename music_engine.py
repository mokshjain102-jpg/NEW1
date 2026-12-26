"""Procedural instrumental music generator (WAV)."""
from __future__ import annotations
import io
import math
import wave
import numpy as np

SCALES = {
    "Calm": [0, 2, 4, 7, 9],
    "Happy": [0, 2, 4, 7, 9],
    "Sad": [0, 3, 5, 7, 10],
    "Energetic": [0, 2, 4, 7, 9, 11],
}
PROGRESSIONS = {
    "Calm": [0, 4, 5, 3],
    "Happy": [0, 5, 3, 4],
    "Sad": [0, 5, 3, 4],
    "Energetic": [0, 3, 4, 0],
}

def midi_to_hz(note: int) -> float:
    return 440.0 * (2.0 ** ((note - 69) / 12.0))

def _envelope(length: int, sample_rate: int, attack: float = 0.02, release: float = 0.12) -> np.ndarray:
    env = np.ones(length, dtype=np.float32)
    attack_n = min(length, int(sample_rate * attack))
    release_n = min(length, int(sample_rate * release))
    if attack_n:
        env[:attack_n] = np.linspace(0.0, 1.0, attack_n, endpoint=False)
    if release_n:
        env[-release_n:] = np.linspace(1.0, 0.0, release_n, endpoint=True)
    return env

def _tone(freq: float, duration: float, sample_rate: int, kind: str = "sine") -> np.ndarray:
    # Round rather than truncate to avoid floating-point off-by-one sample lengths.
    count = max(1, int(round(duration * sample_rate)))
    t = np.arange(count, dtype=np.float32) / sample_rate
    if kind == "triangle":
        phase = (freq * t) % 1.0
        signal = 2.0 * np.abs(2.0 * phase - 1.0) - 1.0
    elif kind == "soft":
        signal = np.sin(2 * np.pi * freq * t) + 0.22 * np.sin(4 * np.pi * freq * t)
        signal /= 1.22
    else:
        signal = np.sin(2 * np.pi * freq * t)
    return signal.astype(np.float32) * _envelope(count, sample_rate)

def generate_track(mood: str = "Calm", bpm: int = 100, duration_seconds: int = 20,
                   seed: int = 7, sample_rate: int = 22050) -> bytes:
    """Create a deterministic stereo WAV composition and return its bytes."""
    if mood not in SCALES:
        raise ValueError(f"Unsupported mood: {mood}")
    if not 50 <= bpm <= 180:
        raise ValueError("BPM must be between 50 and 180.")
    if not 5 <= duration_seconds <= 60:
        raise ValueError("Duration must be between 5 and 60 seconds.")

    rng = np.random.default_rng(seed)
    total = int(duration_seconds * sample_rate)
    mix = np.zeros(total, dtype=np.float32)
    beat = 60.0 / bpm
    bar = beat * 4
    scale = SCALES[mood]
    progression = PROGRESSIONS[mood]
    root = 60 if mood != "Sad" else 57
    chord_kind = "soft" if mood in ("Calm", "Sad") else "triangle"

    for bar_index, start_time in enumerate(np.arange(0, duration_seconds, bar)):
        degree = progression[bar_index % len(progression)]
        chord_root = root + scale[degree % len(scale)]
        chord_notes = [chord_root, chord_root + (3 if mood == "Sad" else 4), chord_root + 7]
        start = int(start_time * sample_rate)
        end = min(total, int((start_time + bar) * sample_rate))
        length = end - start
        if length <= 0:
            continue
        pad = np.zeros(length, dtype=np.float32)
        for note in chord_notes:
            tone = _tone(midi_to_hz(note - 12), length / sample_rate, sample_rate, chord_kind)
            # Defensive padding/truncation guarantees matching array shapes.
            if tone.size < length:
                tone = np.pad(tone, (0, length - tone.size))
            pad += tone[:length] / len(chord_notes)
        mix[start:end] += 0.20 * pad

    beat_count = int(math.ceil(duration_seconds / beat))
    for beat_index in range(beat_count):
        start = int(beat_index * beat * sample_rate)
        length = min(int(beat * sample_rate * 0.82), total - start)
        if length <= 0:
            break
        degree = progression[(beat_index // 4) % len(progression)]
        note = root - 12 + scale[degree % len(scale)]
        tone = _tone(midi_to_hz(note), length / sample_rate, sample_rate)
        mix[start:start + length] += 0.22 * tone[:length]

    step = beat / (2 if mood in ("Happy", "Energetic") else 1)
    note_count = int(math.ceil(duration_seconds / step))
    for note_index in range(note_count):
        start = int(note_index * step * sample_rate)
        length = min(int(step * rng.uniform(0.62, 0.92) * sample_rate), total - start)
        if length <= 0:
            break
        note = root + int(rng.choice(scale)) + int(rng.choice([0, 12, 12, 24]))
        velocity = 0.16 if mood in ("Calm", "Sad") else 0.20
        tone = _tone(midi_to_hz(note), length / sample_rate, sample_rate, "triangle")
        mix[start:start + length] += velocity * tone[:length]

    fade_n = min(total, int(sample_rate * 0.5))
    if fade_n:
        mix[:fade_n] *= np.linspace(0.0, 1.0, fade_n, dtype=np.float32)
        mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    peak = float(np.max(np.abs(mix))) if total else 0.0
    if peak > 0:
        mix = mix / peak * 0.88
    stereo = np.column_stack((mix, mix)).astype(np.float32)
    pcm = (stereo * 32767).astype("<i2").tobytes()
    output = io.BytesIO()
    with wave.open(output, "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm)
    return output.getvalue()

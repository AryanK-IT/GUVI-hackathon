import base64
import io
from typing import Tuple

import librosa
import numpy as np


TARGET_SAMPLE_RATE = 16_000


class AudioDecodingError(Exception):
    """Raised when we cannot decode the incoming audio."""


def decode_base64_audio(audio_base64: str) -> bytes:
    """Decode a base64 string into raw audio bytes."""
    try:
        return base64.b64decode(audio_base64, validate=True)
    except Exception as exc:  # pragma: no cover - defensive
        raise AudioDecodingError("Invalid base64 audio payload") from exc


def load_audio_from_bytes(data: bytes, sample_rate: int = TARGET_SAMPLE_RATE) -> Tuple[np.ndarray, int]:
    """
    Load audio from bytes using librosa.

    Returns:
        audio: mono float32 numpy array in range [-1, 1]
        sr: sample rate
    """
    try:
        audio, sr = librosa.load(io.BytesIO(data), sr=sample_rate, mono=True)
    except Exception as exc:  # pragma: no cover - defensive
        raise AudioDecodingError("Could not read audio data. Make sure it is a valid MP3/WAV file.") from exc
    return audio, sr


def normalize_audio(audio: np.ndarray) -> np.ndarray:
    """Normalize audio to have max abs of 1.0."""
    if audio.size == 0:
        raise AudioDecodingError("Empty audio payload")
    peak = float(np.max(np.abs(audio)))
    if peak == 0:
        return audio
    return audio / peak


def preprocess_audio(audio_base64: str) -> Tuple[np.ndarray, int]:
    """
    Full preprocessing pipeline:
    - base64 decode
    - load & resample to TARGET_SAMPLE_RATE
    - normalize
    """
    raw_bytes = decode_base64_audio(audio_base64)
    audio, sr = load_audio_from_bytes(raw_bytes, sample_rate=TARGET_SAMPLE_RATE)
    audio = librosa.util.fix_length(audio, size=max(len(audio), TARGET_SAMPLE_RATE // 2))
    audio = normalize_audio(audio)
    return audio, sr


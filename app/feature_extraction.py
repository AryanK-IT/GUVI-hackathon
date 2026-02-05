from typing import Dict

import librosa
import numpy as np


def extract_features(audio: np.ndarray, sample_rate: int) -> Dict[str, float]:
    """
    Extract a compact set of features suitable for a lightweight model.

    Features:
    - mean / std of MFCCs
    - mean zero-crossing rate
    - mean spectral flatness
    """
    # MFCCs
    mfcc = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
    mfcc_mean = mfcc.mean(axis=1)
    mfcc_std = mfcc.std(axis=1)

    # Zero crossing rate
    zcr = librosa.feature.zero_crossing_rate(y=audio)[0]
    zcr_mean = float(np.mean(zcr))

    # Spectral flatness
    flatness = librosa.feature.spectral_flatness(y=audio)[0]
    flatness_mean = float(np.mean(flatness))

    features: Dict[str, float] = {
        "zcr_mean": zcr_mean,
        "flatness_mean": flatness_mean,
    }

    for i, val in enumerate(mfcc_mean):
        features[f"mfcc_mean_{i}"] = float(val)
    for i, val in enumerate(mfcc_std):
        features[f"mfcc_std_{i}"] = float(val)

    return features


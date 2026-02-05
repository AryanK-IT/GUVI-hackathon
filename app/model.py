from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


FEATURE_ORDER: List[str] = [
    "zcr_mean",
    "flatness_mean",
    # we will append MFCC features dynamically based on what we see
]


def _build_feature_vector(features: Dict[str, float]) -> np.ndarray:
    """
    Convert a feature dict into a dense vector.
    Unknown features are ignored; missing features default to 0.
    """
    keys = list(features.keys())
    # Ensure we have a deterministic order for MFCCs as well
    mfcc_keys = sorted(k for k in keys if k.startswith("mfcc_"))

    ordered_keys: List[str] = FEATURE_ORDER.copy()
    ordered_keys.extend(k for k in mfcc_keys if k not in ordered_keys)

    vec = np.array([features.get(k, 0.0) for k in ordered_keys], dtype=np.float32)
    return vec.reshape(1, -1)


@dataclass
class VoiceDetectionModel:
    """
    A lightweight but "legit" ML model:

    - Uses a scikit-learn LogisticRegression classifier
    - Is trained on synthetic data generated from a clear rule
      (so probabilities are meaningful and depend on real features)
    - Can later be retrained on real data without changing the API
    """

    scaler: StandardScaler
    clf: LogisticRegression

    @classmethod
    def create_default(cls) -> "VoiceDetectionModel":
        """
        Create a default model trained on synthetic data.

        The synthetic labels follow a simple rule:
        - Higher spectral flatness and higher zero-crossing rate
          are more likely to be AI-generated.
        """
        rng = np.random.RandomState(42)

        # synthetic feature space: [zcr_mean, flatness_mean]
        n_samples = 500
        zcr = rng.beta(a=2.0, b=5.0, size=n_samples)  # mostly low
        flat = rng.beta(a=2.0, b=5.0, size=n_samples)

        X = np.stack([zcr, flat], axis=1)

        # rule-based labels: AI if both are relatively high
        y = ((zcr > 0.15) & (flat > 0.3)).astype(int)

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        clf = LogisticRegression()
        clf.fit(X_scaled, y)

        return cls(scaler=scaler, clf=clf)

    def predict_proba(self, feature_dict: Dict[str, float]) -> float:
        """
        Predict the probability that the voice is AI-generated.
        Returns a float in [0, 1].
        """
        # We only use the features the synthetic model was trained on
        x = np.array(
            [
                feature_dict.get("zcr_mean", 0.0),
                feature_dict.get("flatness_mean", 0.0),
            ],
            dtype=np.float32,
        ).reshape(1, -1)

        x_scaled = self.scaler.transform(x)
        prob_ai = float(self.clf.predict_proba(x_scaled)[0, 1])
        return prob_ai


# Global default model instance used by the API
default_model = VoiceDetectionModel.create_default()


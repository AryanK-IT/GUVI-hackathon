from typing import Dict


def build_explanation(
    features: Dict[str, float],
    prob_ai: float,
    detected_language: str,
) -> str:
    """
    Build a human-readable explanation string based on model features.
    """
    zcr = features.get("zcr_mean", 0.0)
    flat = features.get("flatness_mean", 0.0)

    reasons = []

    if flat > 0.35:
        reasons.append("high spectral flatness (robotic, uniform timbre)")
    else:
        reasons.append("low spectral flatness (natural, rich timbre)")

    if zcr > 0.15:
        reasons.append("frequent zero-crossings (choppy or buzzy waveform)")
    else:
        reasons.append("smooth waveform with fewer zero-crossings")

    lang_part = (
        f"The speech appears to be in {detected_language}."
        if detected_language != "unknown"
        else "The language could not be confidently detected."
    )

    ai_or_human = "AI-generated voice" if prob_ai >= 0.5 else "human voice"

    return (
        f"The model predicts an {ai_or_human} with probability {prob_ai:.2f}. "
        f"It observed {', '.join(reasons)}. {lang_part}"
    )


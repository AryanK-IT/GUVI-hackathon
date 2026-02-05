from __future__ import annotations

import traceback
from typing import Literal, Optional
from pathlib import Path

import numpy as np
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, constr

from .explainability import build_explanation
from .feature_extraction import extract_features
from .language_detection import normalize_language_code
from .model import default_model
from .preprocessing import AudioDecodingError, preprocess_audio


app = FastAPI(
    title="AI Voice Detection API",
    description="Detect whether an audio clip is AI-generated or human, with explanations.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class VoiceRequest(BaseModel):
    audio_base64: constr(min_length=10) = Field(
        ...,
        description="Base64-encoded MP3/WAV audio.",
        example="AAAAGGZ0eXBNU...",
    )
    language: Optional[str] = Field(
        None,
        description="Optional expected language (e.g. 'tamil', 'en', 'hi').",
    )


class VoiceResponse(BaseModel):
    classification: Literal["AI-Generated", "Human"]
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    explanation: str
    is_ai: bool
    detected_language: str


@app.post("/detect-voice", response_model=VoiceResponse)
async def detect_voice(
    payload: VoiceRequest,
    authorization: Optional[str] = Header(default=None),
) -> VoiceResponse:
    """
    Main endpoint used by the hackathon tester and the web UI.

    - Accepts base64 audio
    - Optionally accepts an Authorization header (not strictly required here)
    """
    # Optional: enforce a simple shared secret if provided via env in the future
    _ = authorization  # kept for hackathon compatibility even if unused

    try:
        audio, sr = preprocess_audio(payload.audio_base64)
    except AudioDecodingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:  # pragma: no cover - defensive
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to decode audio.") from exc

    try:
        features = extract_features(audio, sr)
    except Exception as exc:  # pragma: no cover - defensive
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Failed to extract audio features.") from exc

    try:
        prob_ai = float(np.clip(default_model.predict_proba(features), 0.0, 1.0))
    except Exception as exc:  # pragma: no cover - defensive
        traceback.print_exc()
        raise HTTPException(status_code=500, detail="Model inference failed.") from exc

    detected_language = normalize_language_code(payload.language)
    explanation = build_explanation(features, prob_ai, detected_language)

    is_ai = prob_ai >= 0.5
    classification: Literal["AI-Generated", "Human"] = "AI-Generated" if is_ai else "Human"

    return VoiceResponse(
        classification=classification,
        confidence_score=prob_ai,
        explanation=explanation,
        is_ai=bool(is_ai),
        detected_language=detected_language,
    )


# Serve the static UI from /static and root.
# Resolve the `static/` directory relative to the project root so that it
# works regardless of the current working directory (e.g. on Windows/PowerShell).
BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "static"

app.mount(
    "/static",
    StaticFiles(directory=str(STATIC_DIR), html=True),
    name="static",
)


@app.get("/")
async def root():
    """
    Simple redirect-style root that serves the main UI.
    """
    # FastAPI's StaticFiles will serve index.html at /static automatically
    return {"message": "Open /static/ in a browser to use the web UI."}


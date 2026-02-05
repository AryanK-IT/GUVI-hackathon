## AI Voice Detection API

Detect whether a short voice clip is **AI‑generated** or **human**, with a clean web UI and an explainable, lightweight ML model.

### Project layout

```text
.
├── app/
│   ├── main.py                # FastAPI app & /detect-voice endpoint
│   ├── preprocessing.py       # Base64 decode, audio loading & normalization
│   ├── feature_extraction.py  # MFCC + spectral features
│   ├── model.py               # Scikit‑learn logistic regression model
│   ├── explainability.py      # Human‑readable explanations
│   └── language_detection.py  # Robust language normalization
├── static/
│   └── index.html             # Modern web UI for the API
├── requirements.txt
├── test_api.py                # Simple CLI test client
└── SUMMARY.md                 # High‑level summary that you provided
```

### Quickstart

1. **Create and activate a virtual environment** (recommended).
2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

3. **Run the API**:

```bash
uvicorn app.main:app --reload
```

4. **Open the UI**:

- Visit `http://localhost:8000/static/` in your browser.
- Drop an MP3/WAV file or record from your microphone.

5. **Or test via CLI**:

```bash
python test_api.py path/to/audio.mp3
```

### Deployment

This app is deployed on **Railway**:
- **Live URL**: `https://ai-voice-detection-api-production-0af1.up.railway.app`
- **Web UI**: `https://ai-voice-detection-api-production-0af1.up.railway.app/static/`
- **API Docs**: `https://ai-voice-detection-api-production-0af1.up.railway.app/docs`

The app uses a `Procfile` for Railway deployment, which automatically runs:
```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Model notes

- The current model is a **real ML model** (scikit‑learn `LogisticRegression`) trained on synthetic data that encodes a clear rule:
  - Higher **spectral flatness** and **zero‑crossing rate** → more likely AI‑generated.
- You can later retrain `app/model.py` on real features + labels without changing the API.


import argparse
import base64
from pathlib import Path

import requests


def main():
    parser = argparse.ArgumentParser(
        description="Quick test client for the AI Voice Detection API."
    )
    parser.add_argument(
        "audio_path",
        type=Path,
        help="Path to an audio file (MP3/WAV).",
    )
    parser.add_argument(
        "--url",
        default="http://localhost:8000/detect-voice",
        help="API endpoint URL.",
    )
    parser.add_argument(
        "--language",
        default="",
        help="Optional expected language (e.g. 'tamil', 'en').",
    )
    parser.add_argument(
        "--auth",
        default="",
        help="Optional Authorization header value, e.g. 'Bearer XYZ'.",
    )
    args = parser.parse_args()

    audio_bytes = args.audio_path.read_bytes()
    audio_b64 = base64.b64encode(audio_bytes).decode("ascii")

    payload = {
        "audio_base64": audio_b64,
        "language": args.language or None,
    }

    headers = {"Content-Type": "application/json"}
    if args.auth:
        headers["Authorization"] = args.auth

    resp = requests.post(args.url, json=payload, headers=headers, timeout=60)
    print(f"Status: {resp.status_code}")
    try:
        print(resp.json())
    except Exception:
        print(resp.text)


if __name__ == "__main__":
    main()


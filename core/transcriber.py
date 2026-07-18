import os
import requests
import whisper
from pathlib import Path
from dotenv import load_dotenv

# Load .env from project root
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)

WHISPER_MODEL = os.getenv("WHISPER_MODEL", "small")

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
SARVAM_MODEL = os.getenv("SARVAM_STT_MODEL", "saaras:v2.5")

print("SARVAM_API_KEY:", SARVAM_API_KEY)
# Update this URL if Sarvam's documentation specifies a newer endpoint.
SARVAM_STT_TRANSLATE_URL = "https://api.sarvam.ai/speech-to-text-translate"

_model = None


def load_model():
    """Load Whisper model only once."""
    global _model

    if _model is None:
        print("Loading Whisper model...")
        _model = whisper.load_model(WHISPER_MODEL)
        print("Whisper model loaded successfully.")

    return _model


def transcribe_chunk_whisper(chunk_path: str, translate: bool = False) -> str:
    """Transcribe one chunk using local Whisper."""
    model = load_model()

    task = "translate" if translate else "transcribe"

    result = model.transcribe(chunk_path, task=task)

    return result["text"]


def transcribe_chunk_sarvam(chunk_path: str) -> str:
    """Transcribe/translate one chunk using Sarvam AI."""

    if not SARVAM_API_KEY:
        raise RuntimeError("SARVAM_API_KEY is not set in .env")

    headers = {
        "api-subscription-key": SARVAM_API_KEY
    }

    with open(chunk_path, "rb") as f:

        files = {
            "file": (
                os.path.basename(chunk_path),
                f,
                "audio/wav"
            )
        }

        data = {
            "model": SARVAM_MODEL,
            "with_diarization": "false"
        }

        response = requests.post(
            SARVAM_STT_TRANSLATE_URL,
            headers=headers,
            files=files,
            data=data,
            timeout=300,
        )

        print("Status Code:", response.status_code)
        print("Response:")
        print(response.text)

        response.raise_for_status()

    json_data = response.json()

    return json_data.get("transcript", "")


def transcribe_chunk(chunk_path: str, language: str = "english") -> str:
    """
    Route one chunk to the appropriate engine.

    english  -> Whisper
    hinglish -> Sarvam
    """

    if language.lower() == "hinglish":
        return transcribe_chunk_sarvam(chunk_path)

    return transcribe_chunk_whisper(chunk_path)


def transcribe_all(chunks: list, language: str = "english") -> str:
    """Transcribe all chunks."""

    full_transcript = ""

    engine = "Sarvam AI" if language.lower() == "hinglish" else "Whisper"

    print(f"Using {engine} for transcription...")

    for i, chunk in enumerate(chunks):
        print(f"Transcribing chunk {i + 1}/{len(chunks)}...")

        text = transcribe_chunk(chunk, language=language)

        full_transcript += text + " "

    print("Transcription completed.")

    return full_transcript.strip()
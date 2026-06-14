import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_URL = "https://api-inference.huggingface.co/models/openai/whisper-large-v3"


def get_whisper_headers():
    token = os.getenv("HF_TOKEN") or os.getenv("huggingface_api_key") or os.getenv("HUGGINGFACE_API_KEY")
    if not token:
        raise RuntimeError(
            "Hugging Face token is not configured. Set HF_TOKEN in your .env file."
        )
    return {"Authorization": f"Bearer {token}"}


def transcribe_audio(audio_path):
    with open(audio_path, "rb") as f:
        data = f.read()

    response = requests.post(
        API_URL,
        headers=get_whisper_headers(),
        data=data,
    )

    result = response.json()

    if isinstance(result, dict) and "text" in result:
        return result["text"]

    return str(result)

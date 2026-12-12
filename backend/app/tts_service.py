
from pathlib import Path

from google import genai


PROJECT_ID = "project-374047f2-975a-45e5-bef"
TTS_MODEL = "gemini-3.8-flash-tts"
DEFAULT_VOICE = "Kore"


# Connect to Google Cloud using Application Default Credentials
client = genai.Client(
    enterprise=True,
    project=PROJECT_ID,
    location="global",
)


def generate_speech(
    text: str,
    output_path: str,
    voice: str = DEFAULT_VOICE,
    style: str = "Warm, friendly, natural Egyptian Arabic customer service voice",
) -> str:

    if not text or not text.strip():
        raise ValueError("Text cannot be empty.")

    response = client.models.generate_content(
        model=TTS_MODEL,
        contents=[{
            "role": "user",
            "parts": [{
                "text": text,
                "speech_metadata": {
                    "style": style
                },
            }],
        }],
        config={
            "response_modalities": ["AUDIO"],
            "speech_config": {
                "language_code": "ar-EG",
                "voice_config": {
                    "voice": voice
                },
            },
        },
    )

    audio_data = response.candidates[0].content.parts[0].inline_data.data

    file_path = Path(output_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_bytes(audio_data)

    return str(file_path.resolve())

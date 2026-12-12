
from pathlib import Path

from app.ai_service import get_ai_client


# OpenAI transcription model
STT_MODEL = "gpt-transcribe"

# Supported audio formats
SUPPORTED_FORMATS = {
    ".mp3",
    ".mp4",
    ".mpeg",
    ".mpga",
    ".m4a",
    ".wav",
    ".webm",
    ".ogg",
    ".flac",
}

MAX_FILE_SIZE = 25 * 1024 * 1024


def transcribe_audio(audio_path: str) -> str:
    """
    Convert an audio recording into Arabic text.

    Args:
        audio_path: Path to the audio file.

    Returns:
        Transcribed text.
    """

    file_path = Path(audio_path)

    # Check that the file exists
    if not file_path.is_file():
        raise FileNotFoundError(
            f"Audio file not found: {file_path}"
        )

    # Check audio format
    if file_path.suffix.lower() not in SUPPORTED_FORMATS:
        raise ValueError("Unsupported audio format")

    # Check file size
    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("Audio file exceeds 25 MB")

    # Get OpenAI client
    client = get_ai_client()

    # Send audio for transcription
    with open(file_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            model=STT_MODEL,
            file=audio_file,
            prompt=(
                "محادثة باللغة العربية باللهجة المصرية "
                "عن خدمة عملاء وبيع الشقق والعقارات."
            ),
        )

    return response.text


if __name__ == "__main__":
    audio_path = Path("../test_audio/egyptian_sample.ogg")

    print("Testing audio file...")

    if not audio_path.is_file():
        print("ERROR: Audio file not found")
    elif audio_path.suffix.lower() not in SUPPORTED_FORMATS:
        print("ERROR: Unsupported audio format")
    elif audio_path.stat().st_size > MAX_FILE_SIZE:
        print("ERROR: Audio file is too large")
    else:
        print("SUCCESS: Audio file is valid")
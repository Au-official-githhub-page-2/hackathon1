# services/stt_service.py

from groq import Groq
from config import GROQ_API_KEY
import tempfile

client = Groq(api_key=GROQ_API_KEY)

def speech_to_text(audio_file):
    """
    Converts uploaded audio file to text using Groq Whisper model
    """

    try:
        # Save audio temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
            tmp.write(audio_file.read())
            tmp_path = tmp.name

        # Open file for Groq
        with open(tmp_path, "rb") as f:
            transcription = client.audio.transcriptions.create(
                file=f,
                model="whisper-large-v3"
            )

        return transcription.text

    except Exception as e:
        return f"STT Error: {str(e)}"
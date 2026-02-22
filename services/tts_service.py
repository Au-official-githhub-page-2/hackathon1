from groq import Groq
from config import GROQ_API_KEY
from gtts import gTTS
import tempfile

client = Groq(api_key=GROQ_API_KEY)


def groq_tts(text):
    response = client.audio.speech.create(
        model="canopylabs/orpheus-v1-english",
        voice="autumn",
        input=text,
        response_format="wav"
    )

    return response.read()


def gtts_tts(text):
    tts = gTTS(text)
    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(tmp.name)
    return tmp.name
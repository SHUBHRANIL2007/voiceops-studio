import os
import base64
import tempfile
from dotenv import load_dotenv
from sarvamai import SarvamAI

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")
if not api_key:
    raise ValueError("SARVAM_API_KEY not found in .env file!")

client = SarvamAI(api_subscription_key=api_key)

# বাংলা, হিন্দি এবং ইংরেজির জন্য স্পিকার ম্যাপিং
SPEAKER_MAP = {
    "bn-IN": "arnab_bn_conversation",
    "hi-IN": "rahul_hi_conversational",
    "en-IN": "aditya",
}


def speech_to_text(audio_path: str, language_code: str = "bn-IN") -> str:
    """Converts audio file to text using Sarvam STT (saaras:v3)"""
    try:
        with open(audio_path, "rb") as f:
            response = client.speech_to_text.transcribe(
                file=f,
                model="saaras:v3",
                language_code=language_code
            )
        return response.transcript or ""
    except Exception as e:
        raise RuntimeError(f"STT Error: {e}")


def text_to_speech(text: str, language_code: str = "bn-IN") -> str | None:
    """Converts text to speech (.wav) using Sarvam TTS (bulbul:v3)"""
    if not text or not text.strip():
        return None
    try:
        short_text = text.strip()[:450]
        speaker = SPEAKER_MAP.get(language_code, "arnab_bn_conversation")
        response = client.text_to_speech.convert(
            text=short_text,
            language_code=language_code,
            speaker=speaker,
            model="bulbul:v3"
        )
        audio_b64 = response.audios[0]
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        tmp.write(base64.b64decode(audio_b64))
        tmp.close()
        return tmp.name
    except Exception as e:
        print(f"TTS Warning: {e}")
        return None


def ask_llm(system_prompt: str, user_prompt: str) -> str:
    """Calls Sarvam LLM (sarvam-105b-conversations)"""
    response = client.chat.completions(
        model="sarvam-105b-conversations",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        max_tokens=4096,
        temperature=0
    )
    msg = response.choices[0].message
    content = getattr(msg, "content", None)
    if content and content.strip():
        return content
    return getattr(msg, "reasoning_content", "") or ""
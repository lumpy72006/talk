import os
import io
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from openai import OpenAI
from pydantic import BaseModel


router = APIRouter()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# Best OpenAI voice per language
VOICES = {
    "Japanese":   "nova",
    "Spanish":    "nova",
    "French":     "nova",
    "Mandarin":   "nova",
    "German":     "nova",
    "Korean":     "nova",
    "English":    "nova",
}


class SpeakRequest(BaseModel):
    text: str
    language: str
    speed: float = 1.0


@router.post("/")
async def speak(request: SpeakRequest):
    voice = VOICES.get(request.language, "alloy")

    try:
        response = client.audio.speech.create(
        model="tts-1",
        voice=voice,
        input=request.text,
        speed=request.speed,
        response_format="mp3",
        )
        return StreamingResponse(
            io.BytesIO(response.content),
            media_type="audio/mpeg",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

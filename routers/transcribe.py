import os
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from groq import Groq

router = APIRouter()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

@router.post("/")
async def transcribe_audio(
        audio: UploadFile = File(...),
        language: str = Form(default=""),
):
    audio_bytes = await audio.read()

    if len(audio_bytes) < 1000:
        return {"transcript": "", "detected_language": None}   # probably silence, skip the API call

    try:
        response = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=(audio.filename or "audio.webm", audio_bytes, audio.content_type),
            language=language if language else None,
            response_format="verbose_json",
        )
        return {
            "transcript": response.text.strip(),
            "detected_language": response.language,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

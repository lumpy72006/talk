import os
import json
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from groq import Groq
from prompts.system import build_system_prompt


router = APIRouter()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

class Message(BaseModel):
    role: str     # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    language: str
    history: list[Message]
    user_message: str

class ChatResponse(BaseModel):
    reply: str        # clean reply — goes to TTS
    translation: str
    feedback: str | None
    level: str
    full_response: str  # raw — append this to history on the frontend


RESPONSE_TOOL = {
    "type": "function",
    "function": {
        "name": "format_language_response",
        "description": "Format the conversational reply and analyze the user's language level.",
        "parameters": {
            "type": "object",
            "properties": {
                "reply": {
                    "type": "string", 
                    "description": "The clean, natural conversational response (TTS-ready)."
                },
                "translation": {
                    "type": "string",
                    "description": "The direct English translation of conversational reply."
                },
                "feedback": {
                    "type": "string", 
                    "description": "Feedback on the USER'S language grammar or phrasing, written in English only. When giving an example of correct phrasing, write it in the target language script (not romanized), followed by the English meaning in parentheses. For example in Japanese: They could say 「私はJenusです」 ('I am Jenus'). Note one correction or one thing they did well. If their response was perfect, write an empty string. Never write the entire feedback in the target language. Never comment on your own response here."
                },
                "level": {
                    "type": "string", 
                    "enum": ["beginner", "intermediate", "advanced"],
                    "description": "Assessed language level based on the user's input."
                }
            },
            "required": ["reply", "translation", "feedback", "level"]
        }
    }
}


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    messages = [{"role": "system", "content": build_system_prompt(request.language)}]

    messages.extend([{"role": m.role, "content": m.content} for m in request.history])
    messages.append({"role": "user", "content": request.user_message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,  # type: ignore
            tools=[RESPONSE_TOOL],  # type: ignore
            tool_choice={"type": "function", "function": {"name": "format_language_response"}}
        )

        tool_call = response.choices[0].message.tool_calls[0]   # type: ignore
        parsed_data = json.loads(tool_call.function.arguments)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


    return ChatResponse(
        reply=parsed_data.get("reply", ""),
        translation=parsed_data.get("translation", ""),
        feedback=parsed_data.get("feedback") if parsed_data.get("feedback") else None,
        level=parsed_data.get("level", "beginner"),
        full_response=json.dumps(parsed_data, ensure_ascii=False)
    )

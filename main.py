from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import transcribe, chat, speak
        

app = FastAPI(title="Small Talk")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(transcribe.router, prefix="/transcribe", tags=["transcribe"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(speak.router, prefix="/speak", tags=["speak"])

@app.get("/health")
def health():
    return {"status": "ok"}


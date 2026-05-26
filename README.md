# Small Talk

Conversation AI for language speaking practice. Talk to a native speaker persona in Japanese, French, Spanish, or German. Get real-time corrections, translations, and level feedback — all through voice.

Built with FastAPI, Vue 3, Groq (Whisper + Llama), and OpenAI TTS.

---

## How it works

```
You speak → Chrome STT transcribes instantly → Llama responds in character
→ OpenAI TTS speaks the reply → corrections shown below
```

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- A Groq account — [console.groq.com](https://console.groq.com) (free, no card needed)
- An OpenAI account — [platform.openai.com](https://platform.openai.com) (paid, for TTS only — $5 lasts a long time)
- Chrome browser (Web Speech API required for voice input)

---

## Backend setup

```bash
# 1. Clone the repo
git clone https://github.com/lumpy72006/talk.git
cd talk

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install fastapi uvicorn[standard] groq openai python-multipart python-dotenv aiofiles

# 4. Create your .env file
Your `.env` should look like this:

```
GROQ_API_KEY=gsk_...
OPENAI_API_KEY=sk-...
```

```bash
# 5. Run the backend
uvicorn main:app --reload
```

Backend runs at `http://127.0.0.1:8000`. Visit `http://127.0.0.1:8000/docs` to see all endpoints and test them interactively.

---

## Frontend setup

```bash
# From the repo root
cd talkui
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`. Open it in Chrome.

## Notes

- **Chrome only** — Web Speech API (voice input) requires Chrome. Other browsers will not work.
- **Mobile** — not yet supported. `transcribe.py` will be used here.

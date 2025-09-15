import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import httpx
from dotenv import load_dotenv

# Add this debug section at the top
load_dotenv()  # Make sure to load .env file
print("=== DEBUG INFO ===")
print(f"GEMINI_API_KEY exists: {bool(os.getenv('GEMINI_API_KEY'))}")
print(f"GEMINI_API_KEY length: {len(os.getenv('GEMINI_API_KEY', ''))}")
print(f"GEMINI_API_KEY starts with: {os.getenv('GEMINI_API_KEY', '')[:10]}...")
print("==================")

load_dotenv()
PORT = int(os.getenv("PORT", 8000))

# Rest of your existing code...
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")


GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

app = FastAPI(title="Gemini Chat Backend", version="1.0.0")

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN] if FRONTEND_ORIGIN != "*" else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    reply: str

@app.get("/api/health")
async def health():
    return {"status": "ok", "model": GEMINI_MODEL}

@app.post("/api/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not GEMINI_API_KEY:
        raise HTTPException(status_code=500, detail="Server missing GEMINI_API_KEY")
    payload = {
        "contents": [
            {"role": "user", "parts": [{"text": req.message}]}
        ]
    }
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY,
    }
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            r = await client.post(GEMINI_URL, json=payload, headers=headers)
    except httpx.RequestError as e:
        raise HTTPException(status_code=502, detail=f"Network error: {e}")

    if r.status_code != 200:
        raise HTTPException(status_code=r.status_code, detail=r.text)

    data = r.json()
    try:
        reply = data["candidates"][0]["content"]["parts"][0]["text"]
    except Exception:
        raise HTTPException(status_code=502, detail="Invalid model response structure")
    return ChatResponse(reply=reply)

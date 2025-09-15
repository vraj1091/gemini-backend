# Gemini Chat Backend (FastAPI)

## Local
1) cp .env.example .env and set GEMINI_API_KEY
2) pip install -r requirements.txt
3) uvicorn main:app --reload

## Render Web Service
- Build Command: pip install -r requirements.txt
- Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
- Add env var: GEMINI_API_KEY

# Travara

Travel itinerary generator using FastAPI (`main.py`), Google Gemini (`services/gemini_service.py`), and static HTML/JS (`static/`).

```bash
pip install -r requirements.txt
cp .env.example .env   # set GEMINI_API_KEY
uvicorn main:app --reload --port 8000
```

Routes: `/` (landing page), `/app` (itinerary form), `POST /api/generate` (1-30 day validation).

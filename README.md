# Travara (Experimental)

AI travel itinerary planner built with **FastAPI**, static HTML/JS frontend, and the **Google Gemini API**.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set GEMINI_API_KEY
uvicorn main:app --reload --port 8000
```

- Landing page: `http://localhost:8000/`
- Trip planner UI: `http://localhost:8000/app`
- Itinerary endpoint: `POST /api/generate` (validates trip duration 1-30 days)

## Limitations

- Requires a valid `GEMINI_API_KEY` in `.env` (returns HTTP `503` when missing).
- Experimental prototype without automated tests or persistent trip storage.

## License

MIT License — see [LICENSE](LICENSE).

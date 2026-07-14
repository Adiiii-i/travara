"""
FastAPI backend for Tavera Travel Planner.
Serves the static HTML frontend and provides the AI itinerary generation API.
"""

import os
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
from dotenv import load_dotenv

load_dotenv(override=True)
app = FastAPI(title="Tavera Travel Planner")


# --- Pydantic models ---
class TripRequest(BaseModel):
    source: str
    destination: str
    start_date: str
    end_date: str
    budget: str  # "low", "medium", "high"
    interests: List[str]
    travel_type: str  # "solo", "couple", "friends", "family"


# --- Services (lazy init) ---
_gemini_service = None


def get_gemini_service():
    global _gemini_service
    if _gemini_service is None:
        from services.gemini_service import GeminiService
        _gemini_service = GeminiService()
    return _gemini_service


# --- API endpoints ---
@app.post("/api/generate")
async def generate_itinerary(req: TripRequest):
    """Generate a travel itinerary from the AI service."""
    try:
        from datetime import datetime

        # Parse dates to calculate duration
        start = datetime.strptime(req.start_date, "%Y-%m-%d")
        end = datetime.strptime(req.end_date, "%Y-%m-%d")
        duration = (end - start).days + 1

        if duration < 1:
            raise HTTPException(status_code=400, detail="End date must be after start date.")
        if duration > 30:
            raise HTTPException(status_code=400, detail="Trip duration cannot exceed 30 days.")

        service = get_gemini_service()
        result = service.generate_itinerary(
            source=req.source,
            destination=req.destination,
            start_date=req.start_date,
            end_date=req.end_date,
            duration=duration,
            budget=req.budget,
            interests=req.interests,
            travel_type=req.travel_type,
        )
        return result

    except HTTPException:
        raise
    except Exception as e:
        # Check if it's our custom GeminiServiceError without importing it at the top
        # (since get_gemini_service is lazy-loaded)
        if type(e).__name__ == "GeminiServiceError":
            raise HTTPException(status_code=getattr(e, 'status_code', 500), detail=str(e))
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")


# --- Serve frontend ---
# Mount static assets (CSS, JS, images) if we add them later
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_landing():
    """Marketing landing page."""
    return FileResponse("static/landing.html")


@app.get("/app")
async def serve_app():
    """Trip composer tool."""
    return FileResponse("static/index.html")

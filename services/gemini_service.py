"""
Gemini service for generating AI-powered travel itineraries.
Returns structured JSON for the Tavera frontend.
"""

import os
import json
import re
import logging
from typing import Dict, List
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv(override=True)
logger = logging.getLogger(__name__)


class GeminiServiceError(Exception):
    """Custom exception for Gemini service errors with HTTP status codes."""
    def __init__(self, message: str, status_code: int = 500):
        super().__init__(message)
        self.status_code = status_code


class GeminiService:
    """Service class for interacting with Google Gemini API to generate travel itineraries."""
    
    def __init__(self):
        """Initialize Gemini client with API key from environment variables."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key or self.api_key == "your_gemini_api_key_here":
            raise GeminiServiceError(
                "GEMINI_API_KEY is not set. Please add a valid key to your .env file.\n"
                "Get one free at: https://aistudio.google.com/apikey",
                status_code=503
            )
            
        logger.warning(f"Initializing Gemini with key starting with: {self.api_key[:15]}...")
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-flash-latest')
        except Exception as e:
            raise GeminiServiceError(f"Failed to initialize Gemini client: {str(e)}", status_code=503)
    
    def generate_itinerary(
        self,
        source: str,
        destination: str,
        start_date: str,
        end_date: str,
        duration: int,
        budget: str,
        interests: List[str],
        travel_type: str
    ) -> dict:
        """
        Generate a personalized travel itinerary using Gemini API.
        Returns a structured dictionary for the Tavera frontend.
        """
        interests_str = ", ".join(interests) if interests else "general travel"
        
        budget_ranges = {
            "low": "$30-70",
            "medium": "$70-150",
            "high": "$150-500"
        }
        budget_range = budget_ranges.get(budget, "$70-150")
        
        prompt = f"""You are a professional travel planner. Create a detailed {duration}-day travel itinerary for a trip from {source} to {destination}.

Travel Details:
- Travel Dates: {start_date} to {end_date}
- Budget Level: {budget} ({budget_range} per day)
- Interests: {interests_str}
- Travel Type: {travel_type}

You MUST respond with ONLY valid JSON (no markdown, no code fences, no extra text). Use this exact structure:

{{
  "summary": {{
    "trip_length": "{duration} days",
    "total_cost": "$1200",
    "stops_planned": "12 places",
    "best_window": "{start_date} – {end_date}",
    "headline": "A short poetic headline about this trip",
    "description": "A 1-2 sentence evocative description of the trip feel"
  }},
  "days": [
    {{
      "day_number": 1,
      "theme": "Arrival",
      "place": "Main place/area name",
      "description": "2-sentence evocative description of the day",
      "stops": [
        {{"name": "Attraction name", "type": "attraction"}},
        {{"name": "Restaurant name", "type": "food"}}
      ],
      "costs": [
        {{"label": "Stay", "amount": "$95"}},
        {{"label": "Food", "amount": "$38"}}
      ],
      "day_total": "$152"
    }}
  ],
  "budget": {{
    "total": "$1200",
    "breakdown": [
      {{"category": "Stays", "percentage": 34}},
      {{"category": "Food & drink", "percentage": 24}},
      {{"category": "Transport", "percentage": 20}},
      {{"category": "Activities", "percentage": 22}}
    ]
  }},
  "weather": [
    {{"day_label": "Mon 21", "icon": "sunny", "temp": "29°C"}}
  ]
}}

IMPORTANT RULES:
- Generate exactly {duration} days in the "days" array.
- All costs should use $ (USD).
- The "total_cost" in summary MUST match the budget total.
- Weather icons must be one of: "sunny", "partly_cloudy", "cloudy", "rainy", "stormy", "snowy".
- Each day should have 2-4 stops and 2-3 cost items.
- The percentages in budget breakdown must sum to 100.
- Make the descriptions evocative and personal, not generic.
- Focus on authentic experiences matching the traveler's interests.
- Return ONLY the JSON object, nothing else."""

        try:
            response = self.model.generate_content(prompt)
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Gemini API call failed: {error_msg}")
            
            # Detect specific API errors and return helpful messages
            if "API_KEY_INVALID" in error_msg or "API key not valid" in error_msg:
                raise GeminiServiceError(
                    "Your GEMINI_API_KEY is invalid. Please get a new key at: "
                    "https://aistudio.google.com/apikey",
                    status_code=401
                )
            elif "PERMISSION_DENIED" in error_msg:
                raise GeminiServiceError(
                    "Permission denied. Your API key may not have access to the Gemini API. "
                    "Check your Google AI Studio dashboard.",
                    status_code=403
                )
            elif "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower():
                raise GeminiServiceError(
                    "Gemini API quota exhausted. Please wait and try again later, "
                    "or check your usage at Google AI Studio.",
                    status_code=429
                )
            else:
                raise GeminiServiceError(
                    f"Gemini API error: {error_msg}",
                    status_code=502
                )

        # Parse response
        try:
            if not response.text:
                raise GeminiServiceError("Received empty response from Gemini API.", status_code=502)
            
            # Clean response — strip markdown code fences if present
            text = response.text.strip()
            if text.startswith("```"):
                text = re.sub(r'^```(?:json)?\s*', '', text)
                text = re.sub(r'\s*```$', '', text)
            
            data = json.loads(text)
            return data
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Gemini response as JSON: {e}\nRaw: {response.text[:500]}")
            raise GeminiServiceError(
                "The AI returned an unexpected format. Please try again.",
                status_code=502
            )

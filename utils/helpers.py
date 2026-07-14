"""
Utility helper functions for the Travel Planner application.
"""

from datetime import datetime, timedelta
from typing import List, Tuple


def calculate_trip_duration(start_date: datetime, end_date: datetime) -> int:
    """
    Calculate the number of days in the trip.
    
    Args:
        start_date: Trip start date
        end_date: Trip end date
    
    Returns:
        Number of days (inclusive)
    """
    if end_date < start_date:
        return 0
    return (end_date - start_date).days + 1


def format_date(date: datetime) -> str:
    """
    Format datetime object to readable string.
    
    Args:
        date: Datetime object
    
    Returns:
        Formatted date string (e.g., "January 15, 2024")
    """
    return date.strftime("%B %d, %Y")


def get_budget_range(budget_level: str) -> Tuple[float, float]:
    """
    Get budget range based on budget level.
    
    Args:
        budget_level: Budget level (low/medium/high)
    
    Returns:
        Tuple of (min_daily_budget, max_daily_budget) in USD
    """
    budget_ranges = {
        "low": (30, 70),
        "medium": (70, 150),
        "high": (150, 500)
    }
    return budget_ranges.get(budget_level.lower(), (50, 100))


def format_interests(interests: List[str]) -> str:
    """
    Format interests list into a readable string.
    
    Args:
        interests: List of interest strings
    
    Returns:
        Comma-separated string of interests
    """
    if not interests:
        return "general travel"
    return ", ".join(interests)


def validate_dates(start_date: datetime, end_date: datetime) -> Tuple[bool, str]:
    """
    Validate that travel dates are reasonable.
    
    Args:
        start_date: Trip start date
        end_date: Trip end date
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    today = datetime.now().date()
    
    if start_date.date() < today:
        return False, "Start date cannot be in the past."
    
    if end_date < start_date:
        return False, "End date must be after start date."
    
    duration = calculate_trip_duration(start_date, end_date)
    if duration > 30:
        return False, "Trip duration cannot exceed 30 days."
    
    if duration < 1:
        return False, "Trip must be at least 1 day."
    
    return True, ""


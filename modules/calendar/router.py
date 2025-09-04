from fastapi import APIRouter, Depends
from datetime import datetime, timedelta
from typing import Optional

from modules.auth.router import get_current_user
from modules.auth import models as auth_models
from .service import CalendarService, NoOpCalendarService, GoogleCalendarService

router = APIRouter(prefix="/calendar", tags=["calendar"])

# Simple provider selection; can be enhanced via settings
PROVIDER = "google"  # or "noop"

def get_calendar_service() -> CalendarService:
    if PROVIDER == "google":
        return GoogleCalendarService()
    return NoOpCalendarService()

@router.post("/add-event")
def add_event(
    title: str,
    description: Optional[str] = None,
    start: Optional[datetime] = None,
    end: Optional[datetime] = None,
    current_user: auth_models.User = Depends(get_current_user),
    calendar: CalendarService = Depends(get_calendar_service),
):
    # If end not provided but start is, default 1 hour duration
    if start and not end:
        end = start + timedelta(hours=1)
    result = calendar.add_event(title, description, start, end)
    return {"user_id": current_user.id, "result": result}

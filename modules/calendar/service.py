from typing import Optional
from datetime import datetime

class CalendarService:
    """Abstract calendar service interface."""
    def add_event(self, title: str, description: Optional[str], start: Optional[datetime], end: Optional[datetime]) -> dict:
        raise NotImplementedError

class NoOpCalendarService(CalendarService):
    def add_event(self, title: str, description: Optional[str], start: Optional[datetime], end: Optional[datetime]) -> dict:
        return {"status": "noop", "title": title, "start": start.isoformat() if start else None}

# Placeholder Google Calendar implementation
class GoogleCalendarService(CalendarService):
    def __init__(self, token_json_path: Optional[str] = None):
        self.token_json_path = token_json_path
        # In real implementation, load credentials and build service.

    def add_event(self, title: str, description: Optional[str], start: Optional[datetime], end: Optional[datetime]) -> dict:
        # This is a placeholder to keep module pluggable without external deps.
        return {
            "status": "simulated",
            "provider": "google",
            "title": title,
            "start": start.isoformat() if start else None,
            "end": end.isoformat() if end else None,
        }

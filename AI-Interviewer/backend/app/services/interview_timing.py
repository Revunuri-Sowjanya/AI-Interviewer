from datetime import datetime
from app.models.entities import Interview


def remaining_seconds(interview: Interview, now: datetime | None = None) -> int:
    now = now or datetime.utcnow()
    paused_seconds = interview.paused_duration_seconds or 0
    if interview.paused_at:
        paused_seconds += max(0, int((now - interview.paused_at).total_seconds()))
    elapsed_seconds = max(
        0,
        int((now - interview.started_at).total_seconds()) - paused_seconds,
    )
    return max(0, interview.time_limit_minutes * 60 - elapsed_seconds)

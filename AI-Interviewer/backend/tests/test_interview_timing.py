from datetime import datetime, timedelta

from app.models.entities import Interview
from app.services.interview_timing import remaining_seconds


def test_remaining_time_excludes_paused_duration():
    started_at = datetime(2026, 1, 1, 12, 0)
    interview = Interview(
        started_at=started_at,
        time_limit_minutes=15,
        paused_duration_seconds=0,
    )

    assert remaining_seconds(interview, started_at + timedelta(minutes=5)) == 600

    interview.paused_at = started_at + timedelta(minutes=5)
    assert remaining_seconds(interview, started_at + timedelta(minutes=10)) == 600

    interview.paused_at = None
    interview.paused_duration_seconds = 300
    assert remaining_seconds(interview, started_at + timedelta(minutes=10)) == 600


def test_remaining_time_never_goes_below_zero():
    started_at = datetime(2026, 1, 1, 12, 0)
    interview = Interview(
        started_at=started_at,
        time_limit_minutes=15,
        paused_duration_seconds=0,
    )

    assert remaining_seconds(interview, started_at + timedelta(minutes=16)) == 0

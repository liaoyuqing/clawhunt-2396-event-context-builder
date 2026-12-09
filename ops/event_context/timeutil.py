"""Timezone normalisation for event time variables.

The platform runs in Asia/Shanghai (UTC+08:00, no daylight saving). A fixed
offset is used instead of the zoneinfo database so the builder has no external
tz-data dependency.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

SHANGHAI = timezone(timedelta(hours=8), name="Asia/Shanghai")


def to_iso_shanghai(value):
    """Return an ISO 8601 string in Asia/Shanghai with an explicit +08:00 offset.

    Naive datetimes are assumed to already be Asia/Shanghai local time.
    """
    if isinstance(value, datetime):
        dt = value
    else:
        raw = str(value).strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        dt = datetime.fromisoformat(raw)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=SHANGHAI)
    return dt.astimezone(SHANGHAI).isoformat()

"""Stub interfaces for activity/signup data and CRM tags.

In production these two clients are replaced by the real activity module and
the S2-CRM client. The builder only depends on the small protocol below:

* ``ActivitySource.get_event(event_id)`` returns an event payload dict.
* ``ActivitySource.get_past_stats(event_type)`` returns a list of past
  activities of the same type within the last 6 months.
* ``CrmSource.get_industry_distribution()`` returns CRM tag rows.

Each returned dict is matched against an allow-list of keys, so extra keys
from a real implementation never leak into the prompt variables. Any timeout
or transport error raises ``EventContextUnavailable`` which the builder maps
to a 503-style failure (no half-built payload).
"""

from __future__ import annotations


class EventContextUnavailable(RuntimeError):
    """Raised when a data source cannot be reached in time."""


class ActivitySource:
    """Activity + signup stub. Replace with the activity module client."""

    ALLOWED_EVENT_KEYS = (
        "event_id",
        "event_title",
        "event_type",
        "start_at",
        "end_at",
        "venue_name",
        "capacity",
        "signup_mode",
        "ticket_config",
        "speakers",
    )

    def __init__(self, events=None, past_activities=None, timeout=False):
        self._events = events or {}
        self._past = past_activities or []
        self._timeout = timeout
        self.calls = 0

    def get_event(self, event_id):
        self.calls += 1
        if self._timeout:
            raise EventContextUnavailable("activity module timed out")
        event = self._events.get(event_id)
        if event is None:
            return None
        return {key: event[key] for key in self.ALLOWED_EVENT_KEYS if key in event}

    def get_past_stats(self, event_type):
        if self._timeout:
            raise EventContextUnavailable("activity module timed out")
        return [
            item for item in self._past if item.get("event_type") == event_type
        ]


class CrmSource:
    """CRM tag stub. Replace with the S2-CRM client."""

    def __init__(self, rows=None, timeout=False):
        self._rows = rows or []
        self._timeout = timeout
        self.calls = 0

    def get_industry_distribution(self):
        self.calls += 1
        if self._timeout:
            raise EventContextUnavailable("CRM service timed out")
        out = []
        for row in self._rows:
            out.append({"industry": row.get("industry"), "company_name": row.get("company_name")})
        return out

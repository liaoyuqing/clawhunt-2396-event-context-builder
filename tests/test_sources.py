"""Stub interface behaviour: single calls, timeout -> unavailable, whitelist."""

import pytest

from ops.event_context.sources import ActivitySource, CrmSource, EventContextUnavailable
from tests.helpers import build_from_payload


def _payload():
    return {
        "event": {
            "event_id": "s1",
            "event_title": "\u6d4b\u8bd5",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": 10,
            "signup_mode": "\u516c\u5f00",
            "ticket_config": {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 0}]},
            "speakers": [{"name": "\u738b\u4e94", "title": "\u603b\u76d1", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [{"industry": "A", "company_name": "\u865a\u6784A"}],
        "past_activities": [],
    }


def test_each_source_called_once():
    payload = _payload()
    builder, activity, crm = build_from_payload(payload)
    builder.build("s1")
    assert activity.calls == 1
    assert crm.calls == 1


def test_timeout_raises_unavailable():
    payload = _payload()
    events = {"s1": payload["event"]}
    activity = ActivitySource(events=events, timeout=True)
    crm = CrmSource(rows=[{"industry": "A", "company_name": "\u865a\u6784A"}])
    from ops.event_context.builder import EventContextBuilder

    builder = EventContextBuilder(activity, crm)
    with pytest.raises(EventContextUnavailable):
        builder.build("s1")


def test_extra_keys_are_dropped():
    payload = _payload()
    payload["event"]["secret_internal_note"] = "should not leak"
    builder, _, _ = build_from_payload(payload)
    out = builder.build("s1")
    assert "secret_internal_note" not in out

"""Acceptance criterion 1: missing venue / speakers -> placeholder + missing_fields."""

from tests.helpers import build_from_payload

PLACEHOLDER = "\u5f85\u786e\u8ba4"  # 待确认


def test_missing_venue_and_speakers_pair_up():
    payload = {
        "event": {
            "event_id": "e1",
            "event_title": "\u6d4b\u8bd5\u6d3b\u52a8",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "",
            "capacity": 50,
            "signup_mode": "\u516c\u5f00",
            "ticket_config": {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 0}]},
            "speakers": [],
        },
        "crm_rows": [{"industry": "\u5236\u9020", "company_name": "\u865a\u6784A"}],
        "past_activities": [{"event_type": "\u6c99\u9f99", "signup_count": 10, "attended_count": 8}],
    }
    builder, _, _ = build_from_payload(payload)
    out = builder.build("e1")
    assert out["venue_name"] == PLACEHOLDER
    assert out["speakers"] == PLACEHOLDER
    assert "venue_name" in out["missing_fields"]
    assert "speakers" in out["missing_fields"]
    # pairing: only the two missing fields are reported
    assert set(out["missing_fields"]) == {"venue_name", "speakers"}


def test_missing_only_speakers():
    payload = {
        "event": {
            "event_id": "e2",
            "event_title": "\u6d4b\u8bd5\u6d3b\u52a8",
            "event_type": "\u95ed\u95e8\u4f1a",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": 20,
            "signup_mode": "\u9700\u5ba1\u6838",
            "ticket_config": {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 0}]},
            "speakers": [],
        },
        "crm_rows": [{"industry": "\u5236\u9020", "company_name": "\u865a\u6784A"}],
        "past_activities": [{"event_type": "\u95ed\u95e8\u4f1a", "signup_count": 10, "attended_count": 8}],
    }
    builder, _, _ = build_from_payload(payload)
    out = builder.build("e2")
    assert out["missing_fields"] == ["speakers"]
    assert out["venue_name"] == "\u4f1a\u8bae\u5ba4A"


def test_all_fields_present_missing_fields_empty():
    payload = {
        "event": {
            "event_id": "e3",
            "event_title": "\u5b8c\u6574\u6d3b\u52a8",
            "event_type": "\u8def\u6f14",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T13:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4B",
            "capacity": 100,
            "signup_mode": "\u4f1a\u5458\u4e13\u4eab",
            "ticket_config": {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 0}]},
            "speakers": [{"name": "\u5f20\u4e09", "title": "\u987e\u95ee", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [{"industry": "\u5236\u9020", "company_name": "\u865a\u6784A"}],
        "past_activities": [{"event_type": "\u8def\u6f14", "signup_count": 10, "attended_count": 8}],
    }
    builder, _, _ = build_from_payload(payload)
    out = builder.build("e3")
    assert out["missing_fields"] == []
    assert out["venue_name"] != PLACEHOLDER


def test_missing_capacity_is_placeholder_not_zero():
    payload = {
        "event": {
            "event_id": "e4",
            "event_title": "\u6d4b\u8bd5\u6d3b\u52a8",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": None,
            "signup_mode": "\u516c\u5f00",
            "ticket_config": {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 0}]},
            "speakers": [{"name": "\u674e\u56db", "title": "\u603b\u76d1", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [],
        "past_activities": [],
    }
    builder, _, _ = build_from_payload(payload)
    out = builder.build("e4")
    assert out["capacity"] == PLACEHOLDER
    assert out["capacity"] != 0
    assert "capacity" in out["missing_fields"]

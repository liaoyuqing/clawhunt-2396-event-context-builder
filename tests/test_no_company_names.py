"""Acceptance criterion 2: output must not contain any member company name."""

import json

from ops.event_context.builder import CompanyNameLeakError, EventContextBuilder
from ops.event_context.sources import ActivitySource, CrmSource
from tests.helpers import build_from_payload


def _company_names(payload):
    return [row["company_name"] for row in payload.get("crm_rows", []) if row.get("company_name")]


def test_no_company_name_in_output(case):
    _, payload, _ = case
    builder, _, _ = build_from_payload(payload)
    out = builder.build(payload["event"]["event_id"])
    blob = json.dumps(out, ensure_ascii=False)
    for name in _company_names(payload):
        assert name not in blob, f"company name {name} leaked into output"


def test_target_industries_key_set_exact(case):
    _, payload, _ = case
    builder, _, _ = build_from_payload(payload)
    out = builder.build(payload["event"]["event_id"])
    for item in out["target_industries"]:
        assert set(item.keys()) == {"industry", "company_count"}


def test_past_stats_has_no_company_dimension(case):
    _, payload, _ = case
    builder, _, _ = build_from_payload(payload)
    out = builder.build(payload["event"]["event_id"])
    assert set(out["past_stats"].keys()) <= {"avg_signups", "attendance_rate"}


def test_leak_guard_is_reachable():
    """Reverse check: if a company name reaches the variables, the guard fires."""
    payload = {
        "event": {
            "event_id": "leak",
            "event_title": "\u6d4b\u8bd5",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": 10,
            "signup_mode": "\u516c\u5f00",
            "ticket_config": {},
            "speakers": [{"name": "\u738b\u4e94", "title": "\u603b\u76d1", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [{"industry": "\u5236\u9020", "company_name": "\u6cc4\u9732\u4f01\u4e1a"}],
        "past_activities": [],
    }
    builder, _, _ = build_from_payload(payload)
    # Force the leak to happen by injecting the company name into a variable.
    original = builder._assert_no_company_names
    called = {"hit": False}

    def fake(variables, crm_rows):
        variables["event_title"] = "\u6cc4\u9732\u4f01\u4e1a"
        original(variables, crm_rows)

    builder._assert_no_company_names = fake
    try:
        builder.build("leak")
    except CompanyNameLeakError:
        called["hit"] = True
    assert called["hit"] is True


def test_aggregation_does_not_select_company_name():
    """Reverse check: aggregate only reads industry + count, never names."""
    from ops.event_context.stats import aggregate_industries

    rows = [
        {"industry": "A", "company_name": "\u79d8\u5bc6\u4f01\u4e1a\u7532"},
        {"industry": "A", "company_name": "\u79d8\u5bc6\u4f01\u4e1a\u4e59"},
        {"industry": "B", "company_name": "\u79d8\u5bc6\u4f01\u4e1a\u4e19"},
    ]
    result = aggregate_industries(rows)
    blob = json.dumps(result, ensure_ascii=False)
    assert "\u79d8\u5bc6\u4f01\u4e1a" not in blob
    assert result == [{"industry": "A", "company_count": 2}, {"industry": "B", "company_count": 1}]

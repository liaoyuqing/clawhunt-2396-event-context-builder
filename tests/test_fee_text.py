"""Acceptance criterion 3: fee_text equals the ticketing formatter output."""

from ops.event_context.format_fee import format_fee
from tests.helpers import build_from_payload


def test_fee_text_matches_formatter(case):
    _, payload, _ = case
    builder, _, _ = build_from_payload(payload)
    out = builder.build(payload["event"]["event_id"])
    expected = format_fee(payload["event"].get("ticket_config"))
    if expected is None:
        assert out["fee_text"] == "\u5f85\u786e\u8ba4"
    else:
        assert out["fee_text"] == expected


def test_fee_text_changes_with_config():
    base_cfg = {"tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 10000}]}
    discount_cfg = {
        "tiers": [{"name": "\u6807\u51c6\u7968", "price_cents": 10000}],
        "discount_note": "\u4f1a\u5458\u4ef7\u4e5d\u6298",
    }
    first = format_fee(base_cfg)
    second = format_fee(discount_cfg)
    assert first != second

    payload = {
        "event": {
            "event_id": "fee1",
            "event_title": "\u6d4b\u8bd5",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": 10,
            "signup_mode": "\u516c\u5f00",
            "ticket_config": base_cfg,
            "speakers": [{"name": "\u738b\u4e94", "title": "\u603b\u76d1", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [],
        "past_activities": [],
    }
    builder, _, _ = build_from_payload(payload)
    out1 = builder.build("fee1")
    payload["event"]["ticket_config"] = discount_cfg
    builder2, _, _ = build_from_payload(payload)
    out2 = builder.build("fee1")
    assert out1["fee_text"] == first
    assert out2["fee_text"] == second
    assert out1["fee_text"] != out2["fee_text"]


def test_fee_text_missing_is_placeholder():
    payload = {
        "event": {
            "event_id": "fee2",
            "event_title": "\u6d4b\u8bd5",
            "event_type": "\u6c99\u9f99",
            "start_at": "2026-09-01T10:00:00+08:00",
            "end_at": "2026-09-01T12:00:00+08:00",
            "venue_name": "\u4f1a\u8bae\u5ba4A",
            "capacity": 10,
            "signup_mode": "\u516c\u5f00",
            "speakers": [{"name": "\u738b\u4e94", "title": "\u603b\u76d1", "org": "\u865a\u6784\u673a\u6784"}],
        },
        "crm_rows": [],
        "past_activities": [],
    }
    builder, _, _ = build_from_payload(payload)
    out = builder.build("fee2")
    assert out["fee_text"] == "\u5f85\u786e\u8ba4"
    assert "fee_text" in out["missing_fields"]


def test_builder_does_no_fee_arithmetic():
    """Static gate: the builder never performs money arithmetic on fee keys."""
    import re
    from pathlib import Path

    builder_src = (Path(__file__).resolve().parents[1] / "ops" / "event_context" / "builder.py").read_text(encoding="utf-8")
    # Any line that mentions fee and also uses an arithmetic operator is a smell.
    arith = re.compile(r"(fee|price|discount).*([+\-*/%]|round\()")
    hits = [
        line for line in builder_src.splitlines()
        if arith.search(line.lower()) and "format_fee" not in line
    ]
    assert hits == [], f"fee arithmetic found in builder: {hits}"

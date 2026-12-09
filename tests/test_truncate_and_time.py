"""Truncation and time-format guarantees from the proposal."""

from ops.event_context.timeutil import to_iso_shanghai
from ops.event_context.truncate import truncate_text


def test_truncate_by_code_point():
    text = "a" * 25
    out = truncate_text(text, 20)
    assert len(out) == 20
    assert out.endswith("\u2026")


def test_truncate_counts_emoji_by_code_point():
    emoji = "\U0001F600" * 10
    out = truncate_text(emoji, 5)
    assert len(out) == 5
    assert out.endswith("\u2026")
    assert out[:4] == "\U0001F600" * 4


def test_truncate_noop_when_short():
    assert truncate_text("hello", 20) == "hello"


def test_time_offset_is_east_eight():
    out = to_iso_shanghai("2026-09-18T14:00:00+08:00")
    assert out.endswith("+08:00")
    assert out.startswith("2026-09-18T14:00:00")


def test_cross_midnight_end_next_day():
    start = to_iso_shanghai("2026-09-18T22:00:00+08:00")
    end = to_iso_shanghai("2026-09-19T01:00:00+08:00")
    assert start.startswith("2026-09-18")
    assert end.startswith("2026-09-19")

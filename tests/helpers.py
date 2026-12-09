"""Shared helpers for the event_context test suite (import target)."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from ops.event_context.builder import EventContextBuilder  # noqa: E402
from ops.event_context.sources import ActivitySource, CrmSource  # noqa: E402

FIXTURES = ROOT / "fixtures" / "event_context"
CASES = sorted(p.name for p in FIXTURES.iterdir() if p.is_dir())


def load_case(case):
    payload = json.loads((FIXTURES / case / "input.json").read_text(encoding="utf-8"))
    expected_path = FIXTURES / case / "expected_output.json"
    if not expected_path.exists():
        raise FileNotFoundError(f"missing expected output for case {case}")
    expected = json.loads(expected_path.read_text(encoding="utf-8"))
    return payload, expected


def build_from_payload(payload, **source_kwargs):
    events = {payload["event"]["event_id"]: payload["event"]}
    activity = ActivitySource(
        events=events,
        past_activities=payload.get("past_activities", []),
        **{k: v for k, v in source_kwargs.items() if k == "timeout"},
    )
    crm = CrmSource(
        rows=payload.get("crm_rows", []),
        **{k: v for k, v in source_kwargs.items() if k == "timeout"},
    )
    builder = EventContextBuilder(activity, crm)
    return builder, activity, crm

"""Regenerate expected_output.json for every event_context fixture."""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ops.event_context.builder import EventContextBuilder  # noqa: E402
from ops.event_context.sources import ActivitySource, CrmSource  # noqa: E402

FIXTURES = ROOT / "fixtures" / "event_context"


def build_from_input(payload):
    events = {payload["event"]["event_id"]: payload["event"]}
    activity = ActivitySource(events=events, past_activities=payload.get("past_activities", []))
    crm = CrmSource(rows=payload.get("crm_rows", []))
    builder = EventContextBuilder(activity, crm)
    return builder.build(payload["event"]["event_id"])


def main():
    for case in sorted(FIXTURES.iterdir()):
        input_path = case / "input.json"
        if not input_path.exists():
            continue
        payload = json.loads(input_path.read_text(encoding="utf-8"))
        variables = build_from_input(payload)
        out = case / "expected_output.json"
        out.write_text(json.dumps(variables, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

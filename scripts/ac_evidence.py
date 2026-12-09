"""Produce a machine-readable AC evidence log from real runs.

The log is written as UTF-8 directly so Chinese placeholder values are not
mangled by a legacy console code page. Console output stays ASCII-only.
"""

import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from ops.event_context.builder import EventContextBuilder  # noqa: E402
from ops.event_context.format_fee import format_fee  # noqa: E402
from ops.event_context.sources import ActivitySource, CrmSource  # noqa: E402

FIX = ROOT / "fixtures" / "event_context"
OUT = ROOT / "docs" / "checks" / "ac-evidence.log"
MISSING = "\u5f85\u786e\u8ba4"


def build(case):
    payload = json.loads((FIX / case / "input.json").read_text(encoding="utf-8"))
    events = {payload["event"]["event_id"]: payload["event"]}
    activity = ActivitySource(events=events, past_activities=payload.get("past_activities", []))
    crm = CrmSource(rows=payload.get("crm_rows", []))
    out = EventContextBuilder(activity, crm).build(payload["event"]["event_id"])
    return payload, out


def main():
    buf = io.StringIO()
    buf.write("# AC evidence log generated from real runs\n")
    def row(ac, item, expected, measured, evidence):
        buf.write(f"AC={ac} | ITEM={item} | EXPECTED={expected} | MEASURED={measured} | EVIDENCE={evidence}\n")

    payload, out = build("case_02_missing_venue_speakers")
    row(1, "venue_name", MISSING, out["venue_name"], "fixtures/event_context/case_02_missing_venue_speakers/expected_output.json")
    row(1, "speakers", MISSING, out["speakers"], "fixtures/event_context/case_02_missing_venue_speakers/expected_output.json")
    row(1, "missing_fields", "contains venue_name,speakers", out["missing_fields"], "tests/test_missing_fields.py")

    payload, out = build("case_01_full_salon")
    blob = json.dumps(out, ensure_ascii=False)
    leaked = [r["company_name"] for r in payload["crm_rows"] if r["company_name"] in blob]
    row(2, "company_name_hits", "0", len(leaked), "tests/test_no_company_names.py")
    row(2, "target_industries_keys", "{industry, company_count}", sorted(out["target_industries"][0].keys()), "tests/test_no_company_names.py")

    for case in ("case_01_full_salon", "case_02_missing_venue_speakers", "case_03_missing_capacity_fee"):
        payload, out = build(case)
        expected_fee = format_fee(payload["event"].get("ticket_config")) or MISSING
        row(3, f"fee_text[{case}]", expected_fee, out["fee_text"], "tests/test_fee_text.py")

    cases = sorted(p.name for p in FIX.iterdir() if p.is_dir())
    have = [c for c in cases if (FIX / c / "expected_output.json").exists()]
    row(4, "sample_cases_with_expected_output", "3", len(have), "tests/test_samples.py")

    OUT.write_text(buf.getvalue(), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} ({len(buf.getvalue())} chars)")


if __name__ == "__main__":
    main()

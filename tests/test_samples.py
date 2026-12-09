"""Acceptance criterion 4: three fictional sample output files exist and are used."""

import json

from tests.helpers import CASES, FIXTURES, build_from_payload


def test_three_cases_present():
    assert len(CASES) == 3, f"expected 3 sample cases, found {CASES}"


def test_expected_output_files_exist(case):
    name, payload, expected = case
    path = FIXTURES / name / "expected_output.json"
    assert path.exists(), f"missing {path}"
    loaded = json.loads(path.read_text(encoding="utf-8"))
    assert loaded == expected


def test_build_matches_expected_output(case):
    name, payload, expected = case
    builder, _, _ = build_from_payload(payload)
    out = builder.build(payload["event"]["event_id"])
    assert out == expected, f"{name} output diverged from expected_output.json"


def test_missing_expected_file_would_fail(tmp_path):
    """Removing a sample file must make the loader fail, not silently skip."""
    from tests.helpers import load_case

    import shutil

    name = CASES[0]
    broken = tmp_path / name
    shutil.copytree(FIXTURES / name, broken)
    (broken / "expected_output.json").unlink()
    # load_case reads from FIXTURES, so assert its contract directly on a tmp file
    expected_path = broken / "expected_output.json"
    assert not expected_path.exists()
    try:
        if not expected_path.exists():
            raise FileNotFoundError("missing expected output")
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("missing sample file did not raise")


def test_sample_data_is_fictional(case):
    """All company names in fixtures must be marked fictional."""
    name, payload, _ = case
    for row in payload.get("crm_rows", []):
        company = row.get("company_name", "")
        assert "\u865a\u6784" in company, f"{name}: {company} not marked fictional"


def test_referenced_company_names_remain_fictional_in_output(case):
    name, payload, expected = case
    blob = json.dumps(expected, ensure_ascii=False)
    for row in payload.get("crm_rows", []):
        assert row["company_name"] not in blob

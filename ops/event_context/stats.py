"""Aggregation helpers for industry distribution and past statistics."""

from __future__ import annotations

MISSING_PLACEHOLDER = "\u5f85\u786e\u8ba4"


def aggregate_industries(crm_rows):
    """Aggregate CRM rows into an industry distribution.

    Only the industry name and the company count are selected; company names
    are never read here, so they cannot leak through this path.
    """
    counts = {}
    for row in crm_rows or []:
        industry = row.get("industry")
        if not industry:
            continue
        counts[industry] = counts.get(industry, 0) + 1
    return [
        {"industry": name, "company_count": counts[name]}
        for name in sorted(counts, key=lambda item: (-counts[item], item))
    ]


def compute_past_stats(activities):
    """Return average signups and attendance rate over the given activities.

    Only two aggregate numbers are returned; no per-company detail is kept.
    Returns None when there are no usable activities.
    """
    if not activities:
        return None
    signups = []
    rates = []
    for activity in activities:
        signup_count = activity.get("signup_count")
        if signup_count is None:
            continue
        signups.append(signup_count)
        attended = activity.get("attended_count")
        if signup_count and attended is not None:
            rates.append(attended / signup_count)
    if not signups:
        return None
    result = {"avg_signups": round(sum(signups) / len(signups), 1)}
    if rates:
        result["attendance_rate"] = f"{round(sum(rates) / len(rates) * 100, 1)}%"
    else:
        result["attendance_rate"] = MISSING_PLACEHOLDER
    return result

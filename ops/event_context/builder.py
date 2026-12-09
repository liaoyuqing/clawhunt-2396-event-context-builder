"""EventContextBuilder: assemble prompt variables for one event.

``build(event_id)`` returns a dict that plan and copywriting templates render
directly. All amounts and discounts are quoted verbatim from the ticketing
configuration; the builder never computes money. Company-level CRM data never
enters the output: only an industry distribution (industry + company count).
"""

from __future__ import annotations

from .format_fee import format_fee
from .sources import ActivitySource, CrmSource, EventContextUnavailable
from .stats import MISSING_PLACEHOLDER, aggregate_industries, compute_past_stats
from .timeutil import to_iso_shanghai
from .truncate import truncate_text

SIGNUP_LINK_PLACEHOLDER = "{{signup_link}}"

DEFAULT_MAX_LEN = {
    "event_title": 40,
    "venue_name": 30,
    "fee_text": 60,
    "speaker_name": 20,
    "speaker_title": 20,
    "speaker_org": 30,
}


class CompanyNameLeakError(RuntimeError):
    """Raised when a member company name reaches the output variables."""


def _is_present(value):
    return value is not None and value != "" and value != []


class EventContextBuilder:
    """Build the prompt-variable dict for a single event."""

    def __init__(self, activity_source, crm_source, max_len=None):
        self.activity_source = activity_source
        self.crm_source = crm_source
        self.max_len = dict(DEFAULT_MAX_LEN)
        if max_len:
            self.max_len.update(max_len)

    def build(self, event_id):
        missing_fields = []

        event = self.activity_source.get_event(event_id)
        if event is None:
            raise EventContextUnavailable(f"event {event_id} not found")

        variables = {}

        # event_title (text, truncated)
        title = event.get("event_title")
        if _is_present(title):
            variables["event_title"] = truncate_text(title, self.max_len["event_title"])
        else:
            variables["event_title"] = MISSING_PLACEHOLDER
            missing_fields.append("event_title")

        # event_type (enumerated)
        event_type = event.get("event_type")
        if _is_present(event_type):
            variables["event_type"] = event_type
        else:
            variables["event_type"] = MISSING_PLACEHOLDER
            missing_fields.append("event_type")

        # start_at / end_at
        for name in ("start_at", "end_at"):
            value = event.get(name)
            if _is_present(value):
                variables[name] = to_iso_shanghai(value)
            else:
                variables[name] = MISSING_PLACEHOLDER
                missing_fields.append(name)

        # venue_name (text, truncated)
        venue = event.get("venue_name")
        if _is_present(venue):
            variables["venue_name"] = truncate_text(venue, self.max_len["venue_name"])
        else:
            variables["venue_name"] = MISSING_PLACEHOLDER
            missing_fields.append("venue_name")

        # capacity (number, never coerced to 0 when missing)
        capacity = event.get("capacity")
        if _is_present(capacity):
            variables["capacity"] = capacity
        else:
            variables["capacity"] = MISSING_PLACEHOLDER
            missing_fields.append("capacity")

        # signup_mode (enumerated)
        signup_mode = event.get("signup_mode")
        if _is_present(signup_mode):
            variables["signup_mode"] = signup_mode
        else:
            variables["signup_mode"] = MISSING_PLACEHOLDER
            missing_fields.append("signup_mode")

        # fee_text (quoted verbatim from the ticketing formatter)
        fee = format_fee(event.get("ticket_config"))
        if _is_present(fee):
            variables["fee_text"] = truncate_text(fee, self.max_len["fee_text"])
        else:
            variables["fee_text"] = MISSING_PLACEHOLDER
            missing_fields.append("fee_text")

        # speakers (list of {name, title, org})
        speakers = event.get("speakers")
        if _is_present(speakers):
            variables["speakers"] = [
                {
                    "name": truncate_text(sp.get("name"), self.max_len["speaker_name"]),
                    "title": truncate_text(sp.get("title"), self.max_len["speaker_title"]),
                    "org": truncate_text(sp.get("org"), self.max_len["speaker_org"]),
                }
                for sp in speakers
            ]
        else:
            variables["speakers"] = MISSING_PLACEHOLDER
            missing_fields.append("speakers")

        # target_industries (industry distribution only)
        crm_rows = self.crm_source.get_industry_distribution()
        industries = aggregate_industries(crm_rows)
        if industries:
            variables["target_industries"] = industries
        else:
            variables["target_industries"] = []
            missing_fields.append("target_industries")

        # past_stats (6-month same-type aggregates)
        past = self.activity_source.get_past_stats(event.get("event_type"))
        stats = compute_past_stats(past)
        if stats is not None:
            variables["past_stats"] = stats
        else:
            variables["past_stats"] = {
                "avg_signups": MISSING_PLACEHOLDER,
                "attendance_rate": MISSING_PLACEHOLDER,
            }
            missing_fields.append("past_stats")

        # signup_link_placeholder (fixed)
        variables["signup_link_placeholder"] = SIGNUP_LINK_PLACEHOLDER

        # Guard: the output must never contain a member company name.
        self._assert_no_company_names(variables, crm_rows)

        variables["missing_fields"] = missing_fields
        return variables

    def _assert_no_company_names(self, variables, crm_rows):
        names = [row.get("company_name") for row in crm_rows or [] if row.get("company_name")]
        if not names:
            return
        blob = repr(variables)
        for name in names:
            if name in blob:
                raise CompanyNameLeakError(
                    "member company name leaked into prompt variables"
                )

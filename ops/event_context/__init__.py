"""Event context builder package.

Assembles prompt variables for plan and copywriting templates from event,
signup and CRM data. Activity and CRM data are read through stub interfaces;
see README for the integration points.
"""

from .builder import (
    EventContextBuilder,
    EventContextUnavailable,
    CompanyNameLeakError,
    aggregate_industries,
    MISSING_PLACEHOLDER,
    SIGNUP_LINK_PLACEHOLDER,
)

__all__ = [
    "EventContextBuilder",
    "EventContextUnavailable",
    "CompanyNameLeakError",
    "aggregate_industries",
    "MISSING_PLACEHOLDER",
    "SIGNUP_LINK_PLACEHOLDER",
]

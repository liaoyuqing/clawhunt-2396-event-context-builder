"""Authoritative fee-text formatter for a ticket configuration.

The event/ticketing system owns this formatter. The prompt builder must quote
the returned string verbatim and never compute amounts or discounts itself.
"""

from __future__ import annotations


def format_fee(ticket_config):
    """Format a ticket configuration into a single human readable string.

    Returns None when the configuration is absent or has no tiers, which the
    builder turns into the missing-value placeholder.
    """
    if not ticket_config:
        return None
    tiers = ticket_config.get("tiers") or []
    if not tiers:
        return None
    parts = []
    for tier in tiers:
        name = tier.get("name") or "\u7968\u79cd"
        cents = tier.get("price_cents")
        if cents is None:
            parts.append(f"{name} {_missing()}")
            continue
        parts.append(f"{name} {_format_yuan(cents)}")
    text = " / ".join(parts)
    note = ticket_config.get("discount_note")
    if note:
        text = f"{text}\uff08{note}\uff09"
    return text


def _format_yuan(cents):
    return f"\u00a5{cents / 100:.2f}"


def _missing():
    return "\u5f85\u786e\u8ba4"

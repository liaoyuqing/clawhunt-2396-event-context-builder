"""Code-point based text truncation for template variables."""

from __future__ import annotations

ELLIPSIS = "\u2026"


def truncate_text(text, max_len):
    """Truncate *text* to at most *max_len* Unicode code points.

    When truncation happens the returned string is exactly *max_len* code
    points long and ends with an ellipsis. Length is counted in code points
    (Python str units), never bytes, so multi-byte and astral characters
    (emoji) are never split.
    """
    if text is None:
        return ""
    text = str(text)
    if max_len is None or max_len <= 0:
        return text
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + ELLIPSIS

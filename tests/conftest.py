"""Pytest fixtures for the event_context test suite."""

import pytest

from tests.helpers import CASES, load_case


@pytest.fixture(params=CASES)
def case(request):
    payload, expected = load_case(request.param)
    return request.param, payload, expected

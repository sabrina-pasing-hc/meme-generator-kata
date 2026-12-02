"""Caption texts from the test cases of the tickets, shared by tests/ and e2e/."""

import pytest


@pytest.fixture
def pf1_text() -> str:
    """F3 PF1: 150 characters of ordinary words."""
    text = " ".join(["WHEN THE CODE WORKS"] * 7 + ["IN THE END"])
    assert len(text) == 150
    return text


@pytest.fixture
def pf2_text() -> str:
    """F3 PF2: a single word of 60 characters."""
    return "A" * 60

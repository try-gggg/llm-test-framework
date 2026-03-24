"""
Test fixtures for llm-test-framework.

make_state() is the canonical factory for building workflow final_state dicts in tests.
"""

import pytest


def make_state(**kwargs) -> dict:
    """
    Build a minimal workflow final_state dict.

    Default keys mirror the triage and all-code workflow schemas.
    Override any key by passing it as a keyword argument.

    Example:
        state = make_state(report="hello world", numbers=[1, 2, 3])
    """
    defaults = {
        "report": "This is a detailed issue report covering sql injection and memory cache problems.",
        "parsed_files": [
            {"path": "src/auth/login.py", "issues": []},
            {"path": "src/api/routes.py", "issues": []},
        ],
        "ranked_issues": [
            {"severity": "high", "description": "SQL injection in user lookup"},
        ],
        "numbers": [3, 1, 4, 1, 5, 9, 2, 6],
        "stats": {"min": 1, "max": 9, "mean": 3.875},
        "summary": "ClawTower is a modular workflow engine for AI agents.",
    }
    return {**defaults, **kwargs}


@pytest.fixture
def base_state() -> dict:
    """Pytest fixture returning the default make_state() result."""
    return make_state()

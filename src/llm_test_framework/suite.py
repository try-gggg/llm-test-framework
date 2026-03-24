"""
AssertionSuite: runs a collection of assertions against a workflow final_state.

Design contract:
- run() never raises — all assertion exceptions are caught and recorded as failures.
- All results are returned, regardless of individual pass/fail.
"""

import traceback
from typing import Any

from .assertion import Assertion, AssertionResult


class AssertionSuite:
    """Collects and runs a set of assertions against a workflow final_state."""

    def __init__(self, label: str, assertions: list[Assertion]) -> None:
        self._label = label
        self._assertions = assertions

    @property
    def label(self) -> str:
        return self._label

    def run(self, final_state: dict[str, Any]) -> list[AssertionResult]:
        """
        Run all assertions against final_state.

        Never raises. If an assertion itself raises (unexpected), it is recorded
        as a FAIL with the exception detail.

        Returns all results in order, including failures.
        """
        results: list[AssertionResult] = []
        for assertion in self._assertions:
            try:
                result = assertion.check(final_state)
            except Exception:
                # Defensive: should not happen for well-implemented assertions,
                # but guard against bugs in assertion implementations.
                result = AssertionResult(
                    name=assertion.name,
                    passed=False,
                    detail=f"assertion raised unexpectedly: {traceback.format_exc(limit=3)}",
                )
            results.append(result)
        return results

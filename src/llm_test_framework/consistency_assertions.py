"""
Consistency assertions for cross-run workflow output comparison.

KeywordOverlap: checks that two LLM outputs share enough topic keywords.
DictEquals:     checks that a deterministic code-node output dict is exact.

Both extend Assertion and never raise — always return AssertionResult.
"""

import re
from typing import Any

from .assertion import Assertion, AssertionResult


def _extract_keywords(text: str, min_length: int) -> set[str]:
    """
    Lowercase the text, strip punctuation, return words >= min_length.

    Uses a simple regex to strip non-alpha characters so punctuation
    attached to words (e.g. "leak." → "leak") is handled correctly.
    """
    words = re.findall(r"[a-z]+", text.lower())
    return {w for w in words if len(w) >= min_length}


class KeywordOverlap(Assertion):
    """
    Assert that two string state values share at least `min_overlap_ratio` of keywords.

    Used for cross-run consistency: two runs with the same input should produce
    outputs that mention the same topics.

    Args:
        key:               state key to compare (must be a string)
        other_value:       the reference string to compare against
        min_overlap_ratio: fraction of keywords from `other_value` that must appear
                           in state[key].  Default: 0.5 (50% overlap)
        min_length:        minimum word length to count as a keyword (filters stopwords).
                           Default: 4
    """

    def __init__(
        self,
        key: str,
        other_value: str,
        min_overlap_ratio: float = 0.5,
        min_length: int = 4,
    ) -> None:
        self._key = key
        self._other_value = other_value
        self._min_overlap_ratio = min_overlap_ratio
        self._min_length = min_length

    @property
    def name(self) -> str:
        return (
            f"key '{self._key}' keyword overlap >= {self._min_overlap_ratio:.0%} "
            f"(min_length={self._min_length})"
        )

    def check(self, state: dict[str, Any]) -> AssertionResult:
        # --- key must exist ---
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )

        value = state[self._key]

        # --- value must be a string ---
        if not isinstance(value, str):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected str for key '{self._key}', got {type(value).__name__}",
                actual=str(value)[:100],
            )

        # --- reference must be non-empty (guard against accidental empty ref) ---
        reference_keywords = _extract_keywords(self._other_value, self._min_length)
        if not reference_keywords:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail="reference string produced zero keywords (too short or no long words)",
                actual=repr(self._other_value[:100]),
            )

        output_keywords = _extract_keywords(value, self._min_length)
        intersection = reference_keywords & output_keywords
        ratio = len(intersection) / len(reference_keywords)

        passed = ratio >= self._min_overlap_ratio
        detail = (
            f"overlap={ratio:.2%} ({len(intersection)}/{len(reference_keywords)} keywords); "
            f"threshold={self._min_overlap_ratio:.0%}"
        )
        return AssertionResult(
            name=self.name,
            passed=passed,
            detail=detail,
            actual=str(value)[:100],
        )


class DictEquals(Assertion):
    """
    Assert that state[key] dict equals expected_dict exactly.

    Used for deterministic code node outputs (e.g. stats from all-code workflow).
    Comparison is equality (==), so key order does not matter.
    """

    def __init__(self, key: str, expected: dict) -> None:
        self._key = key
        self._expected = expected

    @property
    def name(self) -> str:
        return f"key '{self._key}' dict equals expected"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )

        value = state[self._key]

        if not isinstance(value, dict):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected dict for key '{self._key}', got {type(value).__name__}",
                actual=str(value)[:100],
            )

        if value == self._expected:
            return AssertionResult(
                name=self.name,
                passed=True,
                detail="dicts are equal",
                actual=str(value)[:100],
            )

        # Provide useful diff info
        missing_keys = set(self._expected) - set(value)
        extra_keys = set(value) - set(self._expected)
        wrong_values = {
            k: (value[k], self._expected[k])
            for k in self._expected
            if k in value and value[k] != self._expected[k]
        }
        parts = []
        if missing_keys:
            parts.append(f"missing keys: {sorted(missing_keys)}")
        if extra_keys:
            parts.append(f"extra keys: {sorted(extra_keys)}")
        if wrong_values:
            parts.append(f"wrong values: {wrong_values}")

        return AssertionResult(
            name=self.name,
            passed=False,
            detail="; ".join(parts) or "dicts not equal",
            actual=str(value)[:100],
        )

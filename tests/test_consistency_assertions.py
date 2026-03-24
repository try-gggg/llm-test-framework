"""
Tests for consistency_assertions: KeywordOverlap and DictEquals.

Covers:
  KeywordOverlap:
    - overlap above threshold  → pass
    - overlap below threshold  → fail
    - empty reference string   → fail
    - key missing from state   → fail

  DictEquals:
    - exact match              → pass
    - partial match (subset)   → fail
    - key missing from state   → fail
"""

import pytest

from llm_test_framework import DictEquals, KeywordOverlap


# ---------------------------------------------------------------------------
# KeywordOverlap
# ---------------------------------------------------------------------------

class TestKeywordOverlap:
    def test_overlap_above_threshold_passes(self):
        """State output shares most keywords with reference — should pass."""
        reference = "SQL injection memory leak cache authentication token"
        # Output repeats most of the content words (>= 4 chars)
        output = "The SQL injection vulnerability and memory leak in the cache are critical. Token auth also affected."
        state = {"report": output}
        result = KeywordOverlap("report", reference, min_overlap_ratio=0.5).check(state)
        assert result.passed, f"Expected pass but got: {result.detail}"

    def test_overlap_below_threshold_fails(self):
        """State output shares too few keywords — should fail."""
        reference = "authentication injection vulnerability severity critical memory"
        # Output talks about something completely different
        output = "The weather today is sunny and warm with a light breeze."
        state = {"report": output}
        result = KeywordOverlap("report", reference, min_overlap_ratio=0.5).check(state)
        assert not result.passed, "Expected fail but assertion passed"
        assert "overlap=" in result.detail

    def test_empty_reference_string_fails(self):
        """Empty reference produces zero keywords — should fail with clear detail."""
        state = {"report": "Some meaningful output about security issues."}
        result = KeywordOverlap("report", "", min_overlap_ratio=0.5).check(state)
        assert not result.passed
        assert "zero keywords" in result.detail

    def test_missing_key_fails(self):
        """Key not present in state — should fail with informative detail."""
        state = {"other_key": "irrelevant"}
        result = KeywordOverlap("report", "some reference text here", min_overlap_ratio=0.5).check(state)
        assert not result.passed
        assert "'report' not found" in result.detail

    def test_non_string_value_fails(self):
        """State key holds a non-string — should fail cleanly."""
        state = {"report": 42}
        result = KeywordOverlap("report", "some reference text here", min_overlap_ratio=0.5).check(state)
        assert not result.passed
        assert "expected str" in result.detail

    def test_exact_match_passes(self):
        """Identical strings → 100% overlap → always passes."""
        text = "injection memory cache authentication severity"
        state = {"report": text}
        result = KeywordOverlap("report", text, min_overlap_ratio=0.5).check(state)
        assert result.passed

    def test_custom_min_length_affects_keywords(self):
        """Setting min_length=7 filters out short words; a short reference → zero keywords."""
        # All reference words are <= 6 chars
        reference = "sql xss dos cache"
        state = {"report": "sql xss dos cache are issues"}
        result = KeywordOverlap("report", reference, min_overlap_ratio=0.5, min_length=7).check(state)
        # With min_length=7, "cache" (5 chars) is excluded, leaving zero keywords → fail
        assert not result.passed
        assert "zero keywords" in result.detail


# ---------------------------------------------------------------------------
# DictEquals
# ---------------------------------------------------------------------------

class TestDictEquals:
    def test_exact_match_passes(self):
        """Dict in state exactly matches expected — should pass."""
        expected = {"min": 1, "max": 9, "mean": 4.5}
        state = {"stats": {"min": 1, "max": 9, "mean": 4.5}}
        result = DictEquals("stats", expected).check(state)
        assert result.passed, f"Expected pass but got: {result.detail}"
        assert "equal" in result.detail

    def test_partial_match_fails(self):
        """State dict is missing a key compared to expected — should fail."""
        expected = {"min": 1, "max": 9, "mean": 4.5}
        state = {"stats": {"min": 1, "max": 9}}  # "mean" is missing
        result = DictEquals("stats", expected).check(state)
        assert not result.passed
        assert "missing" in result.detail.lower() or "mean" in result.detail

    def test_wrong_value_fails(self):
        """State dict has a different value for a matching key — should fail."""
        expected = {"min": 1, "max": 9, "mean": 4.5}
        state = {"stats": {"min": 1, "max": 9, "mean": 99.0}}
        result = DictEquals("stats", expected).check(state)
        assert not result.passed
        assert "wrong" in result.detail.lower() or "mean" in result.detail

    def test_missing_key_fails(self):
        """Key not present in state — should fail cleanly."""
        state = {"other_key": {}}
        result = DictEquals("stats", {"min": 1}).check(state)
        assert not result.passed
        assert "'stats' not found" in result.detail

    def test_non_dict_value_fails(self):
        """State key holds a non-dict — should fail cleanly."""
        state = {"stats": "not a dict"}
        result = DictEquals("stats", {"min": 1}).check(state)
        assert not result.passed
        assert "expected dict" in result.detail

    def test_extra_key_in_state_fails(self):
        """State dict has more keys than expected — should fail."""
        expected = {"min": 1, "max": 9}
        state = {"stats": {"min": 1, "max": 9, "mean": 4.5}}  # extra key
        result = DictEquals("stats", expected).check(state)
        assert not result.passed
        assert "extra" in result.detail.lower() or "mean" in result.detail

    def test_empty_dicts_equal(self):
        """Both expected and actual are empty — should pass."""
        state = {"stats": {}}
        result = DictEquals("stats", {}).check(state)
        assert result.passed

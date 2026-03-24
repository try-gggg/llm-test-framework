"""
Unit tests for all assertion types in llm-test-framework.

Coverage:
- Each assertion type: happy path + failure path
- ValueEquals with dot-notation (e.g. "stats.min")
- StrContainsAny case-insensitive and case-sensitive
- AssertionSuite.run() returns all results even when some fail
- Missing key in state → FAIL with clear detail (not a crash)
- LLMJudgeAssertion.check() raises NotImplementedError
"""

import pytest

from llm_test_framework import (
    AssertionResult,
    AssertionSuite,
    DictHasKeys,
    KeyIsDict,
    KeyIsList,
    KeyNonemptyStr,
    LLMJudgeAssertion,
    StrContainsAny,
    StrMinLength,
    ValueEquals,
)
from conftest import make_state


# ---------------------------------------------------------------------------
# KeyNonemptyStr
# ---------------------------------------------------------------------------


class TestKeyNonemptyStr:
    def test_pass_non_empty_string(self):
        state = make_state(report="hello world")
        r = KeyNonemptyStr("report").check(state)
        assert r.passed
        assert r.name == "key 'report' is non-empty string"
        assert r.actual  # has snippet

    def test_fail_empty_string(self):
        state = make_state(report="")
        r = KeyNonemptyStr("report").check(state)
        assert not r.passed
        assert "empty" in r.detail

    def test_fail_whitespace_only(self):
        state = make_state(report="   \n\t  ")
        r = KeyNonemptyStr("report").check(state)
        assert not r.passed

    def test_fail_missing_key(self):
        r = KeyNonemptyStr("nonexistent").check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_fail_non_string_value(self):
        state = make_state(report=42)
        r = KeyNonemptyStr("report").check(state)
        assert not r.passed
        assert "str" in r.detail


# ---------------------------------------------------------------------------
# KeyIsList
# ---------------------------------------------------------------------------


class TestKeyIsList:
    def test_pass_non_empty_list(self):
        state = make_state(numbers=[1, 2, 3])
        r = KeyIsList("numbers").check(state)
        assert r.passed

    def test_pass_min_len_satisfied(self):
        state = make_state(numbers=[1, 2, 3])
        r = KeyIsList("numbers", min_len=2).check(state)
        assert r.passed

    def test_pass_empty_list_no_min(self):
        state = make_state(numbers=[])
        r = KeyIsList("numbers").check(state)
        assert r.passed

    def test_fail_below_min_len(self):
        state = make_state(numbers=[1])
        r = KeyIsList("numbers", min_len=3).check(state)
        assert not r.passed
        assert "1 items" in r.detail
        assert "3" in r.detail

    def test_fail_not_a_list(self):
        state = make_state(numbers="not a list")
        r = KeyIsList("numbers").check(state)
        assert not r.passed
        assert "list" in r.detail

    def test_fail_missing_key(self):
        r = KeyIsList("missing").check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_name_includes_min_len(self):
        assert "min_len=5" in KeyIsList("items", min_len=5).name


# ---------------------------------------------------------------------------
# KeyIsDict
# ---------------------------------------------------------------------------


class TestKeyIsDict:
    def test_pass_dict(self):
        state = make_state(stats={"min": 1, "max": 9})
        r = KeyIsDict("stats").check(state)
        assert r.passed
        assert "dict" in r.detail

    def test_fail_not_dict(self):
        state = make_state(stats=[1, 2, 3])
        r = KeyIsDict("stats").check(state)
        assert not r.passed
        assert "list" in r.detail

    def test_fail_missing_key(self):
        r = KeyIsDict("missing").check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_pass_empty_dict(self):
        state = make_state(stats={})
        r = KeyIsDict("stats").check(state)
        assert r.passed


# ---------------------------------------------------------------------------
# DictHasKeys
# ---------------------------------------------------------------------------


class TestDictHasKeys:
    def test_pass_all_keys_present(self):
        state = make_state(stats={"min": 1, "max": 9, "mean": 5.0})
        r = DictHasKeys("stats", ["min", "max", "mean"]).check(state)
        assert r.passed
        assert r.name  # has name

    def test_fail_missing_required_key(self):
        state = make_state(stats={"min": 1, "max": 9})
        r = DictHasKeys("stats", ["min", "max", "mean"]).check(state)
        assert not r.passed
        assert "mean" in r.detail

    def test_fail_not_a_dict(self):
        state = make_state(stats="not a dict")
        r = DictHasKeys("stats", ["min"]).check(state)
        assert not r.passed

    def test_fail_missing_key(self):
        r = DictHasKeys("missing", ["a"]).check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_pass_superset(self):
        # dict has extra keys — still passes
        state = make_state(stats={"min": 1, "max": 9, "mean": 5.0, "extra": True})
        r = DictHasKeys("stats", ["min", "max"]).check(state)
        assert r.passed


# ---------------------------------------------------------------------------
# StrContainsAny
# ---------------------------------------------------------------------------


class TestStrContainsAny:
    def test_pass_case_insensitive_default(self):
        state = make_state(report="Found a SQL Injection vulnerability")
        r = StrContainsAny("report", ["sql", "injection"]).check(state)
        assert r.passed
        assert "sql" in r.detail.lower() or "injection" in r.detail.lower()

    def test_pass_case_sensitive_exact_match(self):
        state = make_state(report="SQL Injection found")
        r = StrContainsAny("report", ["SQL"], case_sensitive=True).check(state)
        assert r.passed

    def test_fail_case_sensitive_wrong_case(self):
        state = make_state(report="sql injection found")
        r = StrContainsAny("report", ["SQL"], case_sensitive=True).check(state)
        assert not r.passed

    def test_fail_none_found(self):
        state = make_state(report="everything is fine here")
        r = StrContainsAny("report", ["error", "fail", "crash"]).check(state)
        assert not r.passed
        assert "none of" in r.detail

    def test_fail_missing_key(self):
        r = StrContainsAny("missing", ["keyword"]).check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_fail_not_string(self):
        state = make_state(report=123)
        r = StrContainsAny("report", ["keyword"]).check(state)
        assert not r.passed

    def test_first_keyword_found_wins(self):
        state = make_state(report="memory leak detected")
        r = StrContainsAny("report", ["cache", "memory", "injection"]).check(state)
        assert r.passed
        assert "memory" in r.detail

    def test_name_contains_mode(self):
        assert "case-insensitive" in StrContainsAny("k", ["a"]).name
        assert "case-sensitive" in StrContainsAny("k", ["a"], case_sensitive=True).name


# ---------------------------------------------------------------------------
# StrMinLength
# ---------------------------------------------------------------------------


class TestStrMinLength:
    def test_pass_long_string(self):
        state = make_state(report="A" * 200)
        r = StrMinLength("report", 100).check(state)
        assert r.passed
        assert "200" in r.detail

    def test_pass_exactly_min(self):
        state = make_state(report="A" * 50)
        r = StrMinLength("report", 50).check(state)
        assert r.passed

    def test_fail_too_short(self):
        state = make_state(report="Short text")
        r = StrMinLength("report", 100).check(state)
        assert not r.passed
        assert "10" in r.detail  # length of "Short text"

    def test_fail_missing_key(self):
        r = StrMinLength("missing", 10).check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_fail_not_string(self):
        state = make_state(report=[1, 2, 3])
        r = StrMinLength("report", 1).check(state)
        assert not r.passed

    def test_strip_before_length_check(self):
        # Leading/trailing whitespace excluded from length
        state = make_state(report="   x   ")  # stripped = "x", length 1
        r = StrMinLength("report", 2).check(state)
        assert not r.passed


# ---------------------------------------------------------------------------
# ValueEquals (dot-notation)
# ---------------------------------------------------------------------------


class TestValueEquals:
    def test_pass_top_level_key(self):
        state = make_state(numbers=[1, 2, 3])
        r = ValueEquals("numbers", [1, 2, 3]).check(state)
        assert r.passed

    def test_pass_dot_notation(self):
        state = make_state(stats={"min": 1, "max": 9, "mean": 3.875})
        r = ValueEquals("stats.min", 1).check(state)
        assert r.passed

    def test_pass_dot_notation_max(self):
        state = make_state(stats={"min": 1, "max": 9, "mean": 3.875})
        r = ValueEquals("stats.max", 9).check(state)
        assert r.passed

    def test_fail_wrong_value(self):
        state = make_state(stats={"min": 1, "max": 9})
        r = ValueEquals("stats.min", 99).check(state)
        assert not r.passed
        assert "99" in r.detail

    def test_fail_missing_top_key(self):
        r = ValueEquals("missing", 1).check({})
        assert not r.passed
        assert "not found" in r.detail

    def test_fail_missing_nested_key(self):
        state = make_state(stats={"min": 1})
        r = ValueEquals("stats.max", 9).check(state)
        assert not r.passed
        assert "max" in r.detail

    def test_fail_non_dict_intermediate(self):
        # stats is a list, not a dict — dot path traversal fails
        state = make_state(stats=[1, 2, 3])
        r = ValueEquals("stats.min", 1).check(state)
        assert not r.passed

    def test_name_shows_path_and_expected(self):
        assert "'stats.min'" in ValueEquals("stats.min", 1).name
        assert "1" in ValueEquals("stats.min", 1).name

    def test_deep_nesting(self):
        state = {"a": {"b": {"c": 42}}}
        r = ValueEquals("a.b.c", 42).check(state)
        assert r.passed


# ---------------------------------------------------------------------------
# AssertionSuite
# ---------------------------------------------------------------------------


class TestAssertionSuite:
    def test_all_pass(self):
        state = make_state()
        suite = AssertionSuite("test-suite", [
            KeyNonemptyStr("report"),
            KeyIsList("numbers", min_len=1),
            KeyIsDict("stats"),
        ])
        results = suite.run(state)
        assert len(results) == 3
        assert all(r.passed for r in results)

    def test_returns_all_results_even_when_some_fail(self):
        state = make_state(report="", numbers=[])  # report fails
        suite = AssertionSuite("mixed", [
            KeyNonemptyStr("report"),        # FAIL
            KeyIsList("numbers"),            # PASS (min_len=0)
            KeyIsDict("stats"),              # PASS
        ])
        results = suite.run(state)
        assert len(results) == 3
        # All results returned, not short-circuited
        assert results[0].passed is False
        assert results[1].passed is True
        assert results[2].passed is True

    def test_label_property(self):
        suite = AssertionSuite("my-label", [])
        assert suite.label == "my-label"

    def test_empty_assertions(self):
        suite = AssertionSuite("empty", [])
        results = suite.run(make_state())
        assert results == []

    def test_suite_does_not_raise_on_bad_state(self):
        suite = AssertionSuite("safe", [
            KeyNonemptyStr("missing_key"),
            KeyIsList("also_missing"),
        ])
        # Should not raise even with completely empty state
        results = suite.run({})
        assert len(results) == 2
        assert all(not r.passed for r in results)

    def test_all_fail_still_returns_results(self):
        suite = AssertionSuite("all-fail", [
            KeyNonemptyStr("nope"),
            KeyIsList("nope"),
            ValueEquals("nope.deep", 1),
        ])
        results = suite.run({})
        assert len(results) == 3
        assert all(not r.passed for r in results)


# ---------------------------------------------------------------------------
# LLMJudgeAssertion
# ---------------------------------------------------------------------------


class TestLLMJudgeAssertion:
    def test_raises_not_implemented(self):
        judge = LLMJudgeAssertion("report", "Output should be professional")
        with pytest.raises(NotImplementedError):
            judge.check(make_state())

    def test_name_includes_key_and_criteria(self):
        judge = LLMJudgeAssertion("report", "Should be concise and professional")
        assert "report" in judge.name
        assert "Should be concise" in judge.name

    def test_name_truncates_long_criteria(self):
        long_criteria = "A" * 100
        judge = LLMJudgeAssertion("report", long_criteria)
        assert len(judge.name) < len(long_criteria) + 50  # truncated


# ---------------------------------------------------------------------------
# AssertionResult model
# ---------------------------------------------------------------------------


class TestAssertionResult:
    def test_model_defaults(self):
        r = AssertionResult(name="test", passed=True, detail="ok")
        assert r.actual == ""

    def test_model_with_actual(self):
        r = AssertionResult(name="test", passed=False, detail="fail", actual="abc")
        assert r.actual == "abc"

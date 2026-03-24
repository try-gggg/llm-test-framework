"""
Concrete keyword-based assertions for workflow final_state inspection.

All classes extend Assertion and return AssertionResult — never raise.
Each includes an 'actual' snippet (first 100 chars) for debugging.
"""

from typing import Any

from .assertion import Assertion, AssertionResult


def _get_actual_snippet(value: Any) -> str:
    """Return first 100 chars of str(value) for debugging."""
    return str(value)[:100]


def _resolve_dot_path(state: dict[str, Any], key_path: str) -> tuple[bool, Any, str]:
    """
    Resolve a dot-notation key path against a nested dict.

    Returns (found: bool, value: Any, error_detail: str).
    """
    parts = key_path.split(".")
    current: Any = state
    for part in parts:
        if not isinstance(current, dict):
            return False, None, f"expected dict at '{part}', got {type(current).__name__}"
        if part not in current:
            return False, None, f"key '{part}' not found"
        current = current[part]
    return True, current, ""


class KeyNonemptyStr(Assertion):
    """Assert that state[key] is a non-empty string after strip()."""

    def __init__(self, key: str) -> None:
        self._key = key

    @property
    def name(self) -> str:
        return f"key '{self._key}' is non-empty string"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )
        value = state[self._key]
        if not isinstance(value, str):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected str, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        if not value.strip():
            return AssertionResult(
                name=self.name,
                passed=False,
                detail="string is empty or whitespace-only",
                actual=repr(value),
            )
        return AssertionResult(
            name=self.name,
            passed=True,
            detail=f"non-empty string, length={len(value.strip())}",
            actual=_get_actual_snippet(value),
        )


class KeyIsList(Assertion):
    """Assert that state[key] is a list with >= min_len items."""

    def __init__(self, key: str, min_len: int = 0) -> None:
        self._key = key
        self._min_len = min_len

    @property
    def name(self) -> str:
        return f"key '{self._key}' is list (min_len={self._min_len})"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )
        value = state[self._key]
        if not isinstance(value, list):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected list, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        length = len(value)
        if length < self._min_len:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"list has {length} items, expected >= {self._min_len}",
                actual=_get_actual_snippet(value),
            )
        return AssertionResult(
            name=self.name,
            passed=True,
            detail=f"list with {length} items",
            actual=_get_actual_snippet(value),
        )


class KeyIsDict(Assertion):
    """Assert that state[key] is a dict."""

    def __init__(self, key: str) -> None:
        self._key = key

    @property
    def name(self) -> str:
        return f"key '{self._key}' is dict"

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
                detail=f"expected dict, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        return AssertionResult(
            name=self.name,
            passed=True,
            detail=f"dict with {len(value)} keys",
            actual=_get_actual_snippet(value),
        )


class DictHasKeys(Assertion):
    """Assert that state[key] is a dict containing all required_keys."""

    def __init__(self, key: str, required_keys: list[str]) -> None:
        self._key = key
        self._required_keys = required_keys

    @property
    def name(self) -> str:
        keys_str = ", ".join(repr(k) for k in self._required_keys)
        return f"key '{self._key}' dict has keys [{keys_str}]"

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
                detail=f"expected dict, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        missing = [k for k in self._required_keys if k not in value]
        if missing:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"missing keys: {missing}",
                actual=_get_actual_snippet(list(value.keys())),
            )
        return AssertionResult(
            name=self.name,
            passed=True,
            detail=f"all required keys present: {self._required_keys}",
            actual=_get_actual_snippet(list(value.keys())),
        )


class StrContainsAny(Assertion):
    """Assert that state[key] contains at least one of the given keywords."""

    def __init__(self, key: str, keywords: list[str], case_sensitive: bool = False) -> None:
        self._key = key
        self._keywords = keywords
        self._case_sensitive = case_sensitive

    @property
    def name(self) -> str:
        kws = ", ".join(repr(k) for k in self._keywords[:3])
        suffix = "..." if len(self._keywords) > 3 else ""
        mode = "case-sensitive" if self._case_sensitive else "case-insensitive"
        return f"key '{self._key}' contains any of [{kws}{suffix}] ({mode})"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )
        value = state[self._key]
        if not isinstance(value, str):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected str, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        haystack = value if self._case_sensitive else value.lower()
        for keyword in self._keywords:
            needle = keyword if self._case_sensitive else keyword.lower()
            if needle in haystack:
                return AssertionResult(
                    name=self.name,
                    passed=True,
                    detail=f"found keyword {repr(keyword)}",
                    actual=_get_actual_snippet(value),
                )
        return AssertionResult(
            name=self.name,
            passed=False,
            detail=f"none of {self._keywords} found in string",
            actual=_get_actual_snippet(value),
        )


class StrMinLength(Assertion):
    """Assert that len(state[key].strip()) >= min_length."""

    def __init__(self, key: str, min_length: int) -> None:
        self._key = key
        self._min_length = min_length

    @property
    def name(self) -> str:
        return f"key '{self._key}' string length >= {self._min_length}"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"key '{self._key}' not found in state",
            )
        value = state[self._key]
        if not isinstance(value, str):
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"expected str, got {type(value).__name__}",
                actual=_get_actual_snippet(value),
            )
        length = len(value.strip())
        if length < self._min_length:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"string length {length} < {self._min_length}",
                actual=_get_actual_snippet(value),
            )
        return AssertionResult(
            name=self.name,
            passed=True,
            detail=f"string length {length} >= {self._min_length}",
            actual=_get_actual_snippet(value),
        )


class ValueEquals(Assertion):
    """
    Assert that the value at a dot-notation key path equals the expected value.

    Example: ValueEquals("stats.min", 1) checks state["stats"]["min"] == 1.
    """

    def __init__(self, key_path: str, expected: Any) -> None:
        self._key_path = key_path
        self._expected = expected

    @property
    def name(self) -> str:
        return f"'{self._key_path}' == {repr(self._expected)}"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        found, value, error_detail = _resolve_dot_path(state, self._key_path)
        if not found:
            return AssertionResult(
                name=self.name,
                passed=False,
                detail=f"path '{self._key_path}': {error_detail}",
            )
        if value == self._expected:
            return AssertionResult(
                name=self.name,
                passed=True,
                detail=f"value equals {repr(self._expected)}",
                actual=_get_actual_snippet(value),
            )
        return AssertionResult(
            name=self.name,
            passed=False,
            detail=f"expected {repr(self._expected)}, got {repr(value)}",
            actual=_get_actual_snippet(value),
        )

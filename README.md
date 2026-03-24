# llm-test-framework

Behavioral assertion framework for ClawTower LLM workflow outputs.

## Overview

`llm-test-framework` provides a composable set of assertions for verifying the `final_state`
produced by a ClawTower workflow run. Assertions are declarative, never raise, and always
return an `AssertionResult` with a human-readable detail string.

Designed for use in ST-8 (behavioral correctness) and ST-9 (cross-run consistency) of the
ClawTower system test suite, but usable standalone against any dict-shaped workflow output.

## Installation

```bash
pip install -e .
```

Or, from the ClawTower meta-repo root:

```bash
pip install -e llm-test-framework/
```

## Quick Usage

```python
from llm_test_framework import (
    AssertionSuite,
    KeyNonemptyStr,
    KeyIsList,
    KeyIsDict,
    DictHasKeys,
    StrContainsAny,
    StrMinLength,
    ValueEquals,
    KeywordOverlap,
    DictEquals,
)

suite = AssertionSuite("triage", [
    KeyIsDict("parsed_files"),
    DictHasKeys("parsed_files", ["py_files"]),
    KeyIsList("ranked_issues", min_len=1),
    KeyNonemptyStr("report"),
    StrMinLength("report", 500),
    StrContainsAny("report", ["issue", "severity", "sql", "injection"]),
])

results = suite.run(final_state)
for r in results:
    status = "PASS" if r.passed else "FAIL"
    print(f"{status}  {r.name}: {r.detail}")
```

## Assertion Types

All assertions extend the `Assertion` ABC and implement a single `check(state: dict) -> AssertionResult` method. They never raise — failures are captured in `AssertionResult.passed = False`.

### Structural Assertions

| Class | Parameters | Description |
|-------|-----------|-------------|
| `KeyNonemptyStr(key)` | `key: str` | `state[key]` is a non-empty string |
| `KeyIsList(key, min_len=0)` | `key: str`, `min_len: int` | `state[key]` is a list with at least `min_len` items |
| `KeyIsDict(key)` | `key: str` | `state[key]` is a dict |
| `DictHasKeys(key, required_keys)` | `key: str`, `required_keys: list[str]` | `state[key]` is a dict containing all `required_keys` |

### String Content Assertions

| Class | Parameters | Description |
|-------|-----------|-------------|
| `StrContainsAny(key, keywords, case_sensitive=False)` | `key: str`, `keywords: list[str]`, `case_sensitive: bool` | `state[key]` contains at least one keyword from the list |
| `StrMinLength(key, min_length)` | `key: str`, `min_length: int` | `state[key]` has at least `min_length` characters |

### Value Equality Assertions

| Class | Parameters | Description |
|-------|-----------|-------------|
| `ValueEquals(key_path, expected)` | `key_path: str` (dot-notation), `expected: Any` | Resolves dot-notation path in `state` and checks equality. E.g. `ValueEquals("stats.min", 1)` checks `state["stats"]["min"] == 1` |

### Cross-Run Consistency Assertions

Used in ST-9 to compare a second workflow run against the first.

| Class | Parameters | Description |
|-------|-----------|-------------|
| `KeywordOverlap(key, other_value, min_overlap_ratio=0.5, min_length=4)` | `key: str`, `other_value: str`, `min_overlap_ratio: float`, `min_length: int` | Extracts keywords (words >= `min_length`) from both strings; PASS if the overlap ratio >= `min_overlap_ratio`. Used for LLM string outputs where exact equality is not expected. |
| `DictEquals(key, expected)` | `key: str`, `expected: dict` | `state[key]` dict equals `expected` exactly (key order ignored). Used for deterministic code-node outputs. |

### Future: LLM-as-Judge

| Class | Parameters | Description |
|-------|-----------|-------------|
| `LLMJudgeAssertion(key, criteria)` | `key: str`, `criteria: str` | Stub. Always raises `NotImplementedError`. Future: will call an LLM to evaluate `state[key]` against a natural-language `criteria` string. |

## AssertionResult

Every `check()` call returns an `AssertionResult`:

```python
class AssertionResult(BaseModel):
    name: str          # assertion description
    passed: bool       # True = PASS, False = FAIL
    detail: str        # human-readable reason
    actual: str = ""   # truncated actual value (optional, for debugging)
```

`AssertionSuite.run(state)` returns `list[AssertionResult]` and never raises.

## Architecture

```
src/llm_test_framework/
  assertion.py              — Abstract Assertion base class + AssertionResult model
  keyword_assertions.py     — KeyNonemptyStr, KeyIsList, KeyIsDict, DictHasKeys,
                              StrContainsAny, StrMinLength, ValueEquals
  consistency_assertions.py — KeywordOverlap, DictEquals (cross-run ST-9 assertions)
  llm_judge.py              — LLMJudgeAssertion stub (raises NotImplementedError)
  suite.py                  — AssertionSuite: collects and runs assertions, never raises
  __init__.py               — Public API exports
```

## How to Extend

Subclass `Assertion` and implement the `name` property and `check` method:

```python
from llm_test_framework.assertion import Assertion, AssertionResult
from typing import Any

class KeyIsPositiveInt(Assertion):
    def __init__(self, key: str) -> None:
        self._key = key

    @property
    def name(self) -> str:
        return f"key '{self._key}' is a positive integer"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        if self._key not in state:
            return AssertionResult(
                name=self.name, passed=False,
                detail=f"key '{self._key}' not found in state",
            )
        value = state[self._key]
        passed = isinstance(value, int) and value > 0
        return AssertionResult(
            name=self.name,
            passed=passed,
            detail=f"value={value!r}" if not passed else "ok",
            actual=str(value),
        )
```

Then use it in any `AssertionSuite`:

```python
suite = AssertionSuite("my-workflow", [
    KeyIsPositiveInt("retry_count"),
])
```

## Standalone Assertion Runner

To run assertions against a saved `final_state` JSON without re-executing the workflow:

```bash
python3 tests/run_llm_assertions.py --state-file /path/to/state.json --scenario triage
python3 tests/run_llm_assertions.py --list-scenarios
```

See the ClawTower meta-repo `tests/run_llm_assertions.py` for the full CLI.

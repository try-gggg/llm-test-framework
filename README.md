# llm-test-framework

Behavioral assertion framework for ClawTower LLM workflow outputs.

## Overview

`llm-test-framework` provides a composable set of assertions for verifying the `final_state`
produced by a ClawTower workflow run. Assertions are declarative, never raise, and always
return an `AssertionResult` with a human-readable detail string.

## Installation

```bash
pip install -e .
```

## Usage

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
)

suite = AssertionSuite("my-workflow", [
    KeyIsList("items", min_len=1),
    KeyNonemptyStr("report"),
    StrMinLength("report", 100),
    StrContainsAny("report", ["error", "warning"]),
])

results = suite.run(final_state)
for r in results:
    print(f"{'PASS' if r.passed else 'FAIL'}  {r.name}: {r.detail}")
```

## Assertion Types

| Class | Description |
|---|---|
| `KeyNonemptyStr(key)` | `state[key]` is a non-empty string |
| `KeyIsList(key, min_len=0)` | `state[key]` is a list with at least `min_len` items |
| `KeyIsDict(key)` | `state[key]` is a dict |
| `DictHasKeys(key, required_keys)` | `state[key]` is a dict with all required keys |
| `StrContainsAny(key, keywords, case_sensitive=False)` | `state[key]` contains at least one keyword |
| `StrMinLength(key, min_length)` | `state[key]` has at least `min_length` characters |
| `ValueEquals(key_path, expected)` | dot-notation path equals expected value |
| `LLMJudgeAssertion(key, criteria)` | Future: LLM-as-judge (raises `NotImplementedError`) |

## Architecture

- `assertion.py` — Abstract `Assertion` base class + `AssertionResult` model
- `keyword_assertions.py` — Concrete keyword/structural assertion implementations
- `llm_judge.py` — Stub for future LLM-as-judge assertion
- `suite.py` — `AssertionSuite`: collects and runs assertions, never raises

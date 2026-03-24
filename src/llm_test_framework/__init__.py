"""
llm-test-framework: Behavioral assertion framework for ClawTower LLM workflow outputs.

Public API:
    AssertionSuite       - Runs a collection of assertions against workflow final_state
    Assertion            - Abstract base class for all assertions
    AssertionResult      - Pydantic model for assertion outcomes

    KeyNonemptyStr       - state[key] is a non-empty string
    KeyIsList            - state[key] is a list with optional min_len
    KeyIsDict            - state[key] is a dict
    DictHasKeys          - state[key] dict contains all required_keys
    StrContainsAny       - state[key] string contains at least one keyword
    StrMinLength         - state[key] string length >= min_length
    ValueEquals          - dot-notation path equals expected value

    KeywordOverlap       - cross-run LLM output consistency (keyword overlap ratio)
    DictEquals           - cross-run deterministic dict output exact match

    LLMJudgeAssertion    - Future LLM-as-judge assertion (raises NotImplementedError)
"""

from .assertion import Assertion, AssertionResult
from .consistency_assertions import DictEquals, KeywordOverlap
from .keyword_assertions import (
    DictHasKeys,
    KeyIsDict,
    KeyIsList,
    KeyNonemptyStr,
    StrContainsAny,
    StrMinLength,
    ValueEquals,
)
from .llm_judge import LLMJudgeAssertion
from .suite import AssertionSuite

__all__ = [
    "AssertionSuite",
    "Assertion",
    "AssertionResult",
    "KeyNonemptyStr",
    "KeyIsList",
    "KeyIsDict",
    "DictHasKeys",
    "StrContainsAny",
    "StrMinLength",
    "ValueEquals",
    "KeywordOverlap",
    "DictEquals",
    "LLMJudgeAssertion",
]

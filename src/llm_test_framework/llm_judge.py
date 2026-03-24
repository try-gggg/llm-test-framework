"""
LLM-as-judge assertion stub.

Future implementation: validate LLM output using a second LLM call as judge.
Not yet implemented — raises NotImplementedError on check().
"""

from typing import Any

from .assertion import Assertion, AssertionResult


class LLMJudgeAssertion(Assertion):
    """
    Future: validates LLM output using a second LLM call as judge.
    Not yet implemented — raises NotImplementedError on check().

    Implementation plan:
      - Inject a Spawner at construction time
      - Build a judge prompt combining the criteria and actual state value
      - Call spawner.run_once() with the judge prompt
      - Parse the judge's response for a PASS/FAIL verdict
    """

    def __init__(self, key: str, criteria: str) -> None:
        self._key = key
        self._criteria = criteria

    @property
    def name(self) -> str:
        return f"llm-judge '{self._key}': {self._criteria[:50]}"

    def check(self, state: dict[str, Any]) -> AssertionResult:
        raise NotImplementedError(
            "LLMJudgeAssertion is not yet implemented. "
            "Implement by injecting a Spawner and calling run_once() with a judge prompt."
        )

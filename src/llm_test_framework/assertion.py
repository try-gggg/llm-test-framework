"""
Abstract base for all workflow state assertions.

Design contract:
- Assertion.check() NEVER raises — always returns AssertionResult.
- AssertionResult.actual holds a debug snippet (first 100 chars of actual value).
"""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel


class AssertionResult(BaseModel):
    name: str
    passed: bool
    detail: str
    actual: str = ""  # snippet of actual value for debugging


class Assertion(ABC):
    """Base interface for all test assertions against workflow final_state."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable assertion name."""

    @abstractmethod
    def check(self, state: dict[str, Any]) -> AssertionResult:
        """Evaluate assertion against the workflow final state. Never raises."""

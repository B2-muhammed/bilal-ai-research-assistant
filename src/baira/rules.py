"""Rule representation for BAIRA's knowledge-based reasoning."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Condition:
    """A condition that must match a knowledge-base fact."""

    fact_name: str
    expected_value: Any

    def __post_init__(self) -> None:
        if not isinstance(self.fact_name, str) or not self.fact_name.strip():
            raise ValueError("Condition fact_name cannot be empty.")


@dataclass(frozen=True)
class Rule:
    """A rule containing conditions and a conclusion."""

    rule_id: str
    description: str
    conditions: tuple[Condition, ...]
    conclusion_name: str
    conclusion_value: Any
    revision: str | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.rule_id, str) or not self.rule_id.strip():
            raise ValueError("Rule ID cannot be empty.")

        if not isinstance(self.description, str) or not self.description.strip():
            raise ValueError("Rule description cannot be empty.")

        if not isinstance(self.conditions, tuple) or not self.conditions:
            raise ValueError("A rule must contain at least one condition.")

        if not all(isinstance(condition, Condition) for condition in self.conditions):
            raise TypeError("All rule conditions must be Condition instances.")

        if not isinstance(self.conclusion_name, str) or not self.conclusion_name.strip():
            raise ValueError("Conclusion name cannot be empty.")

        if self.revision is not None:
            if not isinstance(self.revision, str):
                raise TypeError("Rule revision must be a string or None.")
            if not self.revision.strip():
                raise ValueError("Rule revision cannot be empty.")

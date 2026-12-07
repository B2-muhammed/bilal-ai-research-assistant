"""Deterministic inference engine for BAIRA."""

from dataclasses import dataclass

from baira.knowledge import Fact, KnowledgeBase
from baira.rules import Rule


@dataclass(frozen=True)
class InferenceResult:
    """Record the outcome of evaluating a rule."""

    rule_id: str
    fired: bool
    conclusion: Fact | None
    supporting_facts: tuple[Fact, ...]
    explanation: str


class InferenceEngine:
    """Evaluate knowledge-based rules against available facts."""

    def __init__(self, knowledge_base: KnowledgeBase):
        if not isinstance(knowledge_base, KnowledgeBase):
            raise TypeError("Expected a KnowledgeBase instance.")

        self.knowledge_base = knowledge_base
        self.rules: list[Rule] = []

    def add_rule(self, rule: Rule) -> None:
        """Register a rule for inference."""

        if not isinstance(rule, Rule):
            raise TypeError("Expected a Rule instance.")

        if any(existing.rule_id == rule.rule_id for existing in self.rules):
            raise ValueError(f"Duplicate rule ID: {rule.rule_id}")

        self.rules.append(rule)

    def run(self) -> list[InferenceResult]:
        """Evaluate registered rules against available facts."""

        results = []

        for rule in self.rules:
            supporting_facts = []
            all_conditions_match = True

            for condition in rule.conditions:
                matches = [
                    fact
                    for fact in self.knowledge_base.find_fact(
                        condition.fact_name
                    )
                    if type(fact.value) is type(condition.expected_value)
                    and fact.value == condition.expected_value
                ]

                if not matches:
                    all_conditions_match = False
                    break

                supporting_facts.extend(matches)

            if all_conditions_match:
                conclusion = Fact(
                    name=rule.conclusion_name,
                    value=rule.conclusion_value,
                    source=f"rule:{rule.rule_id}",
                )

                explanation = (
                    f"Rule {rule.rule_id} fired because all "
                    "conditions matched."
                )
            else:
                conclusion = None

                explanation = (
                    f"Rule {rule.rule_id} did not fire because "
                    "one or more conditions did not match."
                )

            results.append(
                InferenceResult(
                    rule_id=rule.rule_id,
                    fired=all_conditions_match,
                    conclusion=conclusion,
                    supporting_facts=tuple(supporting_facts),
                    explanation=explanation,
                )
            )

        return results

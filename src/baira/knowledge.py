"""Knowledge representation for BAIRA."""

from dataclasses import dataclass
from typing import Any


@dataclass
class Fact:
    """A fact with its source provenance."""

    name: str
    value: Any
    source: str


class KnowledgeBase:
    """Store and retrieve structured knowledge."""

    def __init__(self):
        self.facts: list[Fact] = []

    def add_fact(self, fact: Fact) -> None:
        if not isinstance(fact, Fact):
            raise TypeError("Expected a Fact instance.")

        if not fact.name.strip():
            raise ValueError("Fact name cannot be empty.")

        if not fact.source.strip():
            raise ValueError("Fact source cannot be empty.")

        self.facts.append(fact)

    def get_facts(self) -> list[Fact]:
        return list(self.facts)

    def find_fact(self, name: str) -> list[Fact]:
        return [
            fact for fact in self.facts
            if fact.name == name
        ]

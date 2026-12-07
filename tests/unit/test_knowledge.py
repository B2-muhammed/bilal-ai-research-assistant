import pytest

from baira.knowledge import Fact, KnowledgeBase


def test_add_and_retrieve_fact():
    kb = KnowledgeBase()

    fact = Fact(
        name="tests_present",
        value=True,
        source="sample_repository"
    )

    kb.add_fact(fact)

    results = kb.find_fact("tests_present")

    assert len(results) == 1
    assert results[0].value is True
    assert results[0].source == "sample_repository"


def test_reject_invalid_fact_type():
    kb = KnowledgeBase()

    with pytest.raises(TypeError):
        kb.add_fact("invalid")


def test_reject_empty_fact_name():
    kb = KnowledgeBase()

    fact = Fact(
        name=" ",
        value=True,
        source="test_source"
    )

    with pytest.raises(ValueError):
        kb.add_fact(fact)


def test_reject_empty_fact_source():
    kb = KnowledgeBase()

    fact = Fact(
        name="tests_present",
        value=True,
        source=""
    )

    with pytest.raises(ValueError):
        kb.add_fact(fact)


def test_find_nonexistent_fact():
    kb = KnowledgeBase()

    assert kb.find_fact("unknown") == []


def test_get_facts_returns_copy():
    kb = KnowledgeBase()

    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    returned_facts = kb.get_facts()
    returned_facts.clear()

    assert len(kb.get_facts()) == 1

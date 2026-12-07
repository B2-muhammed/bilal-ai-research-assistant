
import pytest

from baira.inference import InferenceEngine
from baira.knowledge import Fact, KnowledgeBase
from baira.rules import Condition, Rule


def create_rule(
    rule_id="R001",
    conditions=None,
    conclusion_name="repository_ready",
    conclusion_value=True,
):
    if conditions is None:
        conditions = (
            Condition("tests_present", True),
        )

    return Rule(
        rule_id=rule_id,
        description="Check repository readiness",
        conditions=conditions,
        conclusion_name=conclusion_name,
        conclusion_value=conclusion_value,
    )


def test_create_inference_engine():
    kb = KnowledgeBase()
    engine = InferenceEngine(kb)

    assert engine.knowledge_base is kb
    assert engine.rules == []


def test_reject_invalid_knowledge_base():
    with pytest.raises(TypeError):
        InferenceEngine("invalid")


def test_register_valid_rule():
    engine = InferenceEngine(KnowledgeBase())
    rule = create_rule()

    engine.add_rule(rule)

    assert len(engine.rules) == 1
    assert engine.rules[0] is rule


def test_reject_invalid_rule_type():
    engine = InferenceEngine(KnowledgeBase())

    with pytest.raises(TypeError):
        engine.add_rule("invalid")


def test_reject_duplicate_rule_id():
    engine = InferenceEngine(KnowledgeBase())

    engine.add_rule(create_rule())

    with pytest.raises(ValueError):
        engine.add_rule(create_rule())


def test_rule_fires_when_condition_matches():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    results = engine.run()

    assert len(results) == 1
    assert results[0].fired is True
    assert results[0].conclusion.value is True


def test_rule_does_not_fire_when_fact_is_missing():
    engine = InferenceEngine(KnowledgeBase())
    engine.add_rule(create_rule())

    results = engine.run()

    assert results[0].fired is False
    assert results[0].conclusion is None


def test_rule_does_not_fire_when_value_mismatches():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", False, "test_source")
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    results = engine.run()

    assert results[0].fired is False
    assert results[0].conclusion is None


def test_all_conditions_must_match():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    conditions = (
        Condition("tests_present", True),
        Condition("documentation_present", True),
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule(conditions=conditions))

    results = engine.run()

    assert results[0].fired is False


def test_supporting_facts_are_recorded():
    kb = KnowledgeBase()
    fact = Fact("tests_present", True, "test_source")
    kb.add_fact(fact)

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    results = engine.run()

    assert results[0].supporting_facts == (fact,)


def test_conclusion_has_rule_provenance():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule(rule_id="R010"))

    results = engine.run()

    assert results[0].conclusion.source == "rule:R010"


def test_explanation_is_recorded():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    results = engine.run()

    assert "R001" in results[0].explanation
    assert "fired" in results[0].explanation


def test_inference_does_not_modify_knowledge_base():
    kb = KnowledgeBase()
    kb.add_fact(
        Fact("tests_present", True, "test_source")
    )

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    engine.run()

    assert len(kb.get_facts()) == 1
    assert kb.find_fact("repository_ready") == []


def test_multiple_matching_facts_are_recorded():
    kb = KnowledgeBase()

    fact_one = Fact(
        "tests_present",
        True,
        "source_one",
    )
    fact_two = Fact(
        "tests_present",
        True,
        "source_two",
    )

    kb.add_fact(fact_one)
    kb.add_fact(fact_two)

    engine = InferenceEngine(kb)
    engine.add_rule(create_rule())

    results = engine.run()

    assert results[0].fired is True
    assert results[0].supporting_facts == (
        fact_one,
        fact_two,
    )

    assert len(kb.get_facts()) == 2
    assert kb.find_fact("repository_ready") == []


def test_run_without_rules_returns_empty_list():
    engine = InferenceEngine(KnowledgeBase())

    assert engine.run() == []


@pytest.mark.parametrize(
    ("fact_value", "expected_value"),
    [
        pytest.param(True, 1, id="true-fact-int-condition"),
        pytest.param(1, True, id="int-fact-true-condition"),
        pytest.param(False, 0, id="false-fact-int-condition"),
        pytest.param(0, False, id="int-fact-false-condition"),
    ],
)
def test_rule_does_not_fire_for_equal_values_of_different_types(
    fact_value, expected_value
):
    kb = KnowledgeBase()
    kb.add_fact(Fact("tests_present", fact_value, "test_source"))

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            conditions=(Condition("tests_present", expected_value),)
        )
    )

    results = engine.run()

    assert results[0].fired is False
    assert results[0].conclusion is None


@pytest.mark.parametrize(
    ("fact_value", "expected_value"),
    [
        pytest.param(True, True, id="bool"),
        pytest.param(1, 1, id="int"),
        pytest.param(1.0, 1.0, id="float"),
        pytest.param("x", "x", id="str"),
    ],
)
def test_rule_fires_for_equal_values_of_the_same_type(
    fact_value, expected_value
):
    kb = KnowledgeBase()
    kb.add_fact(Fact("tests_present", fact_value, "test_source"))

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            conditions=(Condition("tests_present", expected_value),)
        )
    )

    results = engine.run()

    assert results[0].fired is True
    assert results[0].conclusion is not None

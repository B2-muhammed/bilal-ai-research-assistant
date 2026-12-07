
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


def test_multiple_registered_rules_preserve_registration_order():
    kb = KnowledgeBase()
    kb.add_fact(Fact("tests_present", True, "test_source"))
    kb.add_fact(Fact("documentation_present", True, "test_source"))

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R003",
            conditions=(Condition("documentation_present", True),),
            conclusion_name="documentation_ready",
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="tests_ready",
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("documentation_present", True),),
            conclusion_name="docs_verified",
        )
    )

    results = engine.run()

    assert [result.rule_id for result in results] == ["R003", "R001", "R002"]


def test_multiple_rules_fire_independently():
    kb = KnowledgeBase()
    tests_fact = Fact("tests_present", True, "test_source")
    docs_fact = Fact("documentation_present", True, "docs_source")
    kb.add_fact(tests_fact)
    kb.add_fact(docs_fact)

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="tests_ready",
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("documentation_present", True),),
            conclusion_name="documentation_ready",
        )
    )

    results = engine.run()

    assert [result.rule_id for result in results] == ["R001", "R002"]
    assert [result.fired for result in results] == [True, True]

    first_conclusion = results[0].conclusion
    second_conclusion = results[1].conclusion
    assert first_conclusion is not None
    assert second_conclusion is not None

    assert (
        first_conclusion.name,
        first_conclusion.value,
        first_conclusion.source,
    ) == ("tests_ready", True, "rule:R001")
    assert (
        second_conclusion.name,
        second_conclusion.value,
        second_conclusion.source,
    ) == ("documentation_ready", True, "rule:R002")
    assert results[0].supporting_facts == (tests_fact,)
    assert results[1].supporting_facts == (docs_fact,)


def test_firing_rule_does_not_prevent_later_non_firing_rule_evaluation():
    kb = KnowledgeBase()
    tests_fact = Fact("tests_present", True, "test_source")
    kb.add_fact(tests_fact)

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="tests_ready",
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("documentation_present", True),),
            conclusion_name="documentation_ready",
        )
    )

    results = engine.run()

    assert [result.rule_id for result in results] == ["R001", "R002"]
    assert [result.fired for result in results] == [True, False]

    first_conclusion = results[0].conclusion
    assert first_conclusion is not None
    assert first_conclusion.name == "tests_ready"

    assert results[0].supporting_facts == (tests_fact,)
    assert results[1].conclusion is None
    assert results[1].supporting_facts == ()


def test_contradictory_conclusions_from_rules_are_both_preserved():
    kb = KnowledgeBase()
    supporting_fact = Fact("tests_present", True, "test_source")
    kb.add_fact(supporting_fact)

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="repository_ready",
            conclusion_value=True,
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("tests_present", True),),
            conclusion_name="repository_ready",
            conclusion_value=False,
        )
    )

    results = engine.run()

    assert [result.rule_id for result in results] == ["R001", "R002"]
    assert [result.fired for result in results] == [True, True]

    first_conclusion = results[0].conclusion
    second_conclusion = results[1].conclusion
    assert first_conclusion is not None
    assert second_conclusion is not None

    assert (
        first_conclusion.name,
        first_conclusion.value,
        first_conclusion.source,
    ) == ("repository_ready", True, "rule:R001")
    assert (
        second_conclusion.name,
        second_conclusion.value,
        second_conclusion.source,
    ) == ("repository_ready", False, "rule:R002")
    assert all(
        result.supporting_facts == (supporting_fact,)
        for result in results
    )
    assert kb.find_fact("repository_ready") == []


def test_rule_conclusion_is_not_forward_chained_within_run():
    kb = KnowledgeBase()
    input_fact = Fact("tests_present", True, "test_source")
    kb.add_fact(input_fact)

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="intermediate_result",
            conclusion_value=True,
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("intermediate_result", True),),
            conclusion_name="final_result",
        )
    )

    results = engine.run()

    assert [result.rule_id for result in results] == ["R001", "R002"]
    assert [result.fired for result in results] == [True, False]

    first_conclusion = results[0].conclusion
    assert first_conclusion is not None
    assert first_conclusion.name == "intermediate_result"
    assert first_conclusion.value is True
    assert first_conclusion.source == "rule:R001"

    assert results[1].conclusion is None
    assert results[1].supporting_facts == ()
    assert kb.find_fact("intermediate_result") == []
    assert kb.find_fact("final_result") == []


def test_repeated_runs_with_unchanged_inputs_return_equal_contents_and_order():
    kb = KnowledgeBase()
    kb.add_fact(Fact("tests_present", True, "test_source"))

    engine = InferenceEngine(kb)
    engine.add_rule(
        create_rule(
            rule_id="R001",
            conditions=(Condition("tests_present", True),),
            conclusion_name="tests_ready",
        )
    )
    engine.add_rule(
        create_rule(
            rule_id="R002",
            conditions=(Condition("documentation_present", True),),
            conclusion_name="documentation_ready",
        )
    )

    first_results = engine.run()
    second_results = engine.run()

    def result_contents(results):
        return [
            (
                result.rule_id,
                result.fired,
                (
                    result.conclusion.name,
                    result.conclusion.value,
                    result.conclusion.source,
                )
                if result.conclusion is not None
                else None,
                tuple(
                    (fact.name, fact.value, fact.source)
                    for fact in result.supporting_facts
                ),
                result.explanation,
            )
            for result in results
        ]

    assert result_contents(first_results) == result_contents(second_results)

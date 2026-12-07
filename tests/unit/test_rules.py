import pytest

from baira.rules import Condition, Rule


def test_create_valid_condition():
    condition = Condition(
        fact_name="tests_present",
        expected_value=True,
    )

    assert condition.fact_name == "tests_present"
    assert condition.expected_value is True


def test_reject_empty_condition_name():
    with pytest.raises(ValueError):
        Condition(fact_name=" ", expected_value=True)


def test_create_valid_rule():
    rule = Rule(
        rule_id="R001",
        description="Verify test availability",
        conditions=(
            Condition("tests_present", True),
        ),
        conclusion_name="repository_ready",
        conclusion_value=True,
    )

    assert rule.rule_id == "R001"
    assert len(rule.conditions) == 1
    assert rule.conclusion_name == "repository_ready"


def test_reject_empty_rule_id():
    with pytest.raises(ValueError):
        Rule(
            rule_id=" ",
            description="Test rule",
            conditions=(Condition("tests_present", True),),
            conclusion_name="repository_ready",
            conclusion_value=True,
        )


def test_reject_empty_description():
    with pytest.raises(ValueError):
        Rule(
            rule_id="R001",
            description=" ",
            conditions=(Condition("tests_present", True),),
            conclusion_name="repository_ready",
            conclusion_value=True,
        )


def test_reject_rule_without_conditions():
    with pytest.raises(ValueError):
        Rule(
            rule_id="R001",
            description="Test rule",
            conditions=(),
            conclusion_name="repository_ready",
            conclusion_value=True,
        )


def test_reject_invalid_condition_type():
    with pytest.raises(TypeError):
        Rule(
            rule_id="R001",
            description="Test rule",
            conditions=("invalid",),
            conclusion_name="repository_ready",
            conclusion_value=True,
        )


def test_reject_empty_conclusion_name():
    with pytest.raises(ValueError):
        Rule(
            rule_id="R001",
            description="Test rule",
            conditions=(Condition("tests_present", True),),
            conclusion_name=" ",
            conclusion_value=True,
        )


def test_rule_is_immutable():
    rule = Rule(
        rule_id="R001",
        description="Test rule",
        conditions=(Condition("tests_present", True),),
        conclusion_name="repository_ready",
        conclusion_value=True,
    )

    with pytest.raises(AttributeError):
        rule.rule_id = "R002"

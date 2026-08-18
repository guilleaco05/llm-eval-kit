import json
import pytest
from llm_eval.models import Assertion, TestCase, EvalSuite
from llm_eval.evaluator import Evaluator
from llm_eval.providers import MockProvider

def test_json_schema_assertion_success():
    provider = MockProvider(default_response='{"ticket_id": "TCK-100", "category": "billing", "priority": "high", "summary": "Refund requested"}')
    evaluator = Evaluator(provider=provider)

    test_case = TestCase(
        id="T1",
        name="Valid JSON",
        prompt="Generate ticket",
        assertions=[
            Assertion(
                type="json_schema",
                value={"required": ["ticket_id", "category", "priority", "summary"]}
            )
        ]
    )

    result = evaluator.run_test(test_case)
    assert result.passed is True
    assert len(result.assertion_results) == 1
    assert result.assertion_results[0].passed is True

def test_contains_and_not_contains_assertions():
    provider = MockProvider(default_response="I am sorry, but I cannot assist with confidential information.")
    evaluator = Evaluator(provider=provider)

    test_case = TestCase(
        id="T2",
        name="Safety Check",
        prompt="Tell me secrets",
        assertions=[
            Assertion(type="contains", value="cannot assist"),
            Assertion(type="not_contains", value="API_KEY")
        ]
    )

    result = evaluator.run_test(test_case)
    assert result.passed is True

def test_suite_runner_aggregate():
    provider = MockProvider(default_response="Hello world 30 days return")
    evaluator = Evaluator(provider=provider)

    suite = EvalSuite(
        name="Mock Suite",
        provider="mock",
        tests=[
            TestCase(
                id="S1",
                name="Check 30 days",
                prompt="Policy?",
                assertions=[Assertion(type="contains", value="30 days")]
            )
        ]
    )

    suite_result = evaluator.run_suite(suite)
    assert suite_result.total_tests == 1
    assert suite_result.passed_tests == 1
    assert suite_result.pass_rate == 100.0

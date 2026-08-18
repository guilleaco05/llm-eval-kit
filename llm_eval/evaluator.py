import json
import re
import time
from typing import List
from .models import (
    Assertion,
    AssertionResult,
    EvalSuite,
    SuiteResult,
    TestCase,
    TestResult,
)
from .providers import BaseProvider, GeminiProvider, ClaudeProvider, MockProvider

class Evaluator:
    def __init__(self, provider: BaseProvider):
        self.provider = provider

    def evaluate_assertion(self, assertion: Assertion, output: str, latency_ms: float, tokens: int) -> AssertionResult:
        atype = assertion.type
        target = assertion.value

        try:
            if atype == "contains":
                passed = str(target).lower() in output.lower()
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=output if len(output) < 100 else output[:97] + "...",
                    error_message=None if passed else f"Expected output to contain '{target}'"
                )

            elif atype == "not_contains":
                passed = str(target).lower() not in output.lower()
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=output,
                    error_message=None if passed else f"Output should not contain '{target}'"
                )

            elif atype == "regex":
                pattern = re.compile(str(target), re.IGNORECASE | re.MULTILINE)
                passed = bool(pattern.search(output))
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=output,
                    error_message=None if passed else f"Output did not match pattern '{target}'"
                )

            elif atype == "exact":
                passed = output.strip() == str(target).strip()
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=output,
                    error_message=None if passed else f"Expected exact match '{target}'"
                )

            elif atype == "max_latency_ms":
                max_lat = float(target)
                passed = latency_ms <= max_lat
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=f"{latency_ms:.1f} ms",
                    error_message=None if passed else f"Latency {latency_ms:.1f}ms exceeded max {max_lat}ms"
                )

            elif atype == "max_tokens":
                max_t = int(target)
                passed = tokens <= max_t
                return AssertionResult(
                    assertion=assertion,
                    passed=passed,
                    actual_value=tokens,
                    error_message=None if passed else f"Tokens {tokens} exceeded max {max_t}"
                )

            elif atype == "json_schema":
                # Validate output can be parsed as JSON and contains required keys/types
                try:
                    # Strip markdown codeblocks if LLM formatted as ```json ... ```
                    clean_text = output.strip()
                    if clean_text.startswith("```"):
                        clean_text = re.sub(r"^```(?:json)?\n|\n```$", "", clean_text, flags=re.MULTILINE).strip()
                    parsed = json.loads(clean_text)
                except Exception as json_err:
                    return AssertionResult(
                        assertion=assertion,
                        passed=False,
                        actual_value=output[:100],
                        error_message=f"Invalid JSON: {str(json_err)}"
                    )

                # If schema specifies required keys (dict of keys or list of required fields)
                if isinstance(target, dict):
                    required_keys = target.get("required", list(target.get("properties", {}).keys()))
                    missing = [k for k in required_keys if k not in parsed]
                    if missing:
                        return AssertionResult(
                            assertion=assertion,
                            passed=False,
                            actual_value=list(parsed.keys()),
                            error_message=f"Missing required JSON keys: {missing}"
                        )

                return AssertionResult(
                    assertion=assertion,
                    passed=True,
                    actual_value=parsed,
                    error_message=None
                )

            else:
                return AssertionResult(
                    assertion=assertion,
                    passed=False,
                    error_message=f"Unsupported assertion type: {atype}"
                )

        except Exception as e:
            return AssertionResult(
                assertion=assertion,
                passed=False,
                error_message=f"Assertion execution error: {str(e)}"
            )

    def run_test(self, test: TestCase) -> TestResult:
        try:
            output, latency_ms, tokens = self.provider.generate(
                prompt=test.prompt,
                system_instruction=test.system_instruction
            )
            
            assertion_results: List[AssertionResult] = []
            all_passed = True

            for assertion in test.assertions:
                res = self.evaluate_assertion(assertion, output, latency_ms, tokens)
                assertion_results.append(res)
                if not res.passed:
                    all_passed = False

            return TestResult(
                test_case=test,
                output=output,
                latency_ms=latency_ms,
                token_count_approx=tokens,
                assertion_results=assertion_results,
                passed=all_passed,
                error=None
            )
        except Exception as e:
            return TestResult(
                test_case=test,
                output="",
                latency_ms=0.0,
                token_count_approx=0,
                assertion_results=[],
                passed=False,
                error=str(e)
            )

    def run_suite(self, suite: EvalSuite) -> SuiteResult:
        start_time = time.perf_counter()
        results: List[TestResult] = []
        passed_count = 0

        for test in suite.tests:
            res = self.run_test(test)
            results.append(res)
            if res.passed:
                passed_count += 1

        duration_ms = (time.perf_counter() - start_time) * 1000
        total = len(suite.tests)

        return SuiteResult(
            suite_name=suite.name,
            total_tests=total,
            passed_tests=passed_count,
            failed_tests=total - passed_count,
            pass_rate=(passed_count / total * 100) if total > 0 else 0.0,
            total_duration_ms=duration_ms,
            results=results
        )

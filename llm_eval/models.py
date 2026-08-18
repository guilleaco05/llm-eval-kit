from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

AssertionType = Literal[
    "contains",
    "not_contains",
    "regex",
    "json_schema",
    "exact",
    "max_latency_ms",
    "max_tokens",
    "custom_python",
]

class Assertion(BaseModel):
    type: AssertionType
    value: Any = Field(..., description="Target value, regex pattern, or JSON schema definition")
    description: Optional[str] = None

class TestCase(BaseModel):
    __test__ = False
    id: str
    name: str
    prompt: str
    system_instruction: Optional[str] = None
    assertions: List[Assertion]
    metadata: Optional[Dict[str, Any]] = None

class EvalSuite(BaseModel):
    name: str
    description: Optional[str] = None
    provider: str = "gemini"
    model: Optional[str] = None
    tests: List[TestCase]

class AssertionResult(BaseModel):
    assertion: Assertion
    passed: bool
    actual_value: Any = None
    error_message: Optional[str] = None

class TestResult(BaseModel):
    test_case: TestCase
    output: str
    latency_ms: float
    token_count_approx: int
    assertion_results: List[AssertionResult]
    passed: bool
    error: Optional[str] = None

class SuiteResult(BaseModel):
    suite_name: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    pass_rate: float
    total_duration_ms: float
    results: List[TestResult]

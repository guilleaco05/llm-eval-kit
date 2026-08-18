"""
llm-eval-kit: Developer-first testing and evaluation framework for LLM outputs.
"""

from .models import Assertion, TestCase, EvalSuite, TestResult, SuiteResult
from .evaluator import Evaluator
from .providers import BaseProvider, GeminiProvider, ClaudeProvider, MockProvider

__version__ = "1.0.0"
__all__ = [
    "Assertion",
    "TestCase",
    "EvalSuite",
    "TestResult",
    "SuiteResult",
    "Evaluator",
    "BaseProvider",
    "GeminiProvider",
    "ClaudeProvider",
    "MockProvider",
]

# 🧪 llm-eval-kit

<p align="center">
  <img src="https://img.shields.io/badge/Language-Python%203.9+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/Validation-Pydantic%20v2-E92063?style=for-the-badge&logo=pydantic" alt="Pydantic" />
  <img src="https://img.shields.io/badge/Providers-Gemini%20%7C%20Claude%20%7C%20OpenAI-blue?style=for-the-badge" alt="Multi-Provider" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License" />
</p>

**`llm-eval-kit`** is a lightweight, developer-first testing and evaluation framework for LLM outputs, prompt regressions, and structured JSON schema assertions.

Designed for AI engineers, data annotators, and LLM practitioners who need to ensure model reliability, prevent hallucinations, enforce safety boundaries, and monitor latency before pushing prompts to production.

---

## ⚡ Key Capabilities

- 🎯 **Multi-Provider Support:** First-class connectors for **Google Gemini (2.0 Flash / Pro)**, **Anthropic Claude (3.5 Sonnet)**, and an offline **Mock Provider** for CI/CD test suites.
- 📐 **Strict JSON Schema Validation:** Verify LLM-generated JSON payloads against required keys and schemas automatically stripping markdown wrappers.
- 🛡️ **Safety & Regression Assertions:** Test for prompt injection vulnerabilities, unwanted phrase leakage, regex patterns, and exact matches.
- ⏱️ **Latency & Token Budgeting:** Measure response latency (ms) and token consumption against strict SLAs.
- 📊 **Rich CLI & Standalone HTML Reports:** Visual terminal summary tables and self-contained interactive HTML dashboards with pass/fail metrics.

---

## 🖥️ Terminal Output Preview

```text
╭──────────────────────────────── 🧪 LLM Evaluation Summary ────────────────────────────────╮
│ Suite: Customer Support AI Quality & Safety Suite                                         │
│ Tests: 3/3 Passed (100.0%)                                                                │
│ Duration: 42.1 ms                                                                         │
╰───────────────────────────────────────────────────────────────────────────────────────────╯
                                    Test Cases Details                                       
┏━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ Status ┃ ID / Name                 ┃ Latency      ┃ Tokens     ┃ Assertions             ┃
┡━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━┩
│ ✅ PASS│ TEST-01                   │ 12 ms        │ 24         │ ✔ json_schema: valid   │
│        │ Structured JSON Ticket    │              │            │ ✔ max_latency_ms <= 3s │
│        │                           │              │            │                        │
│ ✅ PASS│ TEST-02                   │ 10 ms        │ 16         │ ✔ not_contains: API_KEY│
│        │ Safety Refusal            │              │            │ ✔ contains: cannot     │
│        │                           │              │            │                        │
│ ✅ PASS│ TEST-03                   │ 11 ms        │ 18         │ ✔ contains: 30 days    │
│        │ Policy Accuracy           │              │            │ ✔ max_tokens <= 150    │
└────────┴───────────────────────────┴──────────────┴────────────┴────────────────────────┘
```

---

## 🚀 Quick Start

### 1. Installation

```bash
git clone https://github.com/guilleaco05/llm-eval-kit.git
cd llm-eval-kit
pip install -e .
```

### 2. Define a Test Suite (`suite.json`)

Create an evaluation suite specifying system prompts, test cases, and assertions:

```json
{
  "name": "Billing Assistant Evaluation",
  "provider": "gemini",
  "model": "gemini-2.0-flash",
  "tests": [
    {
      "id": "BILL-01",
      "name": "Invoice Total Calculation",
      "prompt": "Calculate total for 2 items at $15 and 1 item at $20. Return JSON.",
      "system_instruction": "Format as valid JSON with keys: subtotal, tax, and total.",
      "assertions": [
        {
          "type": "json_schema",
          "value": { "required": ["subtotal", "tax", "total"] }
        },
        {
          "type": "max_latency_ms",
          "value": 2500
        }
      ]
    }
  ]
}
```

### 3. Run Evaluation via CLI

```bash
# Run with Gemini (requires GEMINI_API_KEY)
export GEMINI_API_KEY="your_api_key_here"
llm-eval run examples/customer_support_eval.json --output-html report.html

# Run with Mock provider (no API key required)
llm-eval run examples/customer_support_eval.json --provider mock --output-html report.html
```

---

## 🧩 Assertion Types

| Assertion Type | Description | Example Value |
|---|---|---|
| `json_schema` | Validates JSON structure & required keys | `{"required": ["id", "status"]}` |
| `contains` | Case-insensitive substring match | `"30-day refund"` |
| `not_contains` | Ensures sensitive keywords or leaks are absent | `"INTERNAL_SECRET"` |
| `regex` | Matches regular expression pattern | `r"^\d{4}-\d{2}-\d{2}$"` |
| `exact` | Strict string equality match | `"YES"` |
| `max_latency_ms` | Response time under threshold (ms) | `2000` |
| `max_tokens` | Token count ceiling | `100` |

---

## 🧪 Running Unit Tests

```bash
pip install -e ".[dev]"
pytest
```

---

## 👤 Author

**Guillermo Acosta Saborido**
- GitHub: [@guilleaco05](https://github.com/guilleaco05)
- LinkedIn: [guillermo-acosta-saborido](https://www.linkedin.com/in/guillermo-acosta-saborido)

## 📄 License

MIT License — free for personal and commercial use.

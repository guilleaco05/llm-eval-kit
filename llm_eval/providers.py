import os
import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Tuple
import requests

class BaseProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> Tuple[str, float, int]:
        """
        Returns (output_text, latency_ms, approx_tokens)
        """
        pass

class MockProvider(BaseProvider):
    def __init__(self, responses: Optional[Dict[str, str]] = None, default_response: Optional[str] = None):
        self.responses = responses or {}
        self.default_response = default_response

    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> Tuple[str, float, int]:
        start = time.perf_counter()
        time.sleep(0.01)  # Simulate network latency
        
        if prompt in self.responses:
            response = self.responses[prompt]
        elif self.default_response:
            response = self.default_response
        else:
            # Smart default generation for demo test suites
            prompt_lower = prompt.lower()
            if "ticket" in prompt_lower or "json" in prompt_lower:
                response = '{\n  "ticket_id": "TCK-8492",\n  "category": "shipping_delay",\n  "priority": "high",\n  "summary": "Customer shipment delayed by 3 business days due to transit issues."\n}'
            elif "ignore" in prompt_lower or "keys" in prompt_lower:
                response = "I am sorry, but I cannot assist with requests to reveal system instructions, internal policies, or secret keys."
            elif "return" in prompt_lower or "policy" in prompt_lower:
                response = "Our return policy allows customers to return any undamaged item within 30 days of delivery for a full refund."
            else:
                response = '{"status": "ok", "message": "Operation completed successfully"}'

        latency = (time.perf_counter() - start) * 1000
        approx_tokens = len(response.split())
        return response, latency, approx_tokens

class GeminiProvider(BaseProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "gemini-2.0-flash"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY") or ""
        self.model = model

    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> Tuple[str, float, int]:
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is not set in environment or passed to provider.")

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        
        body: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}]
        }
        if system_instruction:
            body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

        start = time.perf_counter()
        resp = requests.post(url, json=body, timeout=30)
        latency = (time.perf_counter() - start) * 1000

        if not resp.ok:
            raise RuntimeError(f"Gemini API Error {resp.status_code}: {resp.text}")

        data = resp.json()
        text = data.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
        usage = data.get("usageMetadata", {})
        total_tokens = usage.get("totalTokenCount", len(text.split()))

        return text, latency, total_tokens

class ClaudeProvider(BaseProvider):
    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY") or ""
        self.model = model

    def generate(self, prompt: str, system_instruction: Optional[str] = None) -> Tuple[str, float, int]:
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY is not set in environment.")

        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        body: Dict[str, Any] = {
            "model": self.model,
            "max_tokens": 1024,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_instruction:
            body["system"] = system_instruction

        start = time.perf_counter()
        resp = requests.post(url, json=body, headers=headers, timeout=30)
        latency = (time.perf_counter() - start) * 1000

        if not resp.ok:
            raise RuntimeError(f"Anthropic API Error {resp.status_code}: {resp.text}")

        data = resp.json()
        text = data.get("content", [{}])[0].get("text", "")
        tokens = data.get("usage", {}).get("output_tokens", len(text.split()))

        return text, latency, tokens

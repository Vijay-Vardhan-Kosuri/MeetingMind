import json
import logging
import time

import httpx
from django.conf import settings

from apps.integrations.exceptions import (
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderTimeoutError,
)

logger = logging.getLogger(__name__)


class LLMAdapter:
    """Configurable LLM adapter supporting OpenAI, Anthropic, and Ollama."""

    def __init__(self):
        cfg = settings.AI_CONFIG
        self.provider = cfg.get("LLM_PROVIDER", "openai")
        self.api_key = cfg.get("LLM_API_KEY", "")
        self.model = cfg.get("LLM_MODEL", "gpt-4o-mini")
        self.base_url = cfg.get("LLM_BASE_URL", "")
        self.timeout = cfg.get("LLM_TIMEOUT_SECONDS", 120)
        self.max_retries = cfg.get("LLM_MAX_RETRIES", 3)

    def is_configured(self) -> bool:
        if self.provider == "ollama":
            return bool(self.base_url)
        return bool(self.api_key)

    def complete_json(self, system_prompt: str, user_prompt: str) -> dict:
        if self.provider == "openai":
            return self._openai_json(system_prompt, user_prompt)
        if self.provider == "anthropic":
            return self._anthropic_json(system_prompt, user_prompt)
        if self.provider == "ollama":
            return self._ollama_json(system_prompt, user_prompt)
        raise AIProviderNotConfiguredError(f"Unsupported LLM provider: {self.provider}")

    def _openai_json(self, system_prompt: str, user_prompt: str) -> dict:
        if not self.api_key:
            raise AIProviderNotConfiguredError("AI_LLM_API_KEY is not configured for OpenAI.")
        url = (self.base_url.rstrip("/") if self.base_url else "https://api.openai.com/v1") + "/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        last_exc = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    resp = client.post(url, headers=headers, json=payload)
                resp.raise_for_status()
                content = resp.json()["choices"][0]["message"]["content"]
                return json.loads(content)
            except httpx.TimeoutException as exc:
                last_exc = AIProviderTimeoutError(f"LLM timeout on attempt {attempt}: {exc}")
            except Exception as exc:
                last_exc = exc
            if attempt < self.max_retries:
                time.sleep(2 ** attempt)
        raise AIProviderError(f"LLM completion failed: {last_exc}")

    def _anthropic_json(self, system_prompt: str, user_prompt: str) -> dict:
        if not self.api_key:
            raise AIProviderNotConfiguredError("AI_LLM_API_KEY is not configured for Anthropic.")
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model or "claude-3-5-sonnet-latest",
            "max_tokens": 4096,
            "system": system_prompt + "\nRespond strictly with valid JSON.",
            "messages": [{"role": "user", "content": user_prompt}],
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post("https://api.anthropic.com/v1/messages", headers=headers, json=payload)
        resp.raise_for_status()
        text = resp.json()["content"][0]["text"]
        return json.loads(text)

    def _ollama_json(self, system_prompt: str, user_prompt: str) -> dict:
        base = self.base_url.rstrip("/") if self.base_url else "http://localhost:11434"
        payload = {
            "model": self.model or "llama3.1",
            "format": "json",
            "stream": False,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        with httpx.Client(timeout=self.timeout) as client:
            resp = client.post(f"{base}/api/chat", json=payload)
        resp.raise_for_status()
        return json.loads(resp.json()["message"]["content"])

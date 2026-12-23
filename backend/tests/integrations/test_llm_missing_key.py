import pytest

from apps.integrations.exceptions import AIProviderNotConfiguredError
from apps.integrations.llm import LLMAdapter


def test_llm_raises_clear_error_when_api_key_missing(settings):
    settings.AI_CONFIG = {**settings.AI_CONFIG, "LLM_PROVIDER": "openai", "LLM_API_KEY": ""}
    adapter = LLMAdapter()
    with pytest.raises(AIProviderNotConfiguredError):
        adapter.complete_json("sys", "user")

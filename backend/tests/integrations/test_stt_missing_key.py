import pytest

from apps.integrations.exceptions import AIProviderNotConfiguredError
from apps.integrations.stt import STTAdapter


def test_stt_raises_clear_error_when_api_key_missing(settings, tmp_path):
    settings.AI_CONFIG = {**settings.AI_CONFIG, "STT_PROVIDER": "openai_whisper", "STT_API_KEY": ""}
    audio = tmp_path / "sample.mp3"
    audio.write_bytes(b"data")
    adapter = STTAdapter()
    with pytest.raises(AIProviderNotConfiguredError):
        adapter.transcribe(audio)

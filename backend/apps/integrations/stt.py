import logging
import time
from pathlib import Path

import httpx
from django.conf import settings

from apps.integrations.exceptions import (
    AIProviderError,
    AIProviderNotConfiguredError,
    AIProviderTimeoutError,
)

logger = logging.getLogger(__name__)


class STTAdapter:
    """Configurable Speech-to-Text adapter supporting OpenAI Whisper, Deepgram, and local Whisper."""

    def __init__(self):
        cfg = settings.AI_CONFIG
        self.provider = cfg.get("STT_PROVIDER", "openai_whisper")
        self.api_key = cfg.get("STT_API_KEY", "")
        self.model = cfg.get("STT_MODEL", "whisper-1")
        self.timeout = cfg.get("STT_TIMEOUT_SECONDS", 300)
        self.max_retries = cfg.get("STT_MAX_RETRIES", 3)

    def is_configured(self) -> bool:
        if self.provider == "faster_whisper":
            return True
        return bool(self.api_key)

    def transcribe(self, audio_path: Path, language: str = "auto") -> dict:
        if not audio_path.exists():
            raise AIProviderError(f"Audio file not found: {audio_path}")

        if self.provider == "openai_whisper":
            return self._transcribe_openai(audio_path, language)
        if self.provider == "deepgram":
            return self._transcribe_deepgram(audio_path, language)
        if self.provider == "faster_whisper":
            return self._transcribe_faster_whisper(audio_path, language)
        raise AIProviderNotConfiguredError(f"Unsupported STT provider: {self.provider}")

    def _transcribe_openai(self, audio_path: Path, language: str) -> dict:
        if not self.api_key:
            raise AIProviderNotConfiguredError(
                "AI_STT_API_KEY is not configured for openai_whisper."
            )
        headers = {"Authorization": f"Bearer {self.api_key}"}
        data = {
            "model": self.model,
            "response_format": "verbose_json",
            "timestamp_granularities[]": "segment",
        }
        if language and language != "auto":
            data["language"] = language

        last_exc = None
        for attempt in range(1, self.max_retries + 1):
            try:
                with open(audio_path, "rb") as f:
                    files = {"file": (audio_path.name, f, "application/octet-stream")}
                    with httpx.Client(timeout=self.timeout) as client:
                        resp = client.post(
                            "https://api.openai.com/v1/audio/transcriptions",
                            headers=headers,
                            data=data,
                            files=files,
                        )
                if resp.status_code >= 500:
                    raise AIProviderError(f"OpenAI Whisper server error: {resp.status_code}")
                resp.raise_for_status()
                payload = resp.json()
                segments = [
                    {
                        "start": float(seg.get("start", 0.0)),
                        "end": float(seg.get("end", 0.0)),
                        "text": seg.get("text", "").strip(),
                        "confidence": seg.get("avg_logprob"),
                    }
                    for seg in payload.get("segments", [])
                ]
                return {
                    "provider": "openai_whisper",
                    "language": payload.get("language", language if language != "auto" else "en"),
                    "full_text": payload.get("text", "").strip(),
                    "segments": segments,
                }
            except httpx.TimeoutException as exc:
                last_exc = AIProviderTimeoutError(f"STT timeout on attempt {attempt}: {exc}")
            except Exception as exc:
                last_exc = exc
            if attempt < self.max_retries:
                time.sleep(2 ** attempt)
        raise AIProviderError(f"Transcription failed after {self.max_retries} attempts: {last_exc}")

    def _transcribe_deepgram(self, audio_path: Path, language: str) -> dict:
        if not self.api_key:
            raise AIProviderNotConfiguredError("AI_STT_API_KEY is not configured for deepgram.")
        params = {"model": "nova-2", "smart_format": "true", "utterances": "true", "diarize": "true"}
        if language and language != "auto":
            params["language"] = language
        else:
            params["detect_language"] = "true"
        headers = {"Authorization": f"Token {self.api_key}"}
        with open(audio_path, "rb") as f:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(
                    "https://api.deepgram.com/v1/listen",
                    params=params,
                    headers=headers,
                    content=f.read(),
                )
        resp.raise_for_status()
        data = resp.json()
        alt = data.get("results", {}).get("channels", [{}])[0].get("alternatives", [{}])[0]
        utterances = data.get("results", {}).get("utterances", [])
        segments = [
            {
                "start": float(u.get("start", 0.0)),
                "end": float(u.get("end", 0.0)),
                "text": u.get("transcript", "").strip(),
                "confidence": u.get("confidence"),
                "speaker": f"Speaker {int(u.get('speaker', 0)) + 1}",
            }
            for u in utterances
        ]
        return {
            "provider": "deepgram",
            "language": data.get("results", {}).get("channels", [{}])[0].get("detected_language", "en"),
            "full_text": alt.get("transcript", "").strip(),
            "segments": segments,
        }

    def _transcribe_faster_whisper(self, audio_path: Path, language: str) -> dict:
        try:
            from faster_whisper import WhisperModel
        except ImportError as exc:
            raise AIProviderNotConfiguredError(
                "faster-whisper package is not installed on this host."
            ) from exc
        model = WhisperModel(self.model or "base", device="cpu", compute_type="int8")
        lang_arg = None if language == "auto" else language
        raw_segments, info = model.transcribe(str(audio_path), language=lang_arg)
        segments = []
        texts = []
        for seg in raw_segments:
            txt = seg.text.strip()
            texts.append(txt)
            segments.append(
                {
                    "start": round(float(seg.start), 2),
                    "end": round(float(seg.end), 2),
                    "text": txt,
                    "confidence": getattr(seg, "avg_logprob", None),
                }
            )
        return {
            "provider": "faster_whisper",
            "language": getattr(info, "language", "en"),
            "full_text": " ".join(texts),
            "segments": segments,
        }

from django.conf import settings
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.integrations.diarization import DiarizationAdapter
from apps.integrations.llm import LLMAdapter
from apps.integrations.stt import STTAdapter


class AIProviderStatusView(APIView):
    """Reports configuration status of STT, Diarization, and LLM providers."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        stt = STTAdapter()
        diar = DiarizationAdapter()
        llm = LLMAdapter()
        cfg = settings.AI_CONFIG
        return Response(
            {
                "stt": {
                    "provider": stt.provider,
                    "model": stt.model,
                    "configured": stt.is_configured(),
                    "status": "operational" if stt.is_configured() else "unavailable_missing_credentials",
                },
                "diarization": {
                    "provider": diar.provider,
                    "configured": diar.is_configured(),
                    "status": "operational" if diar.is_configured() else "fallback_turn_segmentation",
                },
                "llm": {
                    "provider": llm.provider,
                    "model": llm.model,
                    "configured": llm.is_configured(),
                    "status": "operational" if llm.is_configured() else "unavailable_missing_credentials",
                },
                "privacy": {
                    "allow_model_training": cfg.get("ALLOW_MODEL_TRAINING", False),
                },
            }
        )

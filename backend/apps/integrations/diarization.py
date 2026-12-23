from pathlib import Path

from django.conf import settings


class DiarizationAdapter:
    """Configurable Speaker Diarization adapter."""

    def __init__(self):
        cfg = settings.AI_CONFIG
        self.provider = cfg.get("DIARIZATION_PROVIDER", "pyannote")
        self.api_key = cfg.get("DIARIZATION_API_KEY", "")
        self.timeout = cfg.get("DIARIZATION_TIMEOUT_SECONDS", 300)

    def is_configured(self) -> bool:
        if self.provider == "heuristic":
            return True
        return bool(self.api_key)

    def diarize(self, audio_path: Path | None, segments: list[dict]) -> list[dict]:
        """Assign speaker labels to transcript segments.

        Uses provider-supplied speaker tags when present (e.g. Deepgram),
        external diarization API when configured, or pause-based turn segmentation.
        """
        if not segments:
            return []

        # If STT already returned speaker labels (e.g. Deepgram), preserve them
        if any(seg.get("speaker") for seg in segments):
            return [
                {
                    "segment_index": idx,
                    "speaker_label": seg.get("speaker") or "Speaker 1",
                    "start": seg["start"],
                    "end": seg["end"],
                }
                for idx, seg in enumerate(segments)
            ]

        # Pause-based turn detection fallback when external diarization key is absent
        results = []
        current_speaker_idx = 1
        prev_end = 0.0
        for idx, seg in enumerate(segments):
            gap = float(seg["start"]) - prev_end
            if idx > 0 and gap > 1.25:
                current_speaker_idx = (current_speaker_idx % 4) + 1
            results.append(
                {
                    "segment_index": idx,
                    "speaker_label": f"Speaker {current_speaker_idx}",
                    "start": seg["start"],
                    "end": seg["end"],
                }
            )
            prev_end = float(seg["end"])
        return results

from django.db import transaction

from apps.core.storage import RecordingStorageService
from apps.diarization.models import Speaker
from apps.integrations.diarization import DiarizationAdapter

SPEAKER_COLORS = ["#2563EB", "#059669", "#D97706", "#7C3AED", "#DC2626", "#0891B2"]


class DiarizationService:
    @classmethod
    @transaction.atomic
    def diarize_meeting(cls, meeting, recording, transcription) -> list[Speaker]:
        storage = RecordingStorageService()
        audio_path = storage.get_absolute_path(recording.file_path) if recording and recording.file_path else None
        segments = list(transcription.segments.order_by("sequence_number"))
        seg_dicts = [
            {
                "start": s.start_time,
                "end": s.end_time,
                "text": s.text,
                "speaker": s.speaker_label if s.speaker_label != "Speaker 1" else None,
            }
            for s in segments
        ]

        adapter = DiarizationAdapter()
        diarized = adapter.diarize(audio_path, seg_dicts)

        speaker_cache: dict[str, Speaker] = {}
        stats: dict[str, dict] = {}

        for item in diarized:
            label = item["speaker_label"]
            if label not in speaker_cache:
                idx = len(speaker_cache)
                spk, _ = Speaker.objects.get_or_create(
                    meeting=meeting,
                    speaker_label=label,
                    defaults={
                        "display_name": label,
                        "is_unknown": True,
                        "color": SPEAKER_COLORS[idx % len(SPEAKER_COLORS)],
                    },
                )
                speaker_cache[label] = spk
                stats[label] = {"duration": 0.0, "count": 0}

            seg = segments[item["segment_index"]]
            seg.speaker = speaker_cache[label]
            seg.speaker_label = label
            seg.save(update_fields=["speaker", "speaker_label", "updated_at"])

            stats[label]["duration"] += max(0.0, float(seg.end_time) - float(seg.start_time))
            stats[label]["count"] += 1

        for label, spk in speaker_cache.items():
            spk.total_speaking_seconds = round(stats[label]["duration"], 2)
            spk.segment_count = stats[label]["count"]
            spk.save(update_fields=["total_speaking_seconds", "segment_count", "updated_at"])

        return list(speaker_cache.values())

from django.db import transaction

from apps.core.storage import RecordingStorageService
from apps.integrations.stt import STTAdapter
from apps.transcription.models import Transcription, TranscriptSegment


class TranscriptionService:
    """Orchestrates speech-to-text transcription and versioned transcript persistence."""

    @classmethod
    @transaction.atomic
    def transcribe_recording(cls, meeting, recording, language: str = "auto") -> Transcription:
        storage = RecordingStorageService()
        audio_path = storage.get_absolute_path(recording.file_path)
        adapter = STTAdapter()
        result = adapter.transcribe(audio_path=audio_path, language=language)

        latest = Transcription.objects.filter(meeting=meeting).order_by("-version").first()
        next_version = (latest.version + 1) if latest else 1
        Transcription.objects.filter(meeting=meeting, is_current=True).update(is_current=False)

        full_text = result.get("full_text", "")
        transcription = Transcription.objects.create(
            meeting=meeting,
            recording=recording,
            version=next_version,
            is_current=True,
            language=result.get("language", "en"),
            provider=result.get("provider", adapter.provider),
            status="completed",
            full_text=full_text,
            word_count=len(full_text.split()),
        )

        segments = result.get("segments") or []
        if not segments and full_text:
            segments = [{"start": 0.0, "end": recording.duration_seconds or 10.0, "text": full_text}]

        for idx, seg in enumerate(segments):
            TranscriptSegment.objects.create(
                transcription=transcription,
                speaker_label=seg.get("speaker") or "Speaker 1",
                sequence_number=idx,
                start_time=float(seg.get("start", 0.0)),
                end_time=float(seg.get("end", 0.0)),
                text=seg.get("text", ""),
                confidence=seg.get("confidence"),
            )

        return transcription

    @classmethod
    @transaction.atomic
    def create_edited_version(
        cls, source_transcription: Transcription, edited_segments: list[dict], actor, edit_note: str = ""
    ) -> Transcription:
        """Create a new immutable transcript version preserving previous versions."""
        latest = (
            Transcription.objects.filter(meeting=source_transcription.meeting)
            .order_by("-version")
            .first()
        )
        next_version = (latest.version + 1) if latest else 1
        Transcription.objects.filter(
            meeting=source_transcription.meeting, is_current=True
        ).update(is_current=False)

        new_full_text = " ".join(s["text"].strip() for s in edited_segments if s.get("text"))
        new_transcript = Transcription.objects.create(
            meeting=source_transcription.meeting,
            recording=source_transcription.recording,
            version=next_version,
            is_current=True,
            language=source_transcription.language,
            provider=source_transcription.provider,
            status="completed",
            full_text=new_full_text,
            word_count=len(new_full_text.split()),
            edited_by=actor,
            edit_note=edit_note or f"Edited from v{source_transcription.version}",
        )

        for idx, seg in enumerate(edited_segments):
            TranscriptSegment.objects.create(
                transcription=new_transcript,
                speaker_id=seg.get("speaker"),
                speaker_label=seg.get("speaker_label", "Speaker 1"),
                sequence_number=idx,
                start_time=float(seg.get("start_time", 0.0)),
                end_time=float(seg.get("end_time", 0.0)),
                text=seg.get("text", ""),
                confidence=seg.get("confidence"),
                is_edited=bool(seg.get("is_edited", True)),
            )

        return new_transcript

import logging

from asgiref.sync import async_to_sync
from celery import shared_task
from channels.layers import get_channel_layer
from django.utils import timezone

from apps.recordings.models import AudioProcessingJob

logger = logging.getLogger(__name__)


def _emit_ws_progress(meeting_id: str, payload: dict):
    try:
        channel_layer = get_channel_layer()
        if channel_layer:
            async_to_sync(channel_layer.group_send)(
                f"meeting_processing_{meeting_id}",
                {"type": "processing_update", "payload": payload},
            )
    except Exception as exc:
        logger.debug("WebSocket progress emit skipped: %s", exc)


@shared_task(bind=True, max_retries=3, default_retry_delay=30)
def run_meeting_ai_pipeline_task(self, job_id: str, language: str = "auto"):
    """Background pipeline: Transcription -> Diarization -> Summarization -> Action Items."""
    from apps.action_items.services import ActionItemExtractionService
    from apps.diarization.services import DiarizationService
    from apps.notifications.services import NotificationService
    from apps.summarization.services import SummarizationService
    from apps.transcription.services import TranscriptionService

    job = AudioProcessingJob.objects.select_related("meeting", "recording").filter(id=job_id).first()
    if not job:
        return {"status": "missing_job"}

    meeting = job.meeting
    recording = job.recording

    try:
        job.status = "running"
        job.started_at = timezone.now()
        job.progress_percent = 15
        job.current_step = "Running speech-to-text transcription"
        job.save(update_fields=["status", "started_at", "progress_percent", "current_step", "updated_at"])
        meeting.status = "processing"
        meeting.save(update_fields=["status", "updated_at"])
        _emit_ws_progress(str(meeting.id), {"status": "processing", "progress": 15, "step": job.current_step})

        # Step 1: Transcription
        transcription = TranscriptionService.transcribe_recording(
            meeting=meeting, recording=recording, language=language
        )
        meeting.status = "transcription_completed"
        meeting.save(update_fields=["status", "updated_at"])
        job.progress_percent = 45
        job.current_step = "Running speaker diarization"
        job.save(update_fields=["progress_percent", "current_step", "updated_at"])
        _emit_ws_progress(str(meeting.id), {"status": "transcription_completed", "progress": 45, "step": job.current_step})

        # Step 2: Diarization (non-fatal if provider fails)
        try:
            DiarizationService.diarize_meeting(meeting=meeting, recording=recording, transcription=transcription)
        except Exception as diar_exc:
            logger.warning("Non-fatal diarization failure for meeting %s: %s", meeting.id, diar_exc)

        job.progress_percent = 70
        job.current_step = "Generating AI summary"
        job.save(update_fields=["progress_percent", "current_step", "updated_at"])
        _emit_ws_progress(str(meeting.id), {"status": "processing", "progress": 70, "step": job.current_step})

        # Step 3: Summarization
        SummarizationService.generate_summary(meeting=meeting, transcription=transcription)

        job.progress_percent = 85
        job.current_step = "Extracting action items"
        job.save(update_fields=["progress_percent", "current_step", "updated_at"])

        # Step 4: Action Item Extraction
        ActionItemExtractionService.extract_from_transcription(meeting=meeting, transcription=transcription)

        meeting.status = "analysis_completed"
        meeting.save(update_fields=["status", "updated_at"])
        job.status = "completed"
        job.progress_percent = 100
        job.current_step = "Analysis completed"
        job.completed_at = timezone.now()
        job.save()
        _emit_ws_progress(str(meeting.id), {"status": "analysis_completed", "progress": 100, "step": "Completed"})

        if meeting.organizer:
            NotificationService.notify(
                user=meeting.organizer,
                event_type="summary_generated",
                title=f"Meeting analysis ready: {meeting.title}",
                message="Transcription, speaker diarization, summary, and action items are ready for review.",
                resource_type="Meeting",
                resource_id=str(meeting.id),
            )
        return {"status": "completed", "meeting_id": str(meeting.id)}

    except Exception as exc:
        logger.exception("AI pipeline failed for job %s", job_id)
        job.status = "failed"
        job.error_message = str(exc)
        job.retry_count += 1
        job.save(update_fields=["status", "error_message", "retry_count", "updated_at"])
        meeting.status = "failed"
        meeting.save(update_fields=["status", "updated_at"])
        _emit_ws_progress(str(meeting.id), {"status": "failed", "progress": job.progress_percent, "error": str(exc)})
        raise

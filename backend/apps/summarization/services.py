from django.db import transaction

from apps.integrations.llm import LLMAdapter
from apps.summarization.models import MeetingDecision, SummaryVersion

SUMMARY_SYSTEM_PROMPT = """You are an enterprise meeting analyst.
Analyze ONLY the provided meeting transcript. Do NOT fabricate discussions, decisions, or facts not present in the transcript.
Return valid JSON with keys:
- executive_summary (string)
- detailed_summary (string)
- key_points (list of strings)
- topics (list of strings)
- keywords (list of strings)
- problems_discussed (list of strings)
- suggestions (list of strings)
- unresolved_questions (list of strings)
- highlights (list of strings)
- conclusions (string)
- sentiment (one of: positive, neutral, mixed, concerned)
- decisions (list of objects with keys: title, description, decision_owner)
"""


class SummarizationService:
    @classmethod
    @transaction.atomic
    def generate_summary(
        cls, meeting, transcription, summary_length: str = "medium", actor=None
    ) -> SummaryVersion:
        transcript_text = transcription.full_text.strip()
        if not transcript_text:
            raise ValueError("Cannot summarize an empty transcript.")

        adapter = LLMAdapter()
        user_prompt = (
            f"Meeting Title: {meeting.title}\n"
            f"Requested Summary Length: {summary_length}\n\n"
            f"Transcript:\n{transcript_text}"
        )
        data = adapter.complete_json(SUMMARY_SYSTEM_PROMPT, user_prompt)

        latest = SummaryVersion.objects.filter(meeting=meeting).order_by("-version").first()
        next_version = (latest.version + 1) if latest else 1
        SummaryVersion.objects.filter(meeting=meeting, is_current=True).update(is_current=False)

        summary = SummaryVersion.objects.create(
            meeting=meeting,
            transcription=transcription,
            version=next_version,
            is_current=True,
            summary_length=summary_length,
            executive_summary=data.get("executive_summary", ""),
            detailed_summary=data.get("detailed_summary", ""),
            key_points=data.get("key_points", []),
            topics=data.get("topics", []),
            keywords=data.get("keywords", []),
            problems_discussed=data.get("problems_discussed", []),
            suggestions=data.get("suggestions", []),
            unresolved_questions=data.get("unresolved_questions", []),
            highlights=data.get("highlights", []),
            conclusions=data.get("conclusions", ""),
            sentiment=data.get("sentiment", "neutral"),
            provider=adapter.provider,
            edited_by=actor,
        )

        for dec in data.get("decisions", []):
            if isinstance(dec, dict) and dec.get("title"):
                MeetingDecision.objects.create(
                    meeting=meeting,
                    summary=summary,
                    title=dec["title"][:255],
                    description=dec.get("description", ""),
                    decision_owner=dec.get("decision_owner", "")[:150],
                )

        return summary

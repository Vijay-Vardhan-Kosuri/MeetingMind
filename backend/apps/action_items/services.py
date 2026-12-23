from datetime import date

from django.db import transaction

from apps.action_items.models import ActionItem, ActionItemHistory
from apps.integrations.llm import LLMAdapter

ACTION_ITEM_SYSTEM_PROMPT = """You are an enterprise meeting action-item extractor.
Extract ONLY explicit action items, commitments, or follow-up tasks mentioned in the transcript.
Do NOT invent tasks or force ownership when ownership is ambiguous.
Return valid JSON:
{
  "action_items": [
    {
      "title": "short imperative task title",
      "description": "context from the meeting",
      "mentioned_assignee_name": "name if explicitly committed, else empty string",
      "is_owner_uncertain": true or false,
      "priority": "low" | "medium" | "high" | "urgent",
      "suggested_deadline": "YYYY-MM-DD or null",
      "source_quote": "brief verbatim quote",
      "confidence": 0.0 to 1.0
    }
  ]
}
"""


class ActionItemExtractionService:
    @classmethod
    @transaction.atomic
    def extract_from_transcription(cls, meeting, transcription, actor=None) -> list[ActionItem]:
        transcript_text = transcription.full_text.strip()
        if not transcript_text:
            return []

        adapter = LLMAdapter()
        data = adapter.complete_json(
            ACTION_ITEM_SYSTEM_PROMPT,
            f"Meeting: {meeting.title}\n\nTranscript:\n{transcript_text}",
        )

        existing_titles = {
            t.lower().strip()
            for t in ActionItem.objects.filter(meeting=meeting).values_list("title", flat=True)
        }

        created_items = []
        for raw in data.get("action_items", []):
            if not isinstance(raw, dict) or not raw.get("title"):
                continue
            title = raw["title"].strip()[:255]
            is_dup = title.lower() in existing_titles
            existing_titles.add(title.lower())

            deadline = None
            raw_dl = raw.get("suggested_deadline")
            if isinstance(raw_dl, str) and len(raw_dl) == 10:
                try:
                    deadline = date.fromisoformat(raw_dl)
                except ValueError:
                    deadline = None

            item = ActionItem.objects.create(
                meeting=meeting,
                transcription=transcription,
                title=title,
                description=raw.get("description", ""),
                mentioned_assignee_name=raw.get("mentioned_assignee_name", "")[:150],
                confirmed_assignee=None,  # Never auto-assign without human review
                is_owner_uncertain=bool(raw.get("is_owner_uncertain", True)),
                priority=raw.get("priority", "medium")
                if raw.get("priority") in ("low", "medium", "high", "urgent")
                else "medium",
                suggested_deadline=deadline,
                source_segment_text=raw.get("source_quote", ""),
                extraction_confidence=raw.get("confidence"),
                review_status="pending_review",
                is_duplicate=is_dup,
            )
            ActionItemHistory.objects.create(
                action_item=item,
                actor=actor,
                action="extracted",
                details={"confidence": raw.get("confidence"), "is_duplicate": is_dup},
            )
            created_items.append(item)

        return created_items

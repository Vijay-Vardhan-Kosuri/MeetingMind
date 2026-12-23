import csv
import io
from pathlib import Path

from django.conf import settings
from docx import Document
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

from apps.action_items.models import ActionItem
from apps.summarization.models import SummaryVersion
from apps.tasks.models import Task
from apps.transcription.models import Transcription


class ReportGeneratorService:
    """Generates PDF, DOCX, TXT, and CSV documents from real database records."""

    @classmethod
    def generate_export(cls, export_job) -> Path:
        out_dir = Path(settings.MEDIA_ROOT) / "exports" / str(export_job.user_id)
        out_dir.mkdir(parents=True, exist_ok=True)
        filename = f"{export_job.report_type}_{export_job.id}.{export_job.export_format}"
        out_path = out_dir / filename

        lines, rows = cls._collect_content(export_job)
        fmt = export_job.export_format.lower()

        if fmt == "txt":
            out_path.write_text("\n".join(lines), encoding="utf-8")
        elif fmt == "csv":
            buf = io.StringIO()
            writer = csv.writer(buf)
            for row in rows:
                writer.writerow(row)
            out_path.write_text(buf.getvalue(), encoding="utf-8")
        elif fmt == "docx":
            doc = Document()
            for idx, line in enumerate(lines):
                if idx == 0:
                    doc.add_heading(line, level=1)
                elif line.startswith("## "):
                    doc.add_heading(line[3:], level=2)
                else:
                    doc.add_paragraph(line)
            doc.save(str(out_path))
        elif fmt == "pdf":
            c = canvas.Canvas(str(out_path), pagesize=letter)
            width, height = letter
            y = height - 50
            c.setFont("Helvetica", 10)
            for line in lines:
                if y < 50:
                    c.showPage()
                    c.setFont("Helvetica", 10)
                    y = height - 50
                c.drawString(45, y, line[:105])
                y -= 15
            c.save()
        else:
            raise ValueError(f"Unsupported export format: {fmt}")

        rel_path = f"exports/{export_job.user_id}/{filename}"
        export_job.file_path = rel_path
        export_job.status = "completed"
        export_job.save(update_fields=["file_path", "status", "updated_at"])
        return out_path

    @classmethod
    def _collect_content(cls, export_job) -> tuple[list[str], list[list[str]]]:
        meeting = export_job.meeting
        rtype = export_job.report_type
        lines: list[str] = []
        rows: list[list[str]] = []

        if meeting and rtype in ("meeting_transcript", "meeting_summary", "meeting_minutes", "meeting_report"):
            lines.append(f"MeetingMind Report: {meeting.title}")
            lines.append(f"Scheduled: {meeting.scheduled_start.isoformat()} | Status: {meeting.status}")
            lines.append("")

            summary = SummaryVersion.objects.filter(meeting=meeting, is_current=True).first()
            transcript = Transcription.objects.filter(meeting=meeting, is_current=True).first()

            if summary and rtype in ("meeting_summary", "meeting_minutes", "meeting_report"):
                lines.append("## Executive Summary")
                lines.append(summary.executive_summary or "N/A")
                lines.append("")
                lines.append("## Key Points")
                for p in summary.key_points:
                    lines.append(f"- {p}")
                lines.append("")

            if transcript and rtype in ("meeting_transcript", "meeting_report", "meeting_minutes"):
                lines.append("## Transcript")
                rows.append(["Start", "End", "Speaker", "Text"])
                for seg in transcript.segments.all():
                    spk = seg.speaker.display_name if seg.speaker else seg.speaker_label
                    lines.append(f"[{seg.start_time:.1f}s - {seg.end_time:.1f}s] {spk}: {seg.text}")
                    rows.append([str(seg.start_time), str(seg.end_time), spk, seg.text])

            if rtype in ("meeting_report", "meeting_minutes"):
                items = ActionItem.objects.filter(meeting=meeting)
                lines.append("")
                lines.append("## Action Items")
                for item in items:
                    lines.append(f"- [{item.priority}] {item.title} ({item.review_status})")

        elif rtype == "action_items":
            qs = ActionItem.objects.filter(meeting=meeting) if meeting else ActionItem.objects.all()[:200]
            lines.append("MeetingMind Action Items Report")
            rows.append(["Title", "Priority", "Status", "Mentioned Owner", "Suggested Deadline"])
            for a in qs:
                lines.append(f"- [{a.priority}] {a.title} | Status: {a.review_status}")
                rows.append([a.title, a.priority, a.review_status, a.mentioned_assignee_name, str(a.suggested_deadline or "")])

        elif rtype == "tasks":
            qs = Task.objects.filter(organization=export_job.organization) if export_job.organization else Task.objects.filter(assignee=export_job.user)
            lines.append("MeetingMind Task Report")
            rows.append(["Title", "Status", "Priority", "Due Date", "Assignee"])
            for t in qs[:500]:
                assignee = t.assignee.email if t.assignee else "Unassigned"
                lines.append(f"- [{t.status}] {t.title} | Priority: {t.priority} | Due: {t.due_date or 'N/A'} | {assignee}")
                rows.append([t.title, t.status, t.priority, str(t.due_date or ""), assignee])

        else:
            lines.append("MeetingMind Analytics Export")
            rows.append(["Metric", "Value"])

        if not rows:
            rows = [["Line"], *[[line] for line in lines]]
        return lines, rows

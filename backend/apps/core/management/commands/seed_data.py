import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.core.management.utils import get_random_secret_key
from django.db import transaction
from django.utils import timezone

from apps.action_items.models import ActionItem
from apps.audit.services import AuditService
from apps.core.models import SystemConfiguration
from apps.diarization.models import Speaker
from apps.meetings.models import Meeting, MeetingAgenda, MeetingParticipant
from apps.notifications.models import Notification
from apps.organizations.models import Organization, OrganizationMembership
from apps.rbac.services import RBACService
from apps.scheduling.models import CalendarEvent
from apps.summarization.models import MeetingDecision, SummaryVersion
from apps.tasks.models import Task, TaskComment, TaskHistory
from apps.transcription.models import Transcription, TranscriptSegment
from apps.workspaces.models import Workspace, WorkspaceActivityLog, WorkspaceMembership

User = get_user_model()


class Command(BaseCommand):
    help = "Seed realistic initial data for MeetingMind across all modules and RBAC roles."

    @transaction.atomic
    def handle(self, *args, **options):
        RBACService.seed_defaults()
        demo_pass = os.environ.get("SEED_DEMO_CREDENTIAL") or get_random_secret_key()[:16]

        # 1. Create Users for all 8 RBAC roles
        users_spec = [
            ("superadmin@meetingmind.local", "Elena", "Vance", "Platform Administrator", True),
            ("admin@acme.local", "Marcus", "Reed", "VP of Engineering", False),
            ("wsadmin@acme.local", "Priya", "Nair", "Engineering Manager", False),
            ("manager@acme.local", "David", "Kim", "Technical Program Manager", False),
            ("lead@acme.local", "Sofia", "Martinez", "Backend Team Lead", False),
            ("member@acme.local", "Alex", "Chen", "Senior Software Engineer", False),
            ("viewer@acme.local", "Jordan", "Blake", "Product Stakeholder", False),
            ("auditor@acme.local", "Hannah", "Brooks", "Security & Compliance Auditor", False),
        ]
        users: dict[str, User] = {}
        for email, first, last, title, is_super in users_spec:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first,
                    "last_name": last,
                    "job_title": title,
                    "is_active": True,
                    "is_email_verified": True,
                    "is_staff": is_super,
                    "is_superuser": is_super,
                },
            )
            if created:
                user.set_password(demo_pass)
                user.save()
            users[email] = user

        # 2. Organizations
        org1, _ = Organization.objects.get_or_create(
            slug="acme-engineering",
            defaults={
                "name": "Acme Engineering",
                "description": "Core engineering and product delivery organization.",
                "industry": "Software & Cloud",
                "website": "https://acme.example.com",
                "owner": users["admin@acme.local"],
            },
        )
        org2, _ = Organization.objects.get_or_create(
            slug="nova-product-studio",
            defaults={
                "name": "Nova Product Studio",
                "description": "Design and client advisory studio.",
                "industry": "Digital Consulting",
                "owner": users["superadmin@meetingmind.local"],
            },
        )

        # 3. Organization Memberships & RBAC Roles
        role_map = [
            ("admin@acme.local", "organization_admin"),
            ("wsadmin@acme.local", "workspace_admin"),
            ("manager@acme.local", "meeting_manager"),
            ("lead@acme.local", "team_lead"),
            ("member@acme.local", "member"),
            ("viewer@acme.local", "viewer"),
            ("auditor@acme.local", "auditor"),
        ]
        for email, role_slug in role_map:
            u = users[email]
            OrganizationMembership.objects.get_or_create(
                organization=org1,
                user=u,
                defaults={"role_slug": role_slug, "is_active": True},
            )
            RBACService.assign_role(
                user=u,
                role_slug=role_slug,
                organization_id=org1.id,
                actor=users["superadmin@meetingmind.local"],
                reason="Initial seed data",
            )

        # 4. Workspaces
        ws_core, _ = Workspace.objects.get_or_create(
            organization=org1,
            slug="core-platform",
            defaults={
                "name": "Core Platform",
                "description": "Backend API, infrastructure, and AI pipeline engineering.",
                "visibility": "organization",
                "created_by": users["admin@acme.local"],
            },
        )
        ws_product, _ = Workspace.objects.get_or_create(
            organization=org1,
            slug="product-strategy",
            defaults={
                "name": "Product Strategy",
                "description": "Quarterly roadmap, customer feedback, and release planning.",
                "visibility": "private",
                "created_by": users["wsadmin@acme.local"],
            },
        )
        Workspace.objects.get_or_create(
            organization=org2,
            slug="client-engagements",
            defaults={
                "name": "Client Engagements",
                "description": "External client discovery and delivery syncs.",
                "visibility": "private",
                "created_by": users["superadmin@meetingmind.local"],
            },
        )

        for email, role_slug in role_map[:6]:
            WorkspaceMembership.objects.get_or_create(
                workspace=ws_core,
                user=users[email],
                defaults={
                    "role_slug": role_slug,
                    "is_active": True,
                    "added_by": users["admin@acme.local"],
                },
            )
            RBACService.assign_role(
                user=users[email],
                role_slug=role_slug,
                organization_id=org1.id,
                workspace_id=ws_core.id,
                actor=users["admin@acme.local"],
            )

        WorkspaceActivityLog.objects.get_or_create(
            workspace=ws_core,
            action="workspace.seeded",
            defaults={"actor": users["admin@acme.local"], "details": {"source": "seed_data"}},
        )

        # 5. Meetings (Completed Analysis + Scheduled)
        now = timezone.now()
        m1, m1_created = Meeting.objects.get_or_create(
            organization=org1,
            workspace=ws_core,
            title="Q4 Architecture & AI Pipeline Review",
            defaults={
                "organizer": users["manager@acme.local"],
                "description": "Review asynchronous Whisper transcription, speaker diarization accuracy, and Q4 release milestones.",
                "meeting_type": "review",
                "category": "Architecture",
                "tags": ["ai-pipeline", "q4", "reliability"],
                "scheduled_start": now - timedelta(days=2),
                "scheduled_end": now - timedelta(days=2) + timedelta(minutes=45),
                "duration_minutes": 45,
                "status": "analysis_completed",
                "location_or_link": "https://meet.acme.example.com/arch-review",
            },
        )
        Meeting.objects.get_or_create(
            organization=org1,
            workspace=ws_core,
            title="Sprint 14 Planning & Task Triage",
            defaults={
                "organizer": users["lead@acme.local"],
                "description": "Prioritize upcoming API performance improvements and RBAC audit items.",
                "meeting_type": "planning",
                "category": "Sprint Planning",
                "tags": ["sprint-14", "backend"],
                "scheduled_start": now + timedelta(days=1, hours=2),
                "scheduled_end": now + timedelta(days=1, hours=3),
                "duration_minutes": 60,
                "status": "scheduled",
                "location_or_link": "Conference Room B",
            },
        )

        if m1_created:
            for u, role in [
                (users["manager@acme.local"], "organizer"),
                (users["lead@acme.local"], "presenter"),
                (users["member@acme.local"], "participant"),
            ]:
                MeetingParticipant.objects.get_or_create(
                    meeting=m1,
                    email=u.email,
                    defaults={
                        "user": u,
                        "display_name": u.full_name,
                        "role": role,
                        "attendance_status": "attended",
                    },
                )

            MeetingAgenda.objects.get_or_create(
                meeting=m1,
                title="Review Celery worker concurrency & retry policy",
                defaults={"duration_minutes": 15, "order": 1, "is_completed": True},
            )
            MeetingAgenda.objects.get_or_create(
                meeting=m1,
                title="Finalize Q4 release checklist",
                defaults={"duration_minutes": 20, "order": 2, "is_completed": True},
            )

            # Speakers
            p_lead = MeetingParticipant.objects.get(meeting=m1, email=users["lead@acme.local"].email)
            p_member = MeetingParticipant.objects.get(meeting=m1, email=users["member@acme.local"].email)
            spk1 = Speaker.objects.create(
                meeting=m1,
                speaker_label="Speaker 1",
                display_name=users["lead@acme.local"].full_name,
                participant=p_lead,
                is_unknown=False,
                color="#2563EB",
                total_speaking_seconds=142.0,
                segment_count=2,
            )
            spk2 = Speaker.objects.create(
                meeting=m1,
                speaker_label="Speaker 2",
                display_name=users["member@acme.local"].full_name,
                participant=p_member,
                is_unknown=False,
                color="#059669",
                total_speaking_seconds=118.0,
                segment_count=2,
            )

            # Transcription & Segments
            segments_text = [
                (spk1, "Speaker 1", 0.0, 68.0, "Let's review our Celery pipeline latency for long audio recordings."),
                (spk2, "Speaker 2", 69.0, 130.0, "Chunked uploads are working reliably. We should add an automated retry alert if Whisper times out."),
                (spk1, "Speaker 1", 131.0, 205.0, "Agreed. Let's also confirm we never auto-assign action items without human review."),
                (spk2, "Speaker 2", 206.0, 263.0, "I will update the deployment guide and run the security audit before Friday."),
            ]
            full_text = " ".join(s[4] for s in segments_text)
            transcript = Transcription.objects.create(
                meeting=m1,
                version=1,
                is_current=True,
                language="en",
                provider="openai_whisper",
                status="completed",
                full_text=full_text,
                word_count=len(full_text.split()),
            )
            for idx, (spk, lbl, st, en, txt) in enumerate(segments_text):
                TranscriptSegment.objects.create(
                    transcription=transcript,
                    speaker=spk,
                    speaker_label=lbl,
                    sequence_number=idx,
                    start_time=st,
                    end_time=en,
                    text=txt,
                    confidence=0.96,
                )

            # Summary & Decisions
            summary = SummaryVersion.objects.create(
                meeting=m1,
                transcription=transcript,
                version=1,
                is_current=True,
                summary_length="medium",
                executive_summary="The engineering team reviewed the asynchronous AI pipeline, confirmed chunked audio upload stability, and agreed to enforce human review before assigning extracted tasks.",
                detailed_summary="Sofia and Alex evaluated Celery worker performance for long-form recordings. They agreed to configure retry alerting for STT timeouts, keep human-in-the-loop verification for uncertain action-item owners, and complete the security audit ahead of Friday's release.",
                key_points=[
                    "Chunked audio upload pipeline is stable under load.",
                    "Add automated retry alert for STT provider timeouts.",
                    "Maintain human review gate before task ownership assignment.",
                ],
                topics=["AI Pipeline", "Reliability", "Security Audit"],
                keywords=["Celery", "Whisper", "chunked upload", "RBAC"],
                problems_discussed=["Potential STT timeout on large recordings"],
                suggestions=["Add retry alerting and monitor queue depth"],
                unresolved_questions=["Should default data retention stay 365 days for enterprise tiers?"],
                highlights=["Zero cross-tenant isolation issues found in audit"],
                conclusions="Proceed with Q4 release after completing the security audit.",
                sentiment="positive",
                provider="openai",
            )
            MeetingDecision.objects.create(
                meeting=m1,
                summary=summary,
                title="Require human review before confirming AI-extracted task ownership",
                description="Action items remain unassigned until reviewed by a Meeting Manager or Team Lead.",
                decision_owner=users["lead@acme.local"].full_name,
                status="confirmed",
            )

            # Action Items (1 pending review with uncertain owner, 1 converted to task)
            ActionItem.objects.create(
                meeting=m1,
                transcription=transcript,
                title="Configure STT timeout retry alerting",
                description="Add monitoring alert when Celery STT task retries exceed threshold.",
                mentioned_assignee_name="Alex",
                confirmed_assignee=None,
                is_owner_uncertain=True,
                priority="high",
                suggested_deadline=timezone.localdate() + timedelta(days=3),
                source_segment_text="We should add an automated retry alert if Whisper times out.",
                extraction_confidence=0.91,
                review_status="pending_review",
            )
            converted_ai = ActionItem.objects.create(
                meeting=m1,
                transcription=transcript,
                title="Update deployment guide and complete security audit",
                description="Verify MySQL/Redis Docker setup and RBAC permission boundaries before release.",
                mentioned_assignee_name="Alex Chen",
                confirmed_assignee=users["member@acme.local"],
                is_owner_uncertain=False,
                priority="high",
                suggested_deadline=timezone.localdate() + timedelta(days=2),
                confirmed_deadline=timezone.localdate() + timedelta(days=2),
                source_segment_text="I will update the deployment guide and run the security audit before Friday.",
                extraction_confidence=0.95,
                review_status="converted",
                reviewed_by=users["manager@acme.local"],
            )

            # Tasks
            t1 = Task.objects.create(
                organization=org1,
                workspace=ws_core,
                meeting=m1,
                action_item_id=converted_ai.id,
                title="Update deployment guide and complete security audit",
                description="Verify MySQL/Redis Docker setup and RBAC permission boundaries before release.",
                assignee=users["member@acme.local"],
                created_by=users["manager@acme.local"],
                priority="high",
                status="in_progress",
                due_date=timezone.localdate() + timedelta(days=2),
            )
            converted_ai.linked_task_id = t1.id
            converted_ai.save(update_fields=["linked_task_id", "updated_at"])

            TaskComment.objects.create(
                task=t1,
                author=users["member@acme.local"],
                content="Docker Compose healthchecks verified. Finalizing RBAC audit checklist today.",
            )
            TaskHistory.objects.create(
                task=t1,
                actor=users["member@acme.local"],
                action="status_changed",
                old_value="pending",
                new_value="in_progress",
            )

            Task.objects.get_or_create(
                organization=org1,
                workspace=ws_core,
                title="Verify backup & restore runbook for MySQL",
                defaults={
                    "assignee": users["lead@acme.local"],
                    "created_by": users["admin@acme.local"],
                    "priority": "medium",
                    "status": "completed",
                    "due_date": timezone.localdate() - timedelta(days=1),
                    "completed_at": now - timedelta(hours=12),
                },
            )

            CalendarEvent.objects.get_or_create(
                organization=org1,
                workspace=ws_core,
                title="Q4 Release Readiness Checkpoint",
                defaults={
                    "created_by": users["manager@acme.local"],
                    "event_type": "reminder",
                    "start_time": now + timedelta(days=2, hours=4),
                    "end_time": now + timedelta(days=2, hours=5),
                },
            )

            Notification.objects.get_or_create(
                user=users["member@acme.local"],
                event_type="task_assigned",
                title="New task assigned: Update deployment guide and complete security audit",
                defaults={
                    "message": "Assigned from Q4 Architecture & AI Pipeline Review.",
                    "resource_type": "Task",
                    "resource_id": str(t1.id),
                },
            )

        SystemConfiguration.objects.get_or_create(
            key="DEFAULT_DATA_RETENTION_DAYS",
            defaults={
                "value": "365",
                "value_type": "integer",
                "category": "privacy",
                "description": "Default retention period in days for meeting recordings and transcripts.",
                "updated_by": users["superadmin@meetingmind.local"],
            },
        )

        AuditService.log(
            actor=users["superadmin@meetingmind.local"],
            action="system.seed_data_executed",
            resource_type="System",
            resource_id="seed_data",
            organization_id=org1.id,
            metadata={"demo_users": len(users_spec)},
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded MeetingMind demo data successfully! Initial credential: {demo_pass}"
            )
        )

export interface User {
  id: string;
  email: string;
  first_name: string;
  last_name: string;
  full_name: string;
  avatar?: string | null;
  job_title: string;
  phone: string;
  timezone: string;
  is_active: boolean;
  is_staff: boolean;
  is_superuser: boolean;
  is_email_verified: boolean;
  mfa_enabled: boolean;
  last_login?: string | null;
  last_login_ip?: string | null;
  created_at: string;
  roles: string[];
  permissions: string[];
}

export interface Organization {
  id: string;
  name: string;
  slug: string;
  description: string;
  industry: string;
  website: string;
  data_retention_days: number;
  allow_ai_training: boolean;
  owner: string;
  member_count: number;
  workspace_count: number;
  created_at: string;
  updated_at: string;
}

export interface OrganizationMembership {
  id: string;
  organization: string;
  user: string;
  user_details: {
    id: string;
    email: string;
    first_name: string;
    last_name: string;
    full_name: string;
    job_title: string;
  };
  role_slug: string;
  is_active: boolean;
  joined_at: string;
}

export interface Workspace {
  id: string;
  organization: string;
  organization_name: string;
  name: string;
  slug: string;
  description: string;
  visibility: "private" | "organization";
  settings_json: Record<string, any>;
  created_by: string;
  member_count: number;
  created_at: string;
  updated_at: string;
}

export type MeetingStatus =
  | "scheduled"
  | "recording_uploaded"
  | "queued"
  | "processing"
  | "transcription_completed"
  | "analysis_completed"
  | "failed"
  | "archived";

export interface MeetingParticipant {
  id: string;
  meeting: string;
  user?: string | null;
  email: string;
  display_name: string;
  role: string;
  attendance_status: string;
}

export interface MeetingAgenda {
  id: string;
  meeting: string;
  title: string;
  description: string;
  duration_minutes: number;
  order: number;
  is_completed: boolean;
}

export interface Meeting {
  id: string;
  organization: string;
  organization_name: string;
  workspace: string;
  workspace_name: string;
  organizer: string;
  organizer_details?: { full_name: string; email: string };
  title: string;
  description: string;
  meeting_type: string;
  category: string;
  tags: string[];
  scheduled_start: string;
  scheduled_end?: string | null;
  duration_minutes: number;
  status: MeetingStatus;
  location_or_link: string;
  notes: string;
  is_confidential: boolean;
  participants: MeetingParticipant[];
  agendas: MeetingAgenda[];
  created_at: string;
  updated_at: string;
}

export interface MeetingRecording {
  id: string;
  meeting: string;
  file_name: string;
  file_size: number;
  mime_type: string;
  audio_format: string;
  duration_seconds: number;
  upload_status: string;
  total_chunks: number;
  uploaded_chunks: number;
  is_current: boolean;
  download_url: string;
  created_at: string;
}

export interface AudioProcessingJob {
  id: string;
  meeting: string;
  recording: string;
  job_type: string;
  status: "queued" | "running" | "completed" | "failed" | "retrying";
  progress_percent: number;
  current_step: string;
  error_message: string;
  created_at: string;
}

export interface TranscriptSegment {
  id: string;
  transcription: string;
  speaker?: string | null;
  speaker_label: string;
  speaker_display_name: string;
  sequence_number: number;
  start_time: number;
  end_time: number;
  text: string;
  confidence?: number | null;
  is_edited: boolean;
}

export interface Transcription {
  id: string;
  meeting: string;
  version: number;
  is_current: boolean;
  language: string;
  provider: string;
  status: string;
  full_text: string;
  word_count: number;
  edit_note: string;
  segments: TranscriptSegment[];
  created_at: string;
}

export interface Speaker {
  id: string;
  meeting: string;
  speaker_label: string;
  display_name: string;
  participant?: string | null;
  participant_email?: string | null;
  is_unknown: boolean;
  color: string;
  total_speaking_seconds: number;
  segment_count: number;
}

export interface SummaryVersion {
  id: string;
  meeting: string;
  version: number;
  is_current: boolean;
  summary_length: "short" | "medium" | "detailed";
  executive_summary: string;
  detailed_summary: string;
  key_points: string[];
  topics: string[];
  keywords: string[];
  problems_discussed: string[];
  suggestions: string[];
  unresolved_questions: string[];
  highlights: string[];
  conclusions: string;
  sentiment: string;
  decisions: Array<{
    id: string;
    title: string;
    description: string;
    decision_owner: string;
    status: string;
  }>;
  created_at: string;
}

export interface ActionItem {
  id: string;
  meeting: string;
  title: string;
  description: string;
  mentioned_assignee_name: string;
  confirmed_assignee?: string | null;
  confirmed_assignee_details?: { id: string; full_name: string; email: string } | null;
  is_owner_uncertain: boolean;
  priority: "low" | "medium" | "high" | "urgent";
  suggested_deadline?: string | null;
  confirmed_deadline?: string | null;
  source_segment_text: string;
  extraction_confidence?: number | null;
  review_status: "pending_review" | "approved" | "rejected" | "converted";
  is_duplicate: boolean;
  linked_task_id?: string | null;
  created_at: string;
}

export type TaskStatus = "pending" | "accepted" | "in_progress" | "blocked" | "completed" | "cancelled";

export interface Task {
  id: string;
  organization: string;
  workspace: string;
  meeting?: string | null;
  meeting_title?: string | null;
  title: string;
  description: string;
  assignee?: string | null;
  assignee_details?: { id: string; full_name: string; email: string } | null;
  created_by_details?: { id: string; full_name: string; email: string } | null;
  priority: "low" | "medium" | "high" | "urgent";
  status: TaskStatus;
  due_date?: string | null;
  completed_at?: string | null;
  is_overdue: boolean;
  comments: Array<{
    id: string;
    author_details?: { full_name: string; email: string };
    content: string;
    created_at: string;
  }>;
  history: Array<{
    id: string;
    action: string;
    actor_email?: string | null;
    old_value: string;
    new_value: string;
    created_at: string;
  }>;
  created_at: string;
}

export interface NotificationItem {
  id: string;
  event_type: string;
  title: string;
  message: string;
  resource_type: string;
  resource_id: string;
  is_read: boolean;
  read_at?: string | null;
  created_at: string;
}

export interface AuditLog {
  id: string;
  actor_email?: string | null;
  actor_name?: string | null;
  action: string;
  resource_type: string;
  resource_id: string;
  organization_id?: string | null;
  ip_address?: string | null;
  metadata: Record<string, any>;
  created_at: string;
}

export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

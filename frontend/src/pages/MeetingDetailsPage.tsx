import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Archive,
  FileAudio,
  FileText,
  ListChecks,
  Play,
  Sparkles,
  Trash2,
  Upload,
  Users,
} from "lucide-react";
import { meetingApi, recordingApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ConfirmDialog } from "@/components/ui/ConfirmDialog";
import type { Meeting, MeetingRecording } from "@/types";

export function MeetingDetailsPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const navigate = useNavigate();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [deleteOpen, setDeleteOpen] = useState(false);
  const [newParticipantEmail, setNewParticipantEmail] = useState("");
  const [newAgendaTitle, setNewAgendaTitle] = useState("");

  const { data: meeting, isLoading } = useQuery<Meeting>({
    queryKey: ["meeting", meetingId],
    queryFn: async () => (await meetingApi.get(meetingId!)).data,
    enabled: !!meetingId,
  });

  const { data: recordingsData } = useQuery({
    queryKey: ["meeting-recordings", meetingId],
    queryFn: async () => (await recordingApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const archiveMutation = useMutation({
    mutationFn: () => meetingApi.archive(meetingId!),
    onSuccess: () => {
      addToast({ type: "success", title: "Meeting archived" });
      queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: () => meetingApi.delete(meetingId!),
    onSuccess: () => {
      addToast({ type: "success", title: "Meeting deleted" });
      navigate("/meetings");
    },
  });

  const addParticipantMutation = useMutation({
    mutationFn: () => meetingApi.addParticipant(meetingId!, { email: newParticipantEmail }),
    onSuccess: () => {
      addToast({ type: "success", title: "Participant added" });
      setNewParticipantEmail("");
      queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] });
    },
  });

  const addAgendaMutation = useMutation({
    mutationFn: () => meetingApi.addAgenda(meetingId!, { title: newAgendaTitle }),
    onSuccess: () => {
      addToast({ type: "success", title: "Agenda item added" });
      setNewAgendaTitle("");
      queryClient.invalidateQueries({ queryKey: ["meeting", meetingId] });
    },
  });

  if (isLoading || !meeting) {
    return <p className="text-sm text-slate-500">Loading meeting details...</p>;
  }

  const recordings: MeetingRecording[] = recordingsData?.results || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-900">{meeting.title}</h1>
            <StatusBadge status={meeting.status} />
          </div>
          <p className="mt-1 text-sm text-slate-600">
            {meeting.organization_name} / {meeting.workspace_name} ·{" "}
            {new Date(meeting.scheduled_start).toLocaleString()} ({meeting.duration_minutes} mins)
          </p>
        </div>

        <div className="flex flex-wrap gap-2">
          <Link to={`/meetings/${meeting.id}/upload`} className="btn-primary">
            <Upload className="h-4 w-4" /> Upload Recording
          </Link>
          <button onClick={() => archiveMutation.mutate()} className="btn-secondary">
            <Archive className="h-4 w-4" /> Archive
          </button>
          <button onClick={() => setDeleteOpen(true)} className="btn-danger">
            <Trash2 className="h-4 w-4" /> Delete
          </button>
        </div>
      </div>

      {/* Quick Module Navigation */}
      <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        <Link to={`/meetings/${meeting.id}/player`} className="card p-4 hover:border-brand-400 flex items-center gap-3">
          <Play className="h-5 w-5 text-brand-600" />
          <div>
            <p className="text-sm font-semibold">Audio Player</p>
            <p className="text-xs text-slate-500">{recordings.length} recording(s)</p>
          </div>
        </Link>
        <Link to={`/meetings/${meeting.id}/transcript`} className="card p-4 hover:border-brand-400 flex items-center gap-3">
          <FileText className="h-5 w-5 text-brand-600" />
          <div>
            <p className="text-sm font-semibold">Transcript</p>
            <p className="text-xs text-slate-500">View & edit versions</p>
          </div>
        </Link>
        <Link to={`/meetings/${meeting.id}/speakers`} className="card p-4 hover:border-brand-400 flex items-center gap-3">
          <Users className="h-5 w-5 text-brand-600" />
          <div>
            <p className="text-sm font-semibold">Speakers</p>
            <p className="text-xs text-slate-500">Diarization & mapping</p>
          </div>
        </Link>
        <Link to={`/meetings/${meeting.id}/summary`} className="card p-4 hover:border-brand-400 flex items-center gap-3">
          <Sparkles className="h-5 w-5 text-brand-600" />
          <div>
            <p className="text-sm font-semibold">AI Summary</p>
            <p className="text-xs text-slate-500">Decisions & insights</p>
          </div>
        </Link>
        <Link to={`/meetings/${meeting.id}/action-items`} className="card p-4 hover:border-brand-400 flex items-center gap-3">
          <ListChecks className="h-5 w-5 text-brand-600" />
          <div>
            <p className="text-sm font-semibold">Action Items</p>
            <p className="text-xs text-slate-500">Review & assign</p>
          </div>
        </Link>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-5 lg:col-span-2 space-y-5">
          <div>
            <h2 className="text-base font-semibold text-slate-900">Meeting Details</h2>
            <p className="mt-2 text-sm text-slate-700 whitespace-pre-line">
              {meeting.description || "No description provided."}
            </p>
            {meeting.location_or_link && (
              <p className="mt-2 text-xs text-slate-500">
                Location / Link: <span className="font-medium text-slate-700">{meeting.location_or_link}</span>
              </p>
            )}
          </div>

          <div className="border-t border-slate-100 pt-4">
            <h3 className="text-sm font-semibold text-slate-900 mb-3">Agenda</h3>
            <ul className="space-y-2 mb-3">
              {meeting.agendas.map((ag) => (
                <li key={ag.id} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-sm">
                  <span>{ag.title}</span>
                  <span className="text-xs text-slate-500">{ag.duration_minutes}m</span>
                </li>
              ))}
            </ul>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (newAgendaTitle.trim()) addAgendaMutation.mutate();
              }}
              className="flex gap-2"
            >
              <input
                className="input-field"
                placeholder="Add agenda item..."
                value={newAgendaTitle}
                onChange={(e) => setNewAgendaTitle(e.target.value)}
              />
              <button type="submit" className="btn-secondary shrink-0">
                Add
              </button>
            </form>
          </div>
        </div>

        <div className="card p-5 space-y-4">
          <h2 className="text-base font-semibold text-slate-900">
            Participants ({meeting.participants.length})
          </h2>
          <ul className="space-y-2">
            {meeting.participants.map((p) => (
              <li key={p.id} className="flex items-center justify-between text-sm">
                <div className="min-w-0">
                  <p className="truncate font-medium text-slate-900">{p.display_name || p.email}</p>
                  <p className="truncate text-xs text-slate-500">{p.email}</p>
                </div>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs capitalize text-slate-600">
                  {p.role}
                </span>
              </li>
            ))}
          </ul>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              if (newParticipantEmail.trim()) addParticipantMutation.mutate();
            }}
            className="flex gap-2 pt-2"
          >
            <input
              type="email"
              className="input-field"
              placeholder="Invite email..."
              value={newParticipantEmail}
              onChange={(e) => setNewParticipantEmail(e.target.value)}
            />
            <button type="submit" className="btn-secondary shrink-0">
              Add
            </button>
          </form>

          {recordings.length > 0 && (
            <div className="border-t border-slate-100 pt-4">
              <h3 className="text-sm font-semibold text-slate-900 mb-2">Recordings</h3>
              {recordings.map((r) => (
                <div key={r.id} className="flex items-center justify-between text-xs py-1">
                  <span className="flex items-center gap-1.5 truncate">
                    <FileAudio className="h-4 w-4 text-brand-600 shrink-0" />
                    {r.file_name}
                  </span>
                  <span className="text-slate-500 uppercase">{r.audio_format}</span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      <ConfirmDialog
        open={deleteOpen}
        onClose={() => setDeleteOpen(false)}
        onConfirm={() => deleteMutation.mutate()}
        title="Delete Meeting"
        description="Are you sure you want to delete this meeting? Recordings and transcripts will be soft-deleted."
        confirmLabel="Delete Meeting"
        isDanger
        isLoading={deleteMutation.isPending}
      />
    </div>
  );
}

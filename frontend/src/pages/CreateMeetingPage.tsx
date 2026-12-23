import { useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { useMutation, useQuery } from "@tanstack/react-query";
import { meetingApi, workspaceApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";
import type { Workspace } from "@/types";

export function CreateMeetingPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const addToast = useToastStore((s) => s.addToast);

  const [workspace, setWorkspace] = useState(params.get("workspace") || "");
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [meetingType, setMeetingType] = useState("general");
  const [scheduledStart, setScheduledStart] = useState(
    new Date().toISOString().slice(0, 16)
  );
  const [durationMinutes, setDurationMinutes] = useState(45);
  const [participantEmails, setParticipantEmails] = useState("");
  const [locationOrLink, setLocationOrLink] = useState("");
  const [isConfidential, setIsConfidential] = useState(false);

  const { data: wsData } = useQuery({
    queryKey: ["workspaces", activeOrgId],
    queryFn: async () =>
      (await workspaceApi.list({ organization: activeOrgId || undefined })).data,
  });

  const workspaces: Workspace[] = wsData?.results || wsData || [];

  const createMutation = useMutation({
    mutationFn: () =>
      meetingApi.create({
        workspace,
        title,
        description,
        meeting_type: meetingType,
        scheduled_start: new Date(scheduledStart).toISOString(),
        duration_minutes: Number(durationMinutes),
        location_or_link: locationOrLink,
        is_confidential: isConfidential,
        participant_emails: participantEmails
          .split(",")
          .map((e) => e.trim())
          .filter(Boolean),
      }),
    onSuccess: (res) => {
      addToast({ type: "success", title: "Meeting created" });
      navigate(`/meetings/${res.data.id}`);
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to create meeting",
        description: err.response?.data?.detail || "Check workspace permissions and fields.",
      });
    },
  });

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Create Meeting</h1>
        <p className="text-sm text-slate-600">
          Schedule a meeting and invite participants to collaborate.
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          createMutation.mutate();
        }}
        className="card p-6 space-y-4"
      >
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Workspace</label>
          <select
            required
            className="input-field"
            value={workspace}
            onChange={(e) => setWorkspace(e.target.value)}
          >
            <option value="">Select a workspace...</option>
            {workspaces.map((w) => (
              <option key={w.id} value={w.id}>
                {w.organization_name} / {w.name}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Meeting Title</label>
          <input
            required
            className="input-field"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            placeholder="Q4 Product Roadmap Sync"
          />
        </div>

        <div className="grid gap-4 sm:grid-cols-3">
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Type</label>
            <select
              className="input-field"
              value={meetingType}
              onChange={(e) => setMeetingType(e.target.value)}
            >
              <option value="general">General</option>
              <option value="standup">Daily Standup</option>
              <option value="planning">Planning</option>
              <option value="review">Review</option>
              <option value="client">Client Meeting</option>
              <option value="executive">Executive</option>
              <option value="one_on_one">1:1 Meeting</option>
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Start Time</label>
            <input
              type="datetime-local"
              required
              className="input-field"
              value={scheduledStart}
              onChange={(e) => setScheduledStart(e.target.value)}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">
              Duration (mins)
            </label>
            <input
              type="number"
              min={5}
              max={480}
              className="input-field"
              value={durationMinutes}
              onChange={(e) => setDurationMinutes(Number(e.target.value))}
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Participants (comma-separated emails)
          </label>
          <input
            className="input-field"
            value={participantEmails}
            onChange={(e) => setParticipantEmails(e.target.value)}
            placeholder="alex@acme.com, priya@acme.com"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">
            Location or Meeting Link
          </label>
          <input
            className="input-field"
            value={locationOrLink}
            onChange={(e) => setLocationOrLink(e.target.value)}
            placeholder="Conference Room B or https://meet.example.com/abc"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Description</label>
          <textarea
            rows={3}
            className="input-field"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>

        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={isConfidential}
            onChange={(e) => setIsConfidential(e.target.checked)}
            className="rounded border-slate-300"
          />
          Mark meeting as confidential
        </label>

        <div className="flex justify-end gap-3 pt-2">
          <button type="button" className="btn-secondary" onClick={() => navigate("/meetings")}>
            Cancel
          </button>
          <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
            {createMutation.isPending ? "Creating..." : "Create Meeting"}
          </button>
        </div>
      </form>
    </div>
  );
}

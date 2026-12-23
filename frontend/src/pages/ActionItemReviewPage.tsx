import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Check, Plus, Sparkles, X } from "lucide-react";
import { actionItemApi, meetingApi, orgApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { ActionItem, Meeting, OrganizationMembership } from "@/types";

export function ActionItemReviewPage() {
  const { meetingId } = useParams<{ meetingId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [newTitle, setNewTitle] = useState("");
  const [assigneeSelection, setAssigneeSelection] = useState<Record<string, string>>({});
  const [deadlineSelection, setDeadlineSelection] = useState<Record<string, string>>({});

  const { data: meeting } = useQuery<Meeting>({
    queryKey: ["meeting", meetingId],
    queryFn: async () => (await meetingApi.get(meetingId!)).data,
    enabled: !!meetingId,
  });

  const { data: membersData } = useQuery({
    queryKey: ["org-members", meeting?.organization],
    queryFn: async () => (await orgApi.members(meeting!.organization)).data,
    enabled: !!meeting?.organization,
  });

  const { data: itemsData, isLoading } = useQuery({
    queryKey: ["meeting-action-items", meetingId],
    queryFn: async () => (await actionItemApi.list({ meeting: meetingId })).data,
    enabled: !!meetingId,
  });

  const extractMutation = useMutation({
    mutationFn: () => actionItemApi.extract(meetingId!),
    onSuccess: () => {
      addToast({ type: "success", title: "Action items extracted for review" });
      queryClient.invalidateQueries({ queryKey: ["meeting-action-items", meetingId] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Extraction failed",
        description: err.response?.data?.detail || "Ensure a transcript exists and LLM is configured.",
      });
    },
  });

  const createManualMutation = useMutation({
    mutationFn: () =>
      actionItemApi.create({
        meeting: meetingId,
        title: newTitle,
        priority: "medium",
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Action item added" });
      setNewTitle("");
      queryClient.invalidateQueries({ queryKey: ["meeting-action-items", meetingId] });
    },
  });

  const approveMutation = useMutation({
    mutationFn: ({ id, assignee, deadline }: { id: string; assignee?: string; deadline?: string }) =>
      actionItemApi.approve(id, {
        confirmed_assignee: assignee || null,
        confirmed_deadline: deadline || null,
        create_task: true,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Action item approved and converted to task" });
      queryClient.invalidateQueries({ queryKey: ["meeting-action-items", meetingId] });
    },
  });

  const rejectMutation = useMutation({
    mutationFn: (id: string) => actionItemApi.reject(id),
    onSuccess: () => {
      addToast({ type: "info", title: "Action item rejected" });
      queryClient.invalidateQueries({ queryKey: ["meeting-action-items", meetingId] });
    },
  });

  const items: ActionItem[] = itemsData?.results || [];
  const members: OrganizationMembership[] = membersData || [];

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <Link to={`/meetings/${meetingId}`} className="text-xs font-medium text-brand-600 hover:underline">
            Back to Meeting
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-slate-900">Action Item Review</h1>
          <p className="text-sm text-slate-600">
            Verify uncertain task ownership and deadlines before converting into assigned tasks.
          </p>
        </div>
        <button
          onClick={() => extractMutation.mutate()}
          disabled={extractMutation.isPending}
          className="btn-primary"
        >
          <Sparkles className="h-4 w-4" />
          {extractMutation.isPending ? "Extracting..." : "Extract from Transcript"}
        </button>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          if (newTitle.trim()) createManualMutation.mutate();
        }}
        className="card p-4 flex gap-2"
      >
        <input
          className="input-field"
          placeholder="Add manual action item..."
          value={newTitle}
          onChange={(e) => setNewTitle(e.target.value)}
        />
        <button type="submit" className="btn-secondary shrink-0">
          <Plus className="h-4 w-4" /> Add
        </button>
      </form>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading action items...</p>
      ) : items.length === 0 ? (
        <div className="card p-6">
          <p className="text-sm text-slate-600">No action items extracted yet.</p>
        </div>
      ) : (
        <div className="space-y-4">
          {items.map((item) => (
            <div key={item.id} className="card p-5 space-y-3">
              <div className="flex flex-wrap items-start justify-between gap-2">
                <div>
                  <div className="flex items-center gap-2">
                    <h3 className="text-sm font-semibold text-slate-900">{item.title}</h3>
                    <StatusBadge status={item.priority} />
                    <StatusBadge status={item.review_status} />
                    {item.is_owner_uncertain && (
                      <span className="rounded bg-amber-50 px-2 py-0.5 text-[11px] font-medium text-amber-700">
                        Owner Uncertain
                      </span>
                    )}
                  </div>
                  {item.description && (
                    <p className="mt-1 text-sm text-slate-600">{item.description}</p>
                  )}
                  {item.mentioned_assignee_name && (
                    <p className="mt-1 text-xs text-slate-500">
                      Mentioned in transcript: <strong>{item.mentioned_assignee_name}</strong>
                    </p>
                  )}
                </div>
              </div>

              {item.review_status === "pending_review" && (
                <div className="flex flex-wrap items-center gap-3 border-t border-slate-100 pt-3">
                  <select
                    className="input-field w-56 py-1.5 text-xs"
                    value={assigneeSelection[item.id] || ""}
                    onChange={(e) =>
                      setAssigneeSelection((p) => ({ ...p, [item.id]: e.target.value }))
                    }
                  >
                    <option value="">Leave unassigned / select owner</option>
                    {members.map((m) => (
                      <option key={m.user} value={m.user}>
                        {m.user_details.full_name} ({m.user_details.email})
                      </option>
                    ))}
                  </select>

                  <input
                    type="date"
                    className="input-field w-40 py-1.5 text-xs"
                    value={deadlineSelection[item.id] ?? item.suggested_deadline ?? ""}
                    onChange={(e) =>
                      setDeadlineSelection((p) => ({ ...p, [item.id]: e.target.value }))
                    }
                  />

                  <button
                    onClick={() =>
                      approveMutation.mutate({
                        id: item.id,
                        assignee: assigneeSelection[item.id],
                        deadline: deadlineSelection[item.id] || item.suggested_deadline || undefined,
                      })
                    }
                    className="btn-primary py-1.5 px-3 text-xs"
                  >
                    <Check className="h-3.5 w-3.5" /> Approve & Create Task
                  </button>
                  <button
                    onClick={() => rejectMutation.mutate(item.id)}
                    className="btn-secondary py-1.5 px-3 text-xs"
                  >
                    <X className="h-3.5 w-3.5" /> Reject
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

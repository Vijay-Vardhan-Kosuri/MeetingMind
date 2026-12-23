import { useState } from "react";
import { Link } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { CheckSquare, Plus } from "lucide-react";
import { taskApi, workspaceApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";
import { Modal } from "@/components/ui/Modal";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { EmptyState } from "@/components/ui/EmptyState";
import type { Task, Workspace } from "@/types";

export function TaskDashboardPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [scope, setScope] = useState<"all" | "mine" | "created" | "overdue">("all");
  const [statusFilter, setStatusFilter] = useState("");
  const [open, setOpen] = useState(false);
  const [title, setTitle] = useState("");
  const [workspace, setWorkspace] = useState("");
  const [priority, setPriority] = useState("medium");
  const [dueDate, setDueDate] = useState("");

  const { data, isLoading } = useQuery({
    queryKey: ["tasks", activeOrgId, scope, statusFilter],
    queryFn: async () =>
      (
        await taskApi.list({
          organization: activeOrgId || undefined,
          scope: scope === "all" ? undefined : scope,
          status: statusFilter || undefined,
        })
      ).data,
  });

  const { data: wsData } = useQuery({
    queryKey: ["workspaces", activeOrgId],
    queryFn: async () => (await workspaceApi.list({ organization: activeOrgId || undefined })).data,
  });

  const createMutation = useMutation({
    mutationFn: () =>
      taskApi.create({
        workspace,
        title,
        priority,
        due_date: dueDate || null,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Task created" });
      setOpen(false);
      setTitle("");
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Failed to create task",
        description: err.response?.data?.detail || "Permission denied.",
      });
    },
  });

  const tasks: Task[] = data?.results || [];
  const workspaces: Workspace[] = wsData?.results || wsData || [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Tasks & Deadlines</h1>
          <p className="text-sm text-slate-600">
            Track assigned responsibilities, deadlines, and team progress.
          </p>
        </div>
        <button onClick={() => setOpen(true)} className="btn-primary">
          <Plus className="h-4 w-4" /> New Task
        </button>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex gap-1 rounded-lg bg-slate-200/70 p-1">
          {[
            { id: "all", label: "All Team Tasks" },
            { id: "mine", label: "Assigned to Me" },
            { id: "created", label: "Created by Me" },
            { id: "overdue", label: "Overdue" },
          ].map((tab) => (
            <button
              key={tab.id}
              onClick={() => setScope(tab.id as any)}
              className={`rounded-md px-3 py-1.5 text-xs font-medium transition-colors ${
                scope === tab.id ? "bg-white text-slate-900 shadow-sm" : "text-slate-600"
              }`}
            >
              {tab.label}
            </button>
          ))}
        </div>

        <select
          className="input-field w-44 py-1.5 text-xs"
          value={statusFilter}
          onChange={(e) => setStatusFilter(e.target.value)}
        >
          <option value="">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="accepted">Accepted</option>
          <option value="in_progress">In Progress</option>
          <option value="blocked">Blocked</option>
          <option value="completed">Completed</option>
          <option value="cancelled">Cancelled</option>
        </select>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading tasks...</p>
      ) : tasks.length === 0 ? (
        <EmptyState
          icon={<CheckSquare className="h-10 w-10" />}
          title="No tasks found"
          description="Approve extracted action items or create a task manually."
        />
      ) : (
        <div className="card overflow-hidden">
          <table className="min-w-full divide-y divide-slate-200 text-sm">
            <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-4 py-3">Task</th>
                <th className="px-4 py-3">Assignee</th>
                <th className="px-4 py-3">Priority</th>
                <th className="px-4 py-3">Due Date</th>
                <th className="px-4 py-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 bg-white">
              {tasks.map((t) => (
                <tr key={t.id} className="hover:bg-slate-50">
                  <td className="px-4 py-3">
                    <Link to={`/tasks/${t.id}`} className="font-medium text-slate-900 hover:text-brand-600">
                      {t.title}
                    </Link>
                    {t.meeting_title && (
                      <p className="text-xs text-slate-500">From: {t.meeting_title}</p>
                    )}
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    {t.assignee_details?.full_name || "Unassigned"}
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={t.priority} />
                  </td>
                  <td className="px-4 py-3 text-slate-600">
                    <span className={t.is_overdue ? "font-semibold text-red-600" : ""}>
                      {t.due_date || "No deadline"}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <StatusBadge status={t.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <Modal open={open} onClose={() => setOpen(false)} title="Create Task">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            createMutation.mutate();
          }}
          className="space-y-4"
        >
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Workspace</label>
            <select
              required
              className="input-field"
              value={workspace}
              onChange={(e) => setWorkspace(e.target.value)}
            >
              <option value="">Select workspace...</option>
              {workspaces.map((w) => (
                <option key={w.id} value={w.id}>
                  {w.name}
                </option>
              ))}
            </select>
          </div>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Title</label>
            <input
              required
              className="input-field"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Priority</label>
              <select
                className="input-field"
                value={priority}
                onChange={(e) => setPriority(e.target.value)}
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
                <option value="urgent">Urgent</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-slate-700 mb-1">Due Date</label>
              <input
                type="date"
                className="input-field"
                value={dueDate}
                onChange={(e) => setDueDate(e.target.value)}
              />
            </div>
          </div>
          <div className="flex justify-end gap-2">
            <button type="button" className="btn-secondary" onClick={() => setOpen(false)}>
              Cancel
            </button>
            <button type="submit" className="btn-primary" disabled={createMutation.isPending}>
              Create Task
            </button>
          </div>
        </form>
      </Modal>
    </div>
  );
}

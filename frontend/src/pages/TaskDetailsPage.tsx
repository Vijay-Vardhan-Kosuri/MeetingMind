import { useState } from "react";
import { Link, useParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { taskApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { Task, TaskStatus } from "@/types";

export function TaskDetailsPage() {
  const { taskId } = useParams<{ taskId: string }>();
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const [comment, setComment] = useState("");

  const { data: task, isLoading } = useQuery<Task>({
    queryKey: ["task", taskId],
    queryFn: async () => (await taskApi.get(taskId!)).data,
    enabled: !!taskId,
  });

  const statusMutation = useMutation({
    mutationFn: (status: TaskStatus) => taskApi.update(taskId!, { status }),
    onSuccess: () => {
      addToast({ type: "success", title: "Task status updated" });
      queryClient.invalidateQueries({ queryKey: ["task", taskId] });
    },
  });

  const commentMutation = useMutation({
    mutationFn: () => taskApi.addComment(taskId!, comment),
    onSuccess: () => {
      setComment("");
      queryClient.invalidateQueries({ queryKey: ["task", taskId] });
    },
  });

  if (isLoading || !task) {
    return <p className="text-sm text-slate-500">Loading task...</p>;
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div>
        <Link to="/tasks" className="text-xs font-medium text-brand-600 hover:underline">
          Back to Tasks
        </Link>
        <div className="mt-1 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-bold text-slate-900">{task.title}</h1>
            <StatusBadge status={task.status} />
            <StatusBadge status={task.priority} />
          </div>
          <select
            className="input-field w-44 py-1.5 text-sm"
            value={task.status}
            onChange={(e) => statusMutation.mutate(e.target.value as TaskStatus)}
          >
            <option value="pending">Pending</option>
            <option value="accepted">Accepted</option>
            <option value="in_progress">In Progress</option>
            <option value="blocked">Blocked</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>
      </div>

      <div className="grid gap-6 lg:grid-cols-3">
        <div className="card p-5 lg:col-span-2 space-y-5">
          <div>
            <h2 className="text-sm font-semibold text-slate-900">Description</h2>
            <p className="mt-2 text-sm text-slate-700 whitespace-pre-line">
              {task.description || "No description provided."}
            </p>
          </div>

          <div className="border-t border-slate-100 pt-4 space-y-3">
            <h3 className="text-sm font-semibold text-slate-900">Comments</h3>
            <div className="space-y-2">
              {task.comments.map((c) => (
                <div key={c.id} className="rounded-lg bg-slate-50 p-3 text-sm">
                  <div className="flex justify-between text-xs text-slate-500 mb-1">
                    <span className="font-medium text-slate-700">
                      {c.author_details?.full_name || c.author_details?.email}
                    </span>
                    <span>{new Date(c.created_at).toLocaleString()}</span>
                  </div>
                  <p className="text-slate-800">{c.content}</p>
                </div>
              ))}
            </div>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                if (comment.trim()) commentMutation.mutate();
              }}
              className="flex gap-2"
            >
              <input
                className="input-field"
                placeholder="Write a comment..."
                value={comment}
                onChange={(e) => setComment(e.target.value)}
              />
              <button type="submit" className="btn-primary shrink-0">
                Post
              </button>
            </form>
          </div>
        </div>

        <div className="card p-5 space-y-4">
          <h2 className="text-sm font-semibold text-slate-900">Details</h2>
          <dl className="space-y-2 text-xs">
            <div className="flex justify-between">
              <dt className="text-slate-500">Assignee</dt>
              <dd className="font-medium text-slate-900">
                {task.assignee_details?.full_name || "Unassigned"}
              </dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Due Date</dt>
              <dd className="font-medium text-slate-900">{task.due_date || "None"}</dd>
            </div>
            <div className="flex justify-between">
              <dt className="text-slate-500">Created By</dt>
              <dd className="font-medium text-slate-900">
                {task.created_by_details?.full_name || "System"}
              </dd>
            </div>
          </dl>

          <div className="border-t border-slate-100 pt-4">
            <h3 className="text-sm font-semibold text-slate-900 mb-2">Activity History</h3>
            <div className="space-y-2">
              {task.history.map((h) => (
                <div key={h.id} className="text-xs border-l-2 border-slate-200 pl-2.5">
                  <p className="font-medium text-slate-800">
                    {h.action} {h.new_value ? `→ ${h.new_value}` : ""}
                  </p>
                  <p className="text-slate-500">{new Date(h.created_at).toLocaleString()}</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

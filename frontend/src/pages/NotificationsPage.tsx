import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bell, CheckCheck } from "lucide-react";
import { notificationApi } from "@/services/api";
import { useToastStore } from "@/store/toastStore";
import type { NotificationItem } from "@/types";

export function NotificationsPage() {
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["notifications"],
    queryFn: async () => (await notificationApi.list()).data,
  });

  const { data: prefs } = useQuery({
    queryKey: ["notification-preferences"],
    queryFn: async () => (await notificationApi.preferences()).data,
  });

  const markReadMutation = useMutation({
    mutationFn: (id: string) => notificationApi.markRead(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications-unread"] });
    },
  });

  const markAllMutation = useMutation({
    mutationFn: () => notificationApi.markAllRead(),
    onSuccess: () => {
      addToast({ type: "success", title: "All notifications marked as read" });
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      queryClient.invalidateQueries({ queryKey: ["notifications-unread"] });
    },
  });

  const togglePref = useMutation({
    mutationFn: (patch: Record<string, boolean>) => notificationApi.updatePreferences(patch),
    onSuccess: () => {
      addToast({ type: "success", title: "Preferences saved" });
      queryClient.invalidateQueries({ queryKey: ["notification-preferences"] });
    },
  });

  const notifications: NotificationItem[] = data?.results || [];

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Notifications</h1>
          <p className="text-sm text-slate-600">
            Stay updated on meeting processing, task assignments, and deadlines.
          </p>
        </div>
        <button onClick={() => markAllMutation.mutate()} className="btn-secondary text-xs">
          <CheckCheck className="h-4 w-4" /> Mark All Read
        </button>
      </div>

      {prefs && (
        <div className="card p-5">
          <h2 className="text-sm font-semibold text-slate-900 mb-3">Notification Preferences</h2>
          <div className="flex flex-wrap gap-6 text-sm">
            {[
              { key: "in_app_enabled", label: "In-app alerts" },
              { key: "email_enabled", label: "Email notifications" },
              { key: "task_assignments", label: "Task assignments" },
              { key: "deadline_reminders", label: "Deadline reminders" },
              { key: "ai_processing_alerts", label: "AI processing alerts" },
            ].map((item) => (
              <label key={item.key} className="flex items-center gap-2 text-slate-700">
                <input
                  type="checkbox"
                  checked={!!prefs[item.key]}
                  onChange={(e) => togglePref.mutate({ [item.key]: e.target.checked })}
                  className="rounded border-slate-300"
                />
                {item.label}
              </label>
            ))}
          </div>
        </div>
      )}

      <div className="card divide-y divide-slate-100">
        {isLoading ? (
          <p className="p-6 text-sm text-slate-500">Loading notifications...</p>
        ) : notifications.length === 0 ? (
          <div className="p-8 text-center">
            <Bell className="mx-auto h-8 w-8 text-slate-300" />
            <p className="mt-2 text-sm text-slate-500">You are all caught up.</p>
          </div>
        ) : (
          notifications.map((n) => (
            <div
              key={n.id}
              className={`flex items-start justify-between gap-4 p-4 ${
                !n.is_read ? "bg-brand-50/40" : ""
              }`}
            >
              <div>
                <p className="text-sm font-semibold text-slate-900">{n.title}</p>
                <p className="mt-0.5 text-sm text-slate-600">{n.message}</p>
                <p className="mt-1 text-xs text-slate-400">
                  {new Date(n.created_at).toLocaleString()}
                </p>
              </div>
              {!n.is_read && (
                <button
                  onClick={() => markReadMutation.mutate(n.id)}
                  className="btn-secondary px-2.5 py-1 text-xs shrink-0"
                >
                  Mark read
                </button>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

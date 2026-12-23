import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { ChevronLeft, ChevronRight } from "lucide-react";
import { calendarApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";

export function CalendarPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const [view, setView] = useState<"month" | "list">("month");
  const [currentDate, setCurrentDate] = useState(new Date());

  const { data: events = [], isLoading } = useQuery({
    queryKey: ["calendar-feed", activeOrgId],
    queryFn: async () =>
      (await calendarApi.feed({ organization: activeOrgId || undefined })).data,
  });

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();
  const firstDay = new Date(year, month, 1).getDay();
  const daysInMonth = new Date(year, month + 1, 0).getDate();

  const cells = Array.from({ length: firstDay + daysInMonth }, (_, i) =>
    i < firstDay ? null : i - firstDay + 1
  );

  const eventsByDay = (day: number) => {
    const prefix = `${year}-${String(month + 1).padStart(2, "0")}-${String(day).padStart(2, "0")}`;
    return events.filter((ev: any) => String(ev.start).startsWith(prefix));
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Calendar & Schedule</h1>
          <p className="text-sm text-slate-600">
            View scheduled meetings, task deadlines, and reminders.
          </p>
        </div>
        <div className="flex items-center gap-2">
          <button
            onClick={() => setCurrentDate(new Date(year, month - 1, 1))}
            className="btn-secondary p-2"
            aria-label="Previous month"
          >
            <ChevronLeft className="h-4 w-4" />
          </button>
          <span className="min-w-36 text-center text-sm font-semibold">
            {currentDate.toLocaleString("default", { month: "long", year: "numeric" })}
          </span>
          <button
            onClick={() => setCurrentDate(new Date(year, month + 1, 1))}
            className="btn-secondary p-2"
            aria-label="Next month"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
          <button
            onClick={() => setView(view === "month" ? "list" : "month")}
            className="btn-secondary text-xs"
          >
            {view === "month" ? "List View" : "Month View"}
          </button>
        </div>
      </div>

      {isLoading ? (
        <p className="text-sm text-slate-500">Loading calendar...</p>
      ) : view === "month" ? (
        <div className="card overflow-hidden">
          <div className="grid grid-cols-7 border-b border-slate-200 bg-slate-50 text-center text-xs font-semibold text-slate-500">
            {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((d) => (
              <div key={d} className="py-2">
                {d}
              </div>
            ))}
          </div>
          <div className="grid grid-cols-7 divide-x divide-y divide-slate-100">
            {cells.map((day, idx) => (
              <div key={idx} className="min-h-24 p-2 bg-white">
                {day && (
                  <>
                    <p className="text-xs font-semibold text-slate-700">{day}</p>
                    <div className="mt-1 space-y-1">
                      {eventsByDay(day).map((ev: any) => (
                        <Link
                          key={ev.id}
                          to={
                            ev.type === "meeting"
                              ? `/meetings/${ev.resource_id}`
                              : `/tasks/${ev.resource_id}`
                          }
                          className={`block truncate rounded px-1.5 py-0.5 text-[11px] font-medium ${
                            ev.type === "meeting"
                              ? "bg-brand-50 text-brand-700"
                              : "bg-amber-50 text-amber-800"
                          }`}
                        >
                          {ev.title}
                        </Link>
                      ))}
                    </div>
                  </>
                )}
              </div>
            ))}
          </div>
        </div>
      ) : (
        <div className="card divide-y divide-slate-100">
          {events.length === 0 ? (
            <p className="p-6 text-sm text-slate-500">No upcoming events.</p>
          ) : (
            events.map((ev: any) => (
              <Link
                key={ev.id}
                to={
                  ev.type === "meeting"
                    ? `/meetings/${ev.resource_id}`
                    : `/tasks/${ev.resource_id}`
                }
                className="flex items-center justify-between p-4 hover:bg-slate-50"
              >
                <div>
                  <p className="text-sm font-medium text-slate-900">{ev.title}</p>
                  <p className="text-xs text-slate-500">
                    {new Date(ev.start).toLocaleString()}
                  </p>
                </div>
                <span className="rounded bg-slate-100 px-2 py-0.5 text-xs capitalize text-slate-600">
                  {ev.type.replace(/_/g, " ")}
                </span>
              </Link>
            ))
          )}
        </div>
      )}
    </div>
  );
}

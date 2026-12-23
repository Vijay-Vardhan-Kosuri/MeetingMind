import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Download, FileText } from "lucide-react";
import { meetingApi, reportApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { Meeting } from "@/types";

export function ReportsPage() {
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();

  const [reportType, setReportType] = useState("meeting_report");
  const [exportFormat, setExportFormat] = useState("pdf");
  const [meetingId, setMeetingId] = useState("");

  const { data: reportsData } = useQuery({
    queryKey: ["reports"],
    queryFn: async () => (await reportApi.list()).data,
  });

  const { data: meetingsData } = useQuery({
    queryKey: ["meetings-for-reports", activeOrgId],
    queryFn: async () =>
      (await meetingApi.list({ organization: activeOrgId || undefined, page_size: 50 })).data,
  });

  const createExport = useMutation({
    mutationFn: () =>
      reportApi.create({
        organization: activeOrgId || null,
        meeting: meetingId || null,
        report_type: reportType,
        export_format: exportFormat,
      }),
    onSuccess: () => {
      addToast({ type: "success", title: "Report generated" });
      queryClient.invalidateQueries({ queryKey: ["reports"] });
    },
    onError: (err: any) => {
      addToast({
        type: "error",
        title: "Export failed",
        description: err.response?.data?.detail || "Permission denied.",
      });
    },
  });

  const handleDownload = async (job: any) => {
    try {
      const res = await reportApi.downloadBlob(job.id);
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `${job.report_type}.${job.export_format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch {
      addToast({ type: "error", title: "Failed to download report" });
    }
  };

  const reports = reportsData?.results || [];
  const meetings: Meeting[] = meetingsData?.results || [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Reports & Document Exports</h1>
        <p className="text-sm text-slate-600">
          Generate downloadable PDF, DOCX, TXT, and CSV reports from meeting and task data.
        </p>
      </div>

      <form
        onSubmit={(e) => {
          e.preventDefault();
          createExport.mutate();
        }}
        className="card p-5 grid gap-4 sm:grid-cols-4 items-end"
      >
        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Report Type</label>
          <select
            className="input-field"
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
          >
            <option value="meeting_report">Full Meeting Report</option>
            <option value="meeting_transcript">Meeting Transcript</option>
            <option value="meeting_summary">Meeting Summary</option>
            <option value="meeting_minutes">Meeting Minutes</option>
            <option value="action_items">Action Items Report</option>
            <option value="tasks">Tasks Report</option>
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Meeting (Optional)</label>
          <select
            className="input-field"
            value={meetingId}
            onChange={(e) => setMeetingId(e.target.value)}
          >
            <option value="">All / Organization Scope</option>
            {meetings.map((m) => (
              <option key={m.id} value={m.id}>
                {m.title}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="block text-xs font-medium text-slate-700 mb-1">Format</label>
          <select
            className="input-field"
            value={exportFormat}
            onChange={(e) => setExportFormat(e.target.value)}
          >
            <option value="pdf">PDF</option>
            <option value="docx">DOCX</option>
            <option value="txt">TXT</option>
            <option value="csv">CSV</option>
          </select>
        </div>

        <button type="submit" className="btn-primary" disabled={createExport.isPending}>
          <FileText className="h-4 w-4" />
          {createExport.isPending ? "Generating..." : "Generate Report"}
        </button>
      </form>

      <div className="card overflow-hidden">
        <table className="min-w-full divide-y divide-slate-200 text-sm">
          <thead className="bg-slate-50 text-left text-xs font-semibold uppercase tracking-wider text-slate-500">
            <tr>
              <th className="px-4 py-3">Report Type</th>
              <th className="px-4 py-3">Format</th>
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Created</th>
              <th className="px-4 py-3 text-right">Download</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 bg-white">
            {reports.map((job: any) => (
              <tr key={job.id}>
                <td className="px-4 py-3 capitalize font-medium text-slate-900">
                  {job.report_type.replace(/_/g, " ")}
                </td>
                <td className="px-4 py-3 uppercase text-slate-600">{job.export_format}</td>
                <td className="px-4 py-3">
                  <StatusBadge status={job.status} />
                </td>
                <td className="px-4 py-3 text-slate-500">
                  {new Date(job.created_at).toLocaleString()}
                </td>
                <td className="px-4 py-3 text-right">
                  {job.status === "completed" && (
                    <button
                      onClick={() => handleDownload(job)}
                      className="inline-flex items-center gap-1 text-xs font-medium text-brand-600 hover:underline"
                    >
                      <Download className="h-3.5 w-3.5" /> Download
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

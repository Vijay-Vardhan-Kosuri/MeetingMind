import { useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { Bookmark, Search } from "lucide-react";
import { searchApi } from "@/services/api";
import { useAuthStore } from "@/store/authStore";
import { useToastStore } from "@/store/toastStore";

export function SearchResultsPage() {
  const [params, setParams] = useSearchParams();
  const activeOrgId = useAuthStore((s) => s.activeOrgId);
  const addToast = useToastStore((s) => s.addToast);
  const queryClient = useQueryClient();
  const initialQ = params.get("q") || "";
  const [q, setQ] = useState(initialQ);

  const { data, isLoading } = useQuery({
    queryKey: ["global-search", initialQ, activeOrgId],
    queryFn: async () =>
      (await searchApi.query({ q: initialQ, organization: activeOrgId || undefined })).data,
    enabled: !!initialQ,
  });

  const { data: savedSearches } = useQuery({
    queryKey: ["saved-searches"],
    queryFn: async () => (await searchApi.saved()).data,
  });

  const saveMutation = useMutation({
    mutationFn: () => searchApi.saveSearch({ name: initialQ, query: initialQ }),
    onSuccess: () => {
      addToast({ type: "success", title: "Search saved" });
      queryClient.invalidateQueries({ queryKey: ["saved-searches"] });
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (q.trim()) {
      setParams({ q: q.trim() });
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Knowledge Search</h1>
        <p className="text-sm text-slate-600">
          Search across meeting titles, timestamped transcripts, summaries, decisions, and action items.
        </p>
      </div>

      <form onSubmit={handleSubmit} className="card p-4 flex gap-2">
        <div className="relative flex-1">
          <Search className="pointer-events-none absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
          <input
            type="search"
            className="input-field pl-9"
            placeholder="Search topics, speakers, decisions, or tasks..."
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </div>
        <button type="submit" className="btn-primary">
          Search
        </button>
        {initialQ && (
          <button
            type="button"
            onClick={() => saveMutation.mutate()}
            className="btn-secondary"
            title="Save this search"
          >
            <Bookmark className="h-4 w-4" /> Save
          </button>
        )}
      </form>

      {Array.isArray(savedSearches?.results || savedSearches) &&
        (savedSearches?.results || savedSearches).length > 0 && (
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-xs font-medium text-slate-500">Saved searches:</span>
            {(savedSearches?.results || savedSearches).map((s: any) => (
              <button
                key={s.id}
                onClick={() => {
                  setQ(s.query);
                  setParams({ q: s.query });
                }}
                className="rounded-full bg-slate-200 px-3 py-1 text-xs font-medium text-slate-700 hover:bg-slate-300"
              >
                {s.name}
              </button>
            ))}
          </div>
        )}

      {isLoading ? (
        <p className="text-sm text-slate-500">Searching repository...</p>
      ) : data ? (
        <div className="space-y-6">
          <p className="text-xs text-slate-500">
            Found {data.total_results} matching items for &ldquo;{data.query}&rdquo;
          </p>

          <div className="grid gap-6 lg:grid-cols-2">
            <div className="card p-5 space-y-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Meetings ({data.meetings?.length || 0})
              </h2>
              {data.meetings?.map((m: any) => (
                <Link
                  key={m.id}
                  to={`/meetings/${m.id}`}
                  className="block rounded-lg border border-slate-100 p-3 hover:bg-slate-50"
                >
                  <p className="text-sm font-medium text-brand-700">{m.title}</p>
                  <p className="text-xs text-slate-500">
                    {new Date(m.scheduled_start).toLocaleString()}
                  </p>
                </Link>
              ))}
            </div>

            <div className="card p-5 space-y-3">
              <h2 className="text-sm font-semibold text-slate-900">
                Transcript Matches ({data.transcript_segments?.length || 0})
              </h2>
              {data.transcript_segments?.map((seg: any) => (
                <Link
                  key={seg.id}
                  to={`/meetings/${seg.meeting_id}/transcript`}
                  className="block rounded-lg border border-slate-100 p-3 hover:bg-slate-50"
                >
                  <div className="flex justify-between text-xs text-slate-500">
                    <span className="font-semibold text-slate-700">{seg.speaker}</span>
                    <span>
                      {seg.meeting_title} · {seg.start_time.toFixed(1)}s
                    </span>
                  </div>
                  <p className="mt-1 text-sm text-slate-800">{seg.text}</p>
                </Link>
              ))}
            </div>
          </div>
        </div>
      ) : null}
    </div>
  );
}

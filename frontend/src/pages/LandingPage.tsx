import { Link } from "react-router-dom";
import { ArrowRight, CheckCircle2, FileAudio, ListChecks, Shield, Users } from "lucide-react";

export function LandingPage() {
  return (
    <div className="min-h-screen bg-white text-slate-900">
      <header className="border-b border-slate-200">
        <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-brand-600 text-white font-bold text-sm">
              MM
            </div>
            <span className="text-lg font-semibold tracking-tight">MeetingMind</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login" className="btn-secondary">
              Sign in
            </Link>
            <Link to="/register" className="btn-primary">
              Get started
            </Link>
          </div>
        </div>
      </header>

      <main>
        <section className="mx-auto max-w-6xl px-4 py-20 sm:px-6">
          <div className="max-w-3xl">
            <span className="inline-flex items-center rounded-full bg-brand-50 px-3 py-1 text-xs font-medium text-brand-700">
              Enterprise Meeting Intelligence Platform
            </span>
            <h1 className="mt-5 text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
              Turn every meeting recording into searchable knowledge and tracked execution.
            </h1>
            <p className="mt-5 text-lg text-slate-600 leading-relaxed">
              MeetingMind converts audio recordings into timestamped transcripts, identifies speakers,
              generates structured summaries, extracts verified action items, and tracks team
              deadlines with organization-grade RBAC.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link to="/register" className="btn-primary px-5 py-2.5 text-base">
                Create your workspace <ArrowRight className="h-4 w-4" />
              </Link>
              <Link to="/login" className="btn-secondary px-5 py-2.5 text-base">
                Sign in to account
              </Link>
            </div>
          </div>

          <div className="mt-16 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
            <div className="card p-5">
              <FileAudio className="h-6 w-6 text-brand-600" />
              <h3 className="mt-3 text-sm font-semibold">Transcription & Diarization</h3>
              <p className="mt-1.5 text-sm text-slate-600">
                Asynchronous Whisper & Deepgram pipelines with versioned transcript editing and speaker mapping.
              </p>
            </div>
            <div className="card p-5">
              <CheckCircle2 className="h-6 w-6 text-brand-600" />
              <h3 className="mt-3 text-sm font-semibold">Executive Summaries</h3>
              <p className="mt-1.5 text-sm text-slate-600">
                Structured executive briefs, key decisions, unresolved questions, and multi-format exports.
              </p>
            </div>
            <div className="card p-5">
              <ListChecks className="h-6 w-6 text-brand-600" />
              <h3 className="mt-3 text-sm font-semibold">Verified Action Items</h3>
              <p className="mt-1.5 text-sm text-slate-600">
                Human-in-the-loop review before task assignment, preventing unverified ownership guesses.
              </p>
            </div>
            <div className="card p-5">
              <Shield className="h-6 w-6 text-brand-600" />
              <h3 className="mt-3 text-sm font-semibold">8-Role Enterprise RBAC</h3>
              <p className="mt-1.5 text-sm text-slate-600">
                Strict organization and workspace isolation backed by granular permissions and audit logs.
              </p>
            </div>
          </div>
        </section>

        <section className="border-t border-slate-200 bg-slate-50 py-14">
          <div className="mx-auto flex max-w-6xl flex-col items-start justify-between gap-6 px-4 sm:flex-row sm:items-center sm:px-6">
            <div className="flex items-center gap-3">
              <Users className="h-6 w-6 text-brand-600" />
              <div>
                <h2 className="text-base font-semibold">Ready to organize your team&apos;s meetings?</h2>
                <p className="text-sm text-slate-600">
                  Set up your organization and first workspace in under a minute.
                </p>
              </div>
            </div>
            <Link to="/register" className="btn-primary">
              Start now
            </Link>
          </div>
        </section>
      </main>
    </div>
  );
}

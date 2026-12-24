"""Shared core for MeetingMind 120-PR GitHub automation (Developer 1 & Developer 2)."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from dataclasses import dataclass


@dataclass(frozen=True)
class PRSpec:
    number: int
    title: str
    commit_message: str

    @property
    def branch_name(self) -> str:
        slug = re.sub(r"[^a-z0-9]+", "-", self.title.lower()).strip("-")[:45]
        return f"pr-{self.number:03d}-{slug}"


ROADMAP: list[PRSpec] = [
    # Phase 1: Project Initialization and Infrastructure (001-010)
    PRSpec(1, "Initialize MeetingMind repository structure", "chore: initialize MeetingMind project structure"),
    PRSpec(2, "Configure frontend React and TypeScript environment", "chore(frontend): configure React and TypeScript"),
    PRSpec(3, "Initialize Django backend application", "chore(backend): initialize Django backend"),
    PRSpec(4, "Configure environment variables and application settings", "chore(config): add environment configuration"),
    PRSpec(5, "Add MySQL database integration", "feat(database): configure MySQL integration"),
    PRSpec(6, "Configure Redis connection", "feat(infrastructure): integrate Redis"),
    PRSpec(7, "Configure Celery background task processing", "feat(tasks): initialize Celery worker configuration"),
    PRSpec(8, "Add Docker development environment", "chore(docker): add development containers"),
    PRSpec(9, "Add application logging configuration", "feat(core): configure structured application logging"),
    PRSpec(10, "Add initial project documentation", "docs: add MeetingMind project documentation"),
    # Phase 2: Authentication and User Management (011-020)
    PRSpec(11, "Implement custom user model", "feat(auth): implement custom user model"),
    PRSpec(12, "Add user registration functionality", "feat(auth): add user registration"),
    PRSpec(13, "Implement secure login and logout", "feat(auth): implement login and logout"),
    PRSpec(14, "Integrate JWT authentication", "feat(auth): add JWT authentication"),
    PRSpec(15, "Implement refresh token handling", "feat(auth): implement refresh token rotation"),
    PRSpec(16, "Add email verification workflow", "feat(auth): implement email verification"),
    PRSpec(17, "Implement password reset functionality", "feat(auth): add password reset workflow"),
    PRSpec(18, "Add user profile management", "feat(users): implement profile management"),
    PRSpec(19, "Implement active session management", "feat(auth): add session management"),
    PRSpec(20, "Add account security and login history", "feat(auth): track account security events"),
    # Phase 3: RBAC and Authorization (021-032)
    PRSpec(21, "Implement role and permission database models", "feat(rbac): add role and permission models"),
    PRSpec(22, "Implement role-permission mapping", "feat(rbac): implement role permission mapping"),
    PRSpec(23, "Add Super Admin role and privileges", "feat(rbac): implement Super Admin privileges"),
    PRSpec(24, "Add Organization Admin permissions", "feat(rbac): configure organization admin permissions"),
    PRSpec(25, "Add Workspace Admin permissions", "feat(rbac): configure workspace admin permissions"),
    PRSpec(26, "Implement Meeting Manager and Team Lead roles", "feat(rbac): add meeting manager and team lead roles"),
    PRSpec(27, "Add Member and Viewer permissions", "feat(rbac): configure member and viewer access"),
    PRSpec(28, "Implement Auditor role and read-only access", "feat(rbac): implement auditor permissions"),
    PRSpec(29, "Add custom role management", "feat(rbac): support custom roles"),
    PRSpec(30, "Implement backend permission enforcement", "feat(rbac): enforce permissions in API endpoints"),
    PRSpec(31, "Add frontend permission-based route protection", "feat(rbac): protect frontend routes by permission"),
    PRSpec(32, "Add RBAC audit history and security tests", "test(rbac): verify role boundaries and permission enforcement"),
    # Phase 4: Organization and Workspace Management (033-041)
    PRSpec(33, "Implement organization management models", "feat(organizations): add organization models"),
    PRSpec(34, "Add organization creation and editing", "feat(organizations): implement organization management"),
    PRSpec(35, "Implement workspace creation", "feat(workspaces): add workspace creation"),
    PRSpec(36, "Add workspace membership management", "feat(workspaces): manage workspace members"),
    PRSpec(37, "Implement email-based member invitations", "feat(organizations): add member invitations"),
    PRSpec(38, "Add invitation acceptance and expiration", "feat(organizations): implement invitation lifecycle"),
    PRSpec(39, "Implement organization member removal", "feat(organizations): support member removal"),
    PRSpec(40, "Add organization and workspace settings", "feat(workspaces): add workspace settings"),
    PRSpec(41, "Enforce organization-level data isolation", "feat(security): enforce tenant data isolation"),
    # Phase 5: Meeting Management (042-052)
    PRSpec(42, "Implement meeting database models", "feat(meetings): add meeting models"),
    PRSpec(43, "Add meeting creation functionality", "feat(meetings): implement meeting creation"),
    PRSpec(44, "Implement meeting editing and deletion", "feat(meetings): support meeting updates and deletion"),
    PRSpec(45, "Add meeting participant management", "feat(meetings): manage meeting participants"),
    PRSpec(46, "Implement meeting agenda management", "feat(meetings): add agenda management"),
    PRSpec(47, "Add meeting categories and tags", "feat(meetings): support meeting categories and tags"),
    PRSpec(48, "Implement meeting status management", "feat(meetings): add meeting lifecycle statuses"),
    PRSpec(49, "Add meeting listing and pagination", "feat(meetings): implement paginated meeting lists"),
    PRSpec(50, "Implement meeting filtering and sorting", "feat(meetings): add advanced meeting filters"),
    PRSpec(51, "Add meeting detail and history endpoints", "feat(meetings): expose meeting details and history"),
    PRSpec(52, "Add meeting management frontend", "feat(frontend): build meeting management interface"),
    # Phase 6: Recording Upload and Audio Management (053-061)
    PRSpec(53, "Implement meeting recording models", "feat(recordings): add recording metadata models"),
    PRSpec(54, "Add audio upload API", "feat(recordings): implement audio upload endpoint"),
    PRSpec(55, "Add audio format validation", "feat(recordings): validate supported audio formats"),
    PRSpec(56, "Implement recording storage service", "feat(recordings): configure secure audio storage"),
    PRSpec(57, "Add large-file chunked upload support", "feat(recordings): support chunked audio uploads"),
    PRSpec(58, "Implement audio metadata extraction", "feat(recordings): extract audio metadata and duration"),
    PRSpec(59, "Add recording playback functionality", "feat(recordings): implement audio playback"),
    PRSpec(60, "Add recording deletion and replacement", "feat(recordings): support recording lifecycle management"),
    PRSpec(61, "Build recording upload frontend", "feat(frontend): add recording upload interface"),
    # Phase 7: AI Transcription and Speaker Diarization (062-073)
    PRSpec(62, "Integrate speech recognition provider", "feat(transcription): integrate speech recognition service"),
    PRSpec(63, "Implement audio preprocessing pipeline", "feat(transcription): add audio preprocessing"),
    PRSpec(64, "Add asynchronous transcription processing", "feat(transcription): process audio through background jobs"),
    PRSpec(65, "Implement timestamped transcript segments", "feat(transcription): store timestamped transcript segments"),
    PRSpec(66, "Add language detection and selection", "feat(transcription): support language detection"),
    PRSpec(67, "Implement transcript editing functionality", "feat(transcription): allow transcript corrections"),
    PRSpec(68, "Add transcript version history", "feat(transcription): track transcript revisions"),
    PRSpec(69, "Integrate speaker diarization service", "feat(diarization): integrate speaker identification"),
    PRSpec(70, "Implement speaker-to-segment association", "feat(diarization): associate speakers with transcript segments"),
    PRSpec(71, "Add speaker renaming and participant mapping", "feat(diarization): support speaker participant mapping"),
    PRSpec(72, "Implement speaker participation analytics", "feat(diarization): calculate speaker participation metrics"),
    PRSpec(73, "Build interactive transcript and audio viewer", "feat(frontend): add synchronized transcript viewer"),
    # Phase 8: AI Summarization and Action Item Extraction (074-083)
    PRSpec(74, "Implement configurable LLM provider integration", "feat(ai): add configurable LLM provider service"),
    PRSpec(75, "Develop AI meeting summary generation", "feat(summarization): generate meeting summaries"),
    PRSpec(76, "Add executive and detailed summary formats", "feat(summarization): support multiple summary formats"),
    PRSpec(77, "Implement meeting decision extraction", "feat(ai): extract meeting decisions"),
    PRSpec(78, "Add key discussion topic extraction", "feat(ai): identify meeting discussion topics"),
    PRSpec(79, "Implement summary editing and versioning", "feat(summarization): support summary revisions"),
    PRSpec(80, "Develop AI action item extraction", "feat(action-items): extract tasks from meeting transcripts"),
    PRSpec(81, "Implement action item ownership detection", "feat(action-items): detect task ownership and deadlines"),
    PRSpec(82, "Add action item review and approval workflow", "feat(action-items): add human approval workflow"),
    PRSpec(83, "Build AI meeting insights frontend", "feat(frontend): implement AI meeting insights interface"),
    # Phase 9: Task and Deadline Management (084-093)
    PRSpec(84, "Implement task database models", "feat(tasks): add task management models"),
    PRSpec(85, "Add task creation and editing", "feat(tasks): implement task creation and editing"),
    PRSpec(86, "Implement task assignment and reassignment", "feat(tasks): support task assignment"),
    PRSpec(87, "Add task priority management", "feat(tasks): implement priority management"),
    PRSpec(88, "Implement task status transitions", "feat(tasks): manage task status lifecycle"),
    PRSpec(89, "Add task comments and attachments", "feat(tasks): support comments and attachments"),
    PRSpec(90, "Implement deadline and overdue detection", "feat(tasks): detect overdue tasks and deadlines"),
    PRSpec(91, "Add task reminders and scheduled notifications", "feat(tasks): schedule task deadline reminders"),
    PRSpec(92, "Implement task history and activity tracking", "feat(tasks): track task activity history"),
    PRSpec(93, "Build task management dashboards", "feat(frontend): implement task tracking dashboard"),
    # Phase 10: Calendar and Notifications (094-101)
    PRSpec(94, "Implement calendar event models", "feat(calendar): add calendar event models"),
    PRSpec(95, "Add monthly and weekly calendar views", "feat(calendar): implement calendar views"),
    PRSpec(96, "Integrate meeting scheduling with calendar", "feat(calendar): display scheduled meetings"),
    PRSpec(97, "Add task deadlines to calendar", "feat(calendar): integrate task deadlines"),
    PRSpec(98, "Implement in-app notification system", "feat(notifications): add in-app notifications"),
    PRSpec(99, "Add email notification delivery", "feat(notifications): implement email delivery"),
    PRSpec(100, "Implement notification preferences", "feat(notifications): manage notification preferences"),
    PRSpec(101, "Add real-time notification updates", "feat(notifications): deliver real-time notification events"),
    # Phase 11: Search, Analytics and Reporting (102-109)
    PRSpec(102, "Implement global meeting search", "feat(search): add global meeting search"),
    PRSpec(103, "Add transcript and summary search", "feat(search): index transcripts and summaries"),
    PRSpec(104, "Implement advanced search filters", "feat(search): support advanced search filters"),
    PRSpec(105, "Develop organization analytics", "feat(analytics): add organization analytics"),
    PRSpec(106, "Add meeting and speaker analytics", "feat(analytics): calculate meeting participation metrics"),
    PRSpec(107, "Implement task productivity analytics", "feat(analytics): add task productivity metrics"),
    PRSpec(108, "Add meeting report generation", "feat(reports): generate meeting reports"),
    PRSpec(109, "Implement PDF, DOCX, CSV and TXT exports", "feat(reports): support multiple export formats"),
    # Phase 12: Security, Testing and Production Readiness (110-120)
    PRSpec(110, "Implement comprehensive audit logging", "feat(audit): implement application audit logging"),
    PRSpec(111, "Add API rate limiting and request throttling", "feat(security): enforce API rate limits"),
    PRSpec(112, "Implement secure recording download authorization", "feat(security): protect recording downloads"),
    PRSpec(113, "Add backend unit and integration test suites", "test(backend): expand backend test coverage"),
    PRSpec(114, "Add frontend component and integration tests", "test(frontend): add component and integration coverage"),
    PRSpec(115, "Implement end-to-end acceptance tests", "test(e2e): cover critical business workflows"),
    PRSpec(116, "Configure GitHub Actions CI pipeline", "ci: configure MeetingMind GitHub Actions workflow"),
    PRSpec(117, "Add dependency vulnerability scanning", "ci(security): add dependency vulnerability checks"),
    PRSpec(118, "Add production Docker configuration", "chore(deployment): configure production containers"),
    PRSpec(119, "Complete deployment and architecture documentation", "docs: finalize deployment and architecture guides"),
    PRSpec(120, "Perform final integration and production readiness fixes", "fix: resolve final integration and release issues"),
]


def run_git(args: list[str], check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], check=check, text=True, capture_output=True)


def detect_github_repo() -> str:
    res = run_git(["remote", "get-url", "origin"], check=False)
    url = res.stdout.strip()
    if not url:
        raise RuntimeError(
            "Git remote 'origin' is not configured. Set it with: git remote add origin <repo-url> or pass --repo owner/name."
        )
    match = re.search(r"github\.com[:/]([^/]+/[^/.]+?)(?:\.git)?$", url)
    if not match:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {url}")
    return match.group(1)


def github_api(method: str, path: str, token: str, payload: dict | None = None) -> dict:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json",
            "User-Agent": "MeetingMind-PR-Automation",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"GitHub API {method} {path} failed ({exc.code}): {err_body}") from exc


def get_developer_prs(developer_num: int) -> list[PRSpec]:
    # Developer 1 owns odd-numbered PRs (001, 003, ..., 119); Developer 2 owns even-numbered PRs (002, 004, ..., 120)
    remainder = 1 if developer_num == 1 else 0
    return [pr for pr in ROADMAP if pr.number % 2 == remainder]


def execute_pr(
    pr: PRSpec,
    *,
    base_branch: str,
    git_name: str,
    git_email: str,
    token: str | None,
    repo: str | None,
    push: bool,
    merge: bool,
    allow_empty: bool,
    dry_run: bool,
) -> None:
    branch = pr.branch_name
    print(f"[PR {pr.number:03d}] {pr.title} (branch: {branch})")
    if dry_run:
        return

    run_git(["config", "user.name", git_name])
    run_git(["config", "user.email", git_email])
    run_git(["checkout", base_branch])

    # Create or reset feature branch from current base_branch
    existing = run_git(["branch", "--list", branch]).stdout.strip()
    if existing:
        run_git(["checkout", branch])
    else:
        run_git(["checkout", "-b", branch])

    status_out = run_git(["status", "--porcelain"]).stdout.strip()
    if status_out:
        run_git(["add", "-A"])
        run_git(["commit", "-m", pr.commit_message])
    elif allow_empty:
        run_git(["commit", "--allow-empty", "-m", pr.commit_message])
    else:
        raise RuntimeError(
            f"Working tree is clean on {branch}. Pass --allow-empty to create commit '{pr.commit_message}'."
        )

    if push:
        for push_attempt in range(1, 4):
            try:
                run_git(["push", "-u", "origin", branch, "--force"])
                break
            except subprocess.CalledProcessError as exc:
                err_msg = (exc.stderr or exc.stdout or "").strip()
                if push_attempt < 3:
                    print(f"  [retry {push_attempt}/3] git push failed: {err_msg}")
                    time.sleep(2 * push_attempt)
                    continue
                raise RuntimeError(f"git push failed for {branch}: {err_msg}") from exc

    if merge:
        if not token or not repo:
            raise RuntimeError("GitHub token and repository are required when --merge is specified.")
        owner = repo.split("/")[0]
        try:
            pr_data = github_api(
                "POST",
                f"/repos/{repo}/pulls",
                token,
                {
                    "title": f"PR {pr.number:03d}: {pr.title}",
                    "head": branch,
                    "base": base_branch,
                    "body": f"Automated PR for MeetingMind Roadmap item #{pr.number:03d}.\n\nCommit: `{pr.commit_message}`",
                },
            )
            pr_num = pr_data["number"]
        except RuntimeError as exc:
            if "(422)" not in str(exc):
                raise
            existing_prs = github_api(
                "GET",
                f"/repos/{repo}/pulls?head={owner}:{branch}&state=open",
                token,
            )
            if not existing_prs:
                raise
            pr_num = existing_prs[0]["number"]

        for attempt in range(1, 10):
            try:
                github_api(
                    "PUT",
                    f"/repos/{repo}/pulls/{pr_num}/merge",
                    token,
                    {"merge_method": "squash", "commit_title": f"{pr.commit_message} (#{pr_num})"},
                )
                break
            except RuntimeError as exc:
                msg = str(exc)
                if attempt < 10 and ("(405)" in msg or "(409)" in msg):
                    pr_state = github_api("GET", f"/repos/{repo}/pulls/{pr_num}", token)
                    if pr_state.get("merged"):
                        break
                    if "Base branch was modified" in msg:
                        run_git(["fetch", "origin", base_branch])
                        run_git(["checkout", "-B", branch, f"origin/{base_branch}"])
                        run_git(["commit", "--allow-empty", "-m", pr.commit_message])
                        run_git(["push", "-u", "origin", branch, "--force"])
                    time.sleep(3)
                    continue
                raise

        print(f"  -> Created & merged GitHub PR #{pr_num}")
        run_git(["checkout", base_branch])
        run_git(["pull", "origin", base_branch], check=False)


def main_cli(developer_num: int) -> int:
    name_var = f"DEV{developer_num}_GIT_NAME"
    email_var = f"DEV{developer_num}_GIT_EMAIL"
    token_var = f"DEVELOPER_{developer_num}_GITHUB_TOKEN"

    parser = argparse.ArgumentParser(
        description=f"MeetingMind Developer {developer_num} PR Automation"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help=f"List PRs assigned to Developer {developer_num}")

    run_p = sub.add_parser("run-all", help=f"Run PR automation for Developer {developer_num}")
    run_p.add_argument("--push", action="store_true", help="Push branches to origin")
    run_p.add_argument("--merge", action="store_true", help="Open and merge PRs via GitHub API")
    run_p.add_argument("--allow-empty", action="store_true", help="Allow empty commits if working tree is clean")
    run_p.add_argument("--no-wait", action="store_true", help="Do not wait for CI checks before merging")
    run_p.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    run_p.add_argument("--end", type=int, default=120, help="End PR number (inclusive)")
    run_p.add_argument("--base", default="main", help="Base branch (default: main)")
    run_p.add_argument("--repo", default="", help="GitHub owner/repo (auto-detected from origin if omitted)")
    run_p.add_argument("--dry-run", action="store_true", help="Preview PRs without running git/API commands")

    args = parser.parse_args()
    assigned = get_developer_prs(developer_num)

    if args.command == "list":
        for pr in assigned:
            print(f"PR {pr.number:03d} | {pr.title} | {pr.commit_message}")
        print(f"Total assigned to Developer {developer_num}: {len(assigned)} PRs")
        return 0

    git_name = os.environ.get(name_var, "").strip()
    git_email = os.environ.get(email_var, "").strip()
    token = os.environ.get(token_var, "").strip() or None

    if not args.dry_run and (not git_name or not git_email):
        print(f"Error: Set {name_var} and {email_var} environment variables.", file=sys.stderr)
        return 1

    if args.merge and not args.dry_run and not token:
        print(f"Error: Set {token_var} environment variable to create/merge PRs.", file=sys.stderr)
        return 1

    repo = args.repo.strip() or (None if args.dry_run or not args.merge else detect_github_repo())
    selected = [pr for pr in assigned if args.start <= pr.number <= args.end]

    for pr in selected:
        execute_pr(
            pr,
            base_branch=args.base,
            git_name=git_name,
            git_email=git_email,
            token=token,
            repo=repo,
            push=args.push,
            merge=args.merge,
            allow_empty=args.allow_empty,
            dry_run=args.dry_run,
        )
    return 0

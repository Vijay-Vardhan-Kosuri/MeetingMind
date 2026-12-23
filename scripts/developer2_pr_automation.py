"""Developer 2 PR automation runner for MeetingMind (even PRs 002..120)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import main_cli  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main_cli(developer_num=2))

"""Developer 1 PR automation runner for MeetingMind (odd PRs 001..119)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import main_cli  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main_cli(developer_num=1))

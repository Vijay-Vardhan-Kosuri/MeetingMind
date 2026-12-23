# Contributing to MeetingMind

1. Branch from `main` using a descriptive feature branch name (e.g., `feature/speaker-timeline`).
2. `main` is the only permanent base branch; do not create a `develop` branch.
3. Ensure backend code passes `ruff check .` and `pytest`.
4. Ensure frontend code passes `npm run lint`, `npm run typecheck`, and `npm run test`.
5. Open a Pull Request targeting `main` and verify the GitHub Actions CI pipeline passes.

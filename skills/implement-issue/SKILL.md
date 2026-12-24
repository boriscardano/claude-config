---
name: implement-issue
description: Implement one GitHub issue end to end on a feature branch, including analysis, verification, pull request creation, and required polish rounds.
---

# Implement a GitHub issue

Fetch the issue and inspect its title, body, labels, comments, and related code. Write a brief dependency-aware execution plan before edits. If the request is underspecified or has materially different valid approaches, ask the user before implementation.

Start from the current remote base on a new feature branch and never write directly to `main` or `master`. Use a git worktree when it prevents disruption to other in-progress work. Select specialist agents only for bounded, independent tasks. Review and audit agents must be read-only. Writing agents must have explicit file ownership and run sequentially if their changes overlap.

Use the issue label only as a starting point for commit type. Explore the affected code before designing changes. Prefer the smallest implementation that fully meets the issue. Search for existing utilities before introducing any helper or abstraction. For Python, use `uv`, `ruff`, and async I/O where appropriate.

After implementation, run a read-only quality review and security review against the diff, fix confirmed findings, then run the project's local gate yourself. This includes `uv run pytest` for Python projects, plus typecheck, lint, formatting, and targeted browser verification with Chrome for web changes. Do not leave background processes alive.

Create clear, atomic commits and a PR that closes the issue. Then invoke the `polish` skill and complete at least three independent polish rounds before considering the PR merge-ready. Verify green CI and any migration against its actual target database. Apply the repository's merge policy exactly, and ask the user if any gate is failing, flaky, ambiguous, or outside scope.

Report the issue, branch, PR link, implementation summary, verification evidence, polish rounds, and open risks.

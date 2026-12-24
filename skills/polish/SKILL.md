---
name: polish
description: Thoroughly review, fix, verify, and prepare the current branch or a specified pull request for merge. Use before merge or when asked to polish a change.
---

# Polish a change

Work on the current branch, or check out the explicitly supplied PR. Never work directly on `main` or `master`. Establish the actual PR base branch before reviewing the diff.

Review only changed files. First record the changed-file list and change size. Keep reviewers read-only and give each reviewer that list. Ask each to identify correctness, security, cleanup, and minimality issues with a severity and file:line reference. Do not delegate test execution to reviewers.

Scale review to the diff: use code review, security, and cleanup for every change. For medium or larger changes add Python, refactoring, and the relevant API, UI, or debugging specialist. Deduplicate their findings, prioritizing Critical then High. Fix only issues needed for correctness, safety, maintainability, or the requested behavior. Reject speculative abstractions and unrelated cleanup.

Run the cycle at least three times before any merge. Larger changes, 50 or more files, need at least five rounds. Each subsequent round must re-review the post-fix diff, not merely repeat test commands. Record what each round found and fixed. If a Critical or High issue remains, continue the cycle or ask the user when it is ambiguous.

Run the repository's local gate yourself after the final fixes: tests, typecheck, lint, and formatting when present. For Python repositories use `uv` and `ruff`. If a web UI changed, start it safely and verify the changed behavior in Chrome. Do not leave background processes behind.

Commit only intentional, named files on a feature branch. Push that branch and monitor CI. Address actionable CodeRabbit feedback when the repository uses it. Do not merge unless the repository's merge policy is demonstrably satisfied, including a green CI conclusion, completed polish rounds, and any required migration verification. Stop and ask the user if any gate fails, flakes, is ambiguous, or would require unsafe production action.

Before you report, update the pull request text so it ends with the sections Testing, Not tested, Risk and How to revert, and write "none" where one is empty. Above them, give one record line per polish round: the round, the highest severity found and what was fixed (2026-12-24).

Report the branch or PR, change size, review rounds, findings and fixes, local-gate results, CI state, and any remaining items.

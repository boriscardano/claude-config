---
name: batch-implement
description: Implement a small set of related GitHub issues together on one feature branch, with issue-level commits, verification, and required polish rounds.
---

# Implement related issues as a batch

Accept three to five related issue numbers. If more than five are given, ask the user to split the batch. Fetch all issues, comments, and labels, then write a dependency-aware plan that identifies shared files, compatible work, implementation order, and whether a single PR is genuinely appropriate. Ask before proceeding if the issues are not related enough for one branch.

Create one feature branch from the actual remote base, preferably in an isolated worktree. Never write on `main` or `master`. Read-only exploration, planning, review, and security checks can run concurrently. Give every reviewer the exact changed or in-scope file list and require it to remain read-only. Perform overlapping writes sequentially.

Implement issues in dependency order, keeping each issue scoped and making an atomic conventional commit after it is complete. Do not defer all commits to the end. Use the appropriate specialist role for the task. Keep the implementation minimal, reuse existing code where possible, and avoid unrelated refactors.

Run a holistic diff review, security review, lint, formatting, tests, typecheck, and browser verification for web changes. Fix confirmed defects. Create a PR that explicitly closes every issue it actually satisfies. Do not claim an issue is closed if the delivered behavior differs materially from it.

Invoke the `polish` skill for at least three rounds, five for a 50-plus-file change, then verify CI and any required migrations. Observe the repository merge policy and stop for user direction on any uncertainty or failed, flaky, or ambiguous gate.

Report the implementation order, per-issue commits, PR, tests and checks, polish rounds, and any issue intentionally excluded or remaining.

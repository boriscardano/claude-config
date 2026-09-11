---
name: manage
description: Coordinate a complex coding task by creating a dependency-aware plan, delegating bounded work, integrating results, and verifying the outcome.
---

# Manage complex work

Act as coordinator. First clarify the requested outcome, inspect relevant issues and code, then make a dependency-aware plan with concrete acceptance criteria. Delegate only genuinely independent, bounded work. Specify ownership, files, expected outcome, constraints, and whether the task is read-only. Do not use subagents for trivial changes.

Read-only research and review may run concurrently. Keep audit and review agents read-only in any worktree that will be committed. For writing tasks, use isolated worktrees when independent and merge their results one at a time into the feature branch. When changes overlap or need shared context, implement them sequentially. Do not leave idle agents or background processes running.

Review every resulting diff for correctness and minimality before integration. Resolve only conflicts that are unambiguous. Stop and ask the user for conflicts, behavior choices, failing or flaky checks, or a result that is materially different from the requested work.

Run the full local gate yourself, including browser verification in Chrome for web changes. Create a PR, complete the `polish` skill for the required number of rounds, and verify CI before treating it as ready. Follow repository branch and merge policy, never pushing directly to protected branches.

Provide concise progress updates at phase transitions and finish with the accepted work, rejected or deferred items, validation evidence, PR link, and risks.

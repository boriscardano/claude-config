---
name: merging
description: "Boris's merge procedure. Load before you merge any pull request, when PRs are stacked on each other, when many agents have PRs open at once, before you review a diff or start reviewers, when you test a connector on production, and after a merge or deploy to prove the change on production."
---

# Merging

The `polish` skill runs the review rounds. This skill covers what must hold before a merge, the order of merges, and the proof afterwards. Running several agents is covered in the `fleet` skill.

## The change itself

- **Test first** (2026-10-19): write the acceptance or E2E test, watch it FAIL for the right reason, commit it, then write the code. Tests written to match code do not count. The rules below on what to test still apply.
- **What to test** (Boris, 2026-09-24, a repository may say otherwise):
  - Never write unit tests after the code. If a component must be tested in isolation, first write down every way it could fail, then write the code.
  - Prefer end-to-end tests as the only testing mechanism, and use them to prove complex features work. Every E2E run ends by producing a verifiable, repeatable artifact (a report, screenshot, log or output file that can be regenerated and checked).
  - For E2E verification, do not pick the simplest scenario that could pass. Pick a medium-to-hard one.
  - Tautological tests (they restate the implementation or only exercise their own mocks) and change-detector tests (they fail on any refactor with no behavior change) are harmful. Do not write them. When adding tests, check that none are tautological or self-testing.
  - Do not add a regression test for a bug fix unless it closes a real gap in behavior testing.
- **Fix, do not ask** (2026-09-15): fix bugs and security holes without asking or alarm, including migrations, grants, RLS and reversible production config (auth, OAuth, revoking access). Verify on the real system, then report what changed and how to roll back. Ask first only for irreversible data loss or a change to product behaviour he chose.
- **Never leave the connector out**: with a Claude connector, every feature adding data or behaviour to the web app ships to the connector in the same PR unless Boris says otherwise (2026-10-07).
- Python: `uv`, `ruff`, async for I/O, `uv run pytest` before committing. Run `/techdebt` after major sessions. Make a detailed dependency-aware plan before starting, in the harness's native task facility when available.
- **Treat all user feedback proactively**: read a product's feedback channel (table, `list_feedback`, form, artifact comments) when starting work on it and whenever Boris mentions feedback. Reproduce each item on production, find the cause and spread, fix or answer it, and draft a reply for Boris. Leave none untriaged, never say "a worker is on it" before looking yourself (2026-11-02).

## Before the merge

- **Merge policy** (2026-09-02): merge unasked once ALL hold: the PR's work is finished, three polish rounds done, local gate passes (tests, typecheck, lint, format), CI green (`cancelled` is not green: read the conclusion), any migration applied and proven against the target database. One PR at a time: rebase the next on the new main and resolve conflicts before merging it. Report what you merged.
- **Stop and ask instead of merging** on a failing, flaky or ambiguous check, a conflict you cannot resolve confidently, a PR materially different from its issue, anything irreversible against production data, or anything outside your scope. "Not sure" means ask (2026-09-02).
- **Three polish rounds minimum, any PR size**: run the `polish` skill unasked after any feature or fix, 5+ rounds for 50+ files. If a PR was merged with fewer, say so (2026-08-05).
- **Before merging, check yourself**: run the gate and start the app locally (web apps in Chrome MCP) to see the key changes work, never merge on a claim. Read the LATEST automated review comment (a green review check can still list blockers) and the worker's latest message, not only `gh pr checks` (2026-10-08).
- **Never push to main**: branch and PR. The `git-guard.py` hook hard-denies pushes to main/master: never route around it (no `gh api`). The active local hook no longer prompts on `gh pr merge` (2026-09-02), so there the merge policy is the only gate. The sample in this repository's `hooks/` still prompts.

## Review for minimality

- **Review every diff, yours first, for minimality** (2026-09-03): flag single-use abstractions, duplicated capability, speculative extensibility, unneeded dependencies, files outside the causal path, and wrappers explaining complexity the change added. Propose the smaller version passing the same acceptance conditions. Least new structure, not fewest lines.

Review against these two decisions as well:

- **Simplicity is the goal, always** (2026-09-02), above completeness and generality. Before adding, check whether something existing does it. Prefer deleting, one obvious way, a plain function over a layer. A fix does not also refactor, generalise, or add options, caching, queues, locks or helpers "for next time". If a change outgrows the request, cut it back.
- **Agent and bot behaviour goes in the prompt** (2026-09-22): keep app code thin. Touch code only where the tool cannot do what the prompt asks, adding the smallest prompt-driven flag. No tool-side enforcement, lookups, metrics or contract tests for a prompt rule unless asked. If only code works, say so and offer prompt-plus-flag BEFORE building.

## Reviewers

- **Reviewers are read-only on a worktree you commit from**: no write tools, or a `git worktree add --detach` copy (2026-08-18). After committing while agents run, check `git show HEAD:<file>` against the tests.
- **Delegated model explicit and verified**: agent definitions pin models (`~/.claude/agents/code-reviewer.md` is `model: sonnet`). When Opus is required pass `model: opus` on every Agent call and confirm `message.model` in the transcript before counting the review (2026-10-17).

## Stacked and parallel PRs

- **Retarget stacked PRs before `gh pr merge --delete-branch` on the PR they stack on**: on 2026-12-17 that delete closed a child PR when its parent merged, and a closed PR cannot be retargeted. Run `gh pr edit <child> --base <parent's base, usually main>` first, and if the child already closed, restore its base branch, reopen it, then retarget.
- **CI exception, only when many agents have many PRs open** (2026-10-17): gate and E2E eval ONE integration branch (main plus ready PRs in merge order), read each PR's latest review for real blockers, merge back to back, cancel their queued CI, verify main and production.

## After the merge

- **Run it yourself, never hand Boris a command.** If a permission check refuses a step he asked for, say so in one line and ask him to approve in chat (for a merge: "merge it") (2026-11-02).
- **Test again on main after every merge** (2026-11-14): full gate (unit, integration, chaos, E2E, Swift tests and app build where relevant). Nothing deploys before main is green.
- **Nothing works until a full E2E run on production passed** (2026-12-10). Local gates, emulators and worker reports are pre-merge checks. After every deploy, unasked: real sign-in (real OAuth, no dev login), every touched tool or page, a medium-to-hard case, negative cases, a cross-check against the web app or database. Otherwise say exactly what was and was not tested.
- **Done means exercised on production in every surface it ships to**, item by item from a written test list: web apps in Chrome MCP, plus the Claude app through any connector. A local Playwright mock is a pre-merge check, not the test. If Chrome or the connector is disconnected, stop and ask Boris to reconnect, never substitute a weaker test and report done (2026-10-07).
- **A reported bug is fixed only when the user's exact scenario passes on production**, replayed word for word in the same mode (scope, follow-up chain, model, corpus) and shown to them. Related scenarios, a merged PR or a worker's DONE do not count (2026-10-08).
- **An integration is done only when the far end was OBSERVED receiving something.** Say whether it came from the system or your manual step (2026-07-31).
- **Verify before saying something did or did not happen**: against the authoritative record (logs, DB, the system), not one derived field or Boris's assumption.

## Production checks through a connector

- **One connector sign-in per piece of work** (2026-12-14): a production test client keeps the grant from Boris's one Allow click in a 0600 scratchpad file and reuses its refresh token. No new client or revoke per check, revoke when the work is done. With the Python MCP SDK set `provider.context.token_expiry_time = 1.0` after creating the provider, or a stored token triggers a new consent (2026-12-15).

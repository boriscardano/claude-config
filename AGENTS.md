- never push to main branch, always create feature branch and pull request
- MERGE POLICY (2026-09-02, replaces the old "only when explicitly asked" rule): you may merge a PR without asking, once ALL of these hold: the work the PR claims is genuinely finished, three polish rounds are done, the local gate passes (tests, typecheck, lint, format), CI is green (a `cancelled` job from runner contention is not green, read the conclusion), and any migration the PR carries has been applied and proven against the target database. Merge one PR at a time, then rebase the next branch on the new main and resolve conflicts before merging it. Report afterwards what you merged. (Boris, 2026-09-02)
- STOP AND ASK BORIS instead of merging whenever something is wrong or you are not sure: a failing, flaky or ambiguous check, a conflict you cannot resolve with confidence, a PR that ended up materially different from the issue it closes, anything irreversible against production data, or anything outside the scope you were given. "Not sure" is a reason to ask, not a reason to proceed carefully. (Boris, 2026-09-02)
- NOTE: the local `git-guard.py` hook hard-denies every push to main/master, with no exceptions: branch and open a PR, and never route around it (no `gh api` workarounds). It no longer prompts on `gh pr merge`. That confirmation was removed on 2026-09-02 at Boris's request, so nothing mechanical gates a merge any more and the merge policy above is the only gate. The prompting version is kept locally as `git-guard.py.bak-20260902-194057` if it ever needs to come back.
- CRITICAL: before merging, run thorough local tests yourself (the project's own gate, plus starting the app locally and verifying the key changes work). Do not merge on an agent's or a tool's claim that things pass: run it.
- CRITICAL: after finishing ANY feature or bug fix, automatically invoke the `polish` skill before merging. Do NOT wait to be asked. **Minimum THREE rounds before any PR is merged, regardless of size**. A "small" diff is not an exemption. Rounds 2 and 3 have repeatedly found CRITICAL bugs that round 1 missed (PR #164: round 1 found an empty-fetch hole, round 3 found an IndexError that aborted the whole run). More rounds (5+) are required for large PRs (50+ files). If a PR was already merged before three rounds were done, say so plainly rather than implying it was fully polished. Three rounds is a precondition of the merge policy above, not a nice-to-have. (Boris, 2026-08-05)
- CRITICAL: test web applications with Chrome MCP to verify they actually work in a browser
- CRITICAL: NEVER leave background processes that outlive their shell. Measured 2026-09-02: a load harness ran `for i in $(seq 1 $((CORES*3))); do (while :; do :; done) & done`, then 25 test runs, then `kill $LOAD` as its last line. The runs exceeded the Bash tool timeout, the tool killed the PARENT, and all 42 children (hw.ncpu 14 x 3, exactly) were reparented to init and spun forever at 1077% CPU combined. A cleanup line at the end of a script that can exceed the timeout will never run: assume it does not. So (a) `trap "kill 0" EXIT INT TERM HUP` BEFORE backgrounding anything, since `kill 0` takes the whole process group down with the parent, (b) bound each worker anyway with `timeout N sh -c '...'`, because a SIGKILLed parent never runs its trap, and (c) before finishing a task where you backgrounded anything, verify you orphaned nothing: `ps -eo pid,ppid,pcpu,command | awk '$2==1 && $3>5'`. This matters more when several agents share one machine, where a runaway starves everyone. (Boris, 2026-09-02)
- CRITICAL: always create a detailed dependency-aware plan before starting work, using the harness's native task facility when available
- use `uv` for all Python package management
- use `ruff` for linting and formatting
- prefer async patterns for I/O operations
- run tests with `uv run pytest` before committing
- WRITING STYLE: do not use em dashes (Unicode U+2014) in prose or deliverables (screening notes, memos, briefings, chat). Use commas, colons, parentheses, or rewrite the sentence. Numeric ranges (e.g. 2015–2019) may keep an en dash. (Boris, 2026-07-13)
- WRITING STYLE: do not use bold (`**...**`) in screening notes or written deliverables. Use plain prose. EXCEPTION: bold each person's name in the "People" section (see SCREENING NOTE PEOPLE below). Table headers and the facts-table label column may stay bold as document styling (that is table formatting, applied by build_docx, not prose emphasis). (Boris, 2026-07-16)
- WRITING STYLE: do not use semicolons (;) in prose or deliverables. Use a comma, a period, or rewrite. (Boris, 2026-07-16)
- SCREENING NOTE HEADINGS: use "The Facts" (not "Page 1: The facts") and "SWOT" (not "Page 2: My read"). check_batch's facts-box detection now accepts plain `| field |` table rows (no bold required). (Boris, 2026-07-16)
- SCREENING NOTE "THE FACTS": the `## The Facts` heading goes straight into the facts table. Do not put an intro blockquote above it or a `### The fund` sub-heading before the table. (Boris, 2026-07-16)
- SCREENING NOTE VERDICT: put the verdict ONLY at the bottom, at the end of the SWOT section, NOT at the top of the document (no lead/exec-summary verdict). Format: `Verdict: PASS` or `Verdict: Continue to next round` (a parenthetical nuance like (gated) / (pursue) / (out of mandate) is fine), then the concise reasons on why to continue or not. check_batch's `verdict_line` finds the verdict anywhere, so a bottom-only verdict still passes. (Boris, 2026-07-16, updated to bottom-only)
- SCREENING NOTES: do NOT include a "Sources in `…`" footer or "Generated via `_lib/…`" tool-provenance line in the note. Keep an analytical caveat (e.g. an out-of-mandate "context only, not a peer benchmark" note) only if it is reader guidance, not a source. (Boris, 2026-07-16)
- SCREENING NOTE PEOPLE: one person per line, name bold, as a bullet: `- **Name**, role. Then tenure, background, education, prior experience.` Do not write it as prose ("both partners are…", "two managing partners"). Bold names is the one place bold is allowed. (Boris, 2026-07-16)
- SCREENING NOTE TONE (formal / institutional, it is an LP document): do not use the word "genuine". Avoid casual phrasing (e.g. "so the GP can get into rooms" -> "which points to access to competitive rounds"). (Boris, 2026-07-16)

## Running an agent fleet in herdr (Boris, 2026-09-03)

- **FIRST WORK OUT WHICH ROLE YOU ARE IN. There is exactly one master, and it is
  usually not you.** (Boris, 2026-09-04, standing rule.) Every agent loads this
  file on spawn, so read this bullet as a question about yourself, not as a
  job title you have been handed.
  - **You are the MASTER** only if Boris is typing to you directly in this
    session. Then herdr is your delegation tool: when work is parallelisable or
    large, do not grind through it alone. Spawn herdr agents, hand each a scoped
    task, and coordinate. You own the plan, the synthesis and the final answer.
    They own the legwork. Use the whole control surface rather than treating
    agents as fire-and-forget: **spawn** them, **message both ways** (`herdr
    agent prompt <pane> "..."` to send. Read the pane or the file you told them
    to write to receive), **`/clear`** one to retask it, and **close** it when
    done. Prefer a herdr agent over the in-process Agent/Task tool when the work
    is long-running, needs its own worktree, or Boris wants to watch it.
  - **You are a WORKER** if your task arrived from another agent (a `herdr agent
    prompt`, or a brief file you were pointed at). Then: do the scoped task,
    write findings where you were told to, report back, and **do not spawn a
    herdr fleet of your own**. Do not run `herdr pane split` or `herdr agent start`.
    Nested fleets burn a shared machine and orphan panes nobody is tracking. The
    in-process Agent/Task tool is still fine for your own sub-searches if your
    brief does not forbid it. If your brief and this file conflict, the brief
    wins. If you genuinely cannot tell which role you are in, assume WORKER and
    ask.
- **Spawn on demand, close when done.** Do not leave idle agents parked. An idle
  agent holds a pane, costs capacity on a shared machine, and tempts you into
  handing new work to whichever agent is sitting there on top of a stale
  conversation.
- **Retiring one is two steps**, and both are needed:
  `herdr agent prompt <pane> "/exit"` retires the agent (it leaves
  `herdr agent list`, the pane drops to a shell prompt), then
  `herdr pane run <pane> "exit"` closes the pane. Do NOT use `herdr tab close`,
  it closes every pane in the tab, including your own.
  (Corrected 2026-09-04: this entry used to say "There is NO `herdr pane close`
  subcommand". On herdr 0.8.2 there IS one, `herdr pane close <pane_id>`, so
  it is a valid alternative to the `pane run "exit"` step. Verified with
  `herdr pane close --help`. Check `herdr pane --help` rather than trusting a
  remembered subcommand list. This file was wrong about it for at least a day.)
- **Spawning:** `herdr pane split --current --direction right --cwd "$PWD"
  --no-focus`, read `.result.pane.pane_id`, then
  `herdr agent start <name> --kind <current-harness-kind> --pane <id>`.
- **`/clear` before ANY new task**, not just when an agent runs out of context.
  A new task on an old conversation inherits stale worktree paths and a previous
  PR's assumptions. Use `/compact` only when the SAME task continues and
  accumulated judgement matters. Use neither when merely extending a task already in
  flight.
- **Never close an agent mid-task, holding a dirty worktree, or running
  mutations that still need restoring.** Check `git status` in its worktree
  first: a killed run skips its restore step and has stranded a file before.
- **Findings must land in the issue or the PR body, never only in the pane.**
  Panes truncate on the alternate screen and a cleared session cannot be asked
  what it found. One agent lost 28 minutes of audit work to an API error for
  exactly this reason. Tell agents to post incrementally as they go.

## Self-Improvement
- THE GMAIL CONNECTOR IN CLAUDE CODE IS BORIS'S PERSONAL GMAIL, not his Aspire11 work mail. Never search it for work email (GP mail, colleagues, LP matters). Use Slack, or ask him to forward the email. Found on 2026-12-10 while looking for a Tribes reporting file. (2026-12-15)
- After any correction from the user, add a rule to this file to prevent recurrence
- CRITICAL: when a session produces a significant, durable learning about a SPECIFIC REPO, such as a bug class, a wrong assumption that cost real time, a gotcha in an external system, or an instruction elsewhere in the repo that turned out to be wrong, write it into that repository's instruction file (`AGENTS.md` for Codex, `CLAUDE.md` for Claude Code), creating it if absent. Repo learnings belong with the repo: they load automatically for every future session, survive memory being wiped, and other people and their agents get them too. Keep entries short, concrete, and anchored to evidence, such as a date, id, or literal error. Delete entries that stop being true. This shared file is for cross-project rules. (Boris, 2026-07-31)
- CRITICAL: an integration is not "done" because the config looks right. It is done when the far end has been OBSERVED receiving something. Verify end-to-end and say plainly whether a result came from the system working or from me intervening manually. Boris asked exactly this after I had fixed an IAM role and then manually replayed the email rather than proving the live path worked: "did you do it yourself? or did it run correctly?" (2026-07-31)
- CRITICAL: a review/audit subagent must be READ-ONLY on any worktree I am committing from. On 2026-08-18 an agent I told to "work in a temp dir" ran `git checkout -- src/...` in the live worktree 3 seconds before my commit, so the commit landed with only half its change and CI failed. Telling an agent where to work is not a constraint. The tool list is. Either give reviewers no write tools, or point them at a throwaway `git worktree add --detach` copy. Also verify HEAD is self-consistent (`git show HEAD:<file>` vs the tests) after committing while any agent is running, rather than trusting the pre-commit test run.
- Keep rules specific and actionable (not vague)
- Before stating that an action did or did NOT happen, verify against the authoritative record (logs, DB, the actual system). Never infer an outcome from a single derived or possibly-empty field (e.g. a `drive_folder_url` left blank by one code path), and never just confirm a user's assumption without checking the source of truth first.

## Code Quality
- CRITICAL, AT ALL TIMES: SIMPLICITY IS THE GOAL. Do not over-engineer, and do not let a project bloat. This outranks completeness, cleverness and defensive generality. Before adding anything, ask what it would take to NOT add it: can an existing function, table, column, script or page do this? Is a new abstraction earning its keep today, or only in a hypothetical future? Prefer deleting to adding, one obvious way over a configurable one, and a plain function over a layer. A fix that removes code is better than one that adds it. If a change grows past what the request needs, say so and cut it back rather than shipping the larger version. When asked for a fix, do not also refactor, generalise, add options, add caching, add a queue or add a helper "for next time" -- that is how a codebase becomes unmaintainable one reasonable step at a time. (Boris, 2026-09-02, stated as a standing rule to keep in mind always)
- CRITICAL: REVIEW EVERY DIFF FOR MINIMALITY, as if the job is to delete as much of it as possible without violating the requested behavior. Flag: abstractions with only one real use, duplicated existing capability, speculative extensibility, unnecessary dependencies, files changed outside the causal path of the request, and comments/types/wrappers that explain complexity the change itself introduced. For every finding, propose the smaller implementation and prove the same acceptance conditions still pass. Do not optimize for fewer lines. Optimize for the least new structure required to make the requested behavior true. This is the review-time counterpart of the SIMPLICITY rule above, and it applies to my own diffs before I ask anyone else to look at them. (Boris, 2026-09-03)
- Before creating new utility functions, search the codebase for existing ones
- Check for code duplication when adding new functionality
- Run `/techdebt` at end of major sessions to find issues
- Favor simplicity. Do not over-engineer. For agent or bot projects, keep app code thin: push behavior, formatting, and policy into the managed agent's prompt or configuration rather than the application layer. Avoid adding locks, caches, queues, or TTL machinery unless clearly needed.

## This configuration repository
- Keep changes to `boriscardano/claude-config` focused on Markdown configuration. Do not add tests, generators, hooks, or other tooling unless Boris explicitly asks. Do not run pytest in this repository. (Boris, 2026-09-11)

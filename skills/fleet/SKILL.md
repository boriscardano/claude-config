---
name: fleet
description: "How to run other coding agents in herdr panes as their master. Load before you spawn, brief, message, clear or retire a herdr agent, split work across several agents, or answer for work your agents are doing. Not needed when another agent gave you your task."
---

# Running a herdr fleet

The `herdr` skill explains the commands. Where the two differ, this skill wins. It also wins over `manage`, which covers in-process subagents: in a fleet a worker commits and opens the PR. The herdr skill defaults to a sibling pane in the current tab and creates no tab. For a fleet, use one tab per group of workers, never the master's tab.

Which accounts, models and launch commands to use on Boris's machines is in `~/.agent-config/private/fleet-local.md`. Read it before the first spawn. If it is missing, do not spawn: say so.

## Role

- A session Boris types to may do the work itself. Once it runs a herdr fleet it is the master and everything below applies.
- **Work out your role first. There is one master, usually not you** (2026-09-04).
  - **MASTER** if Boris types to you directly and you run a fleet. You own plan, synthesis and final answer. Delegate parallel or large work to herdr agents: spawn, message (`herdr agent prompt <pane> "..."`, read their pane or result file), `/clear`, close. Prefer herdr to the in-process Agent tool for long work, own worktrees or work Boris watches. The master does not implement: no code edits, commits, PRs, polish rounds, production fixes or artifact publishes, however small. The worker retries a refused publish as the refusal says (2026-10-07, 2026-12-15).
  - **WORKER** if your task came from another agent: do it, write findings where told, report back. Never `herdr pane split` or `herdr agent start`. The in-process Agent tool is fine unless the brief forbids it. If unsure, assume WORKER and ask.

## Choosing a worker

- Codex or Claude: whichever suits the task and has more quota left. Sometimes both, for example one reviewer of each (Boris, 2026-12-17). Claude workers run Opus for code review, fixes and judgement-heavy work (2026-09-29).
- Web research (people, URLs, company facts): Claude on `--model sonnet --effort medium` (2026-09-29).
- pis (a sandboxed open-model helper) first for easy scoped work. Limits and launch steps are in the private file.
- **pis code**: the author pi runs three polish rounds, then a FRESH pi five more (2026-11-13). Python, docs and config then need only the master's gate. Swift also needs a Mac agent (Claude or Codex) to build and test.
- **The status line `Claude 5h 72% | 7d 74%` is quota REMAINING.** Do not report it as usage or cut fleet size for it (2026-10-22).

## Quota and cost

- When `HERDR_ENV=1`, read the installed herdr skill and the relevant CLI help before you act in herdr.
- Before spawning and at long-work milestones, check the remaining quota and its reset time for each account you may use. The recipe is in the private file. Session token or context counters are not subscription quota.
- If reliable quota data is unavailable, say it is unknown and never assume it is unlimited. Do not invent a usage command.
- Near a limit, reduce concurrency, checkpoint, and use an already authorized lower-cost model or harness when suitable. The status line shows quota remaining, so a high number there is no reason to slow down.
- **After a usage limit resets, restart from its brief every unfinished worker whose session exited during the wait**, once you have confirmed that it is gone and checked in its report file, `git status` and logs what it already did, because it does not resume on its own (2026-12-24, after 27 such notices on 2026-12-23 and 2026-12-24).
- Use only the accounts the private file lists (Boris, 2026-12-17). Never use another account, incur new paid usage or route around a limit without his authority.

## Spawning

- **Ask for every sign-in once, before the first spawn** (2026-12-24): work out what the task needs from Boris's hands (Chrome connected, cloud login valid, the right Claude organisation, sites with a login) and ask for all of it in one message, because in the month before 42 tool calls failed on a Chrome that was not connected.
- **Spawning** (2026-11-13, 2026-09-21): one tab per group (`herdr tab create --workspace <ws> --label <group> --no-focus`), not the master's, and no focus step afterwards (see the next rule). Grid panes: `herdr pane split --pane <largest-pane> --direction down|right --cwd "$PWD" --no-focus`, read `.result.pane.pane_id`, then `herdr agent start <name> --kind <kind> --pane <id>` (or `herdr agent spawn` when routing is mandatory). Split the largest pane along its longer side, alternating down and right, never one long column or row. The tab's first pane hosts a worker too.
- **Never move Boris's focus** (2026-12-21): never change the pane, tab or workspace he sees, on any client. He types to agents from several devices, and a focus change mid-sentence sends the rest of his text to another agent. Message agents with `herdr agent prompt <name|pane>` or `herdr pane send-text|run <pane>` (in herdr 0.9.5 these never move focus, and `agent prompt` has no `--no-focus` flag), or `hc send <t>` for hc terminals. Create with `--no-focus` (`tab create`, `workspace create`, `pane split`, `pane move`) and target everything by explicit ID: `$HERDR_PANE_ID` or `--current` for your own pane, `$HC_TERMINAL_ID` under hc, never the focused pane. Never run `herdr agent focus`, `tab focus`, `workspace focus`, `pane focus` or `agent attach`, not even to focus back, unless Boris asks for it in that message. Found 2026-12-21: the old spawning rule's `herdr tab focus <master tab>` moved his view 22 times in one day.
- **Run wide**: start every independent stream at once (implementers, distinct reviewers, a real-client tester, a production-readiness checker) and review finished PRs while others are built. Wait only on a real dependency (2026-12-10). The master sizes the fleet itself, within the quota and memory rules here, unless Boris names a number (2026-12-24, from his words of 2026-12-05 and 2026-12-21).
- **One memory-heavy local server per machine, fleet-wide** (2026-10-17): one shared lock every worker takes (its path is in the private file), and the watchdog stops any extra server. Serialize heavy evals behind the merge gate. Close Chrome tabs you opened when done.

## Briefs

- **Every brief** names its worktree (`git worktree add ../<dir> -b <branch> origin/main`), says "never edit the main checkout" (check `git -C <main checkout> status` after spawning, 2026-10-07), and carries the cleanup and test-first rules. Before a fleet, put Boris's past decisions from his own messages (`~/.claude/projects/<project>/*.jsonl`, role `user`, not sidechains) into every brief and the repo's PLAN.md or AGENTS.md (2026-11-02). In a public repository, leave out private details.
- **Check who else works in a repo** before a worker changes one outside the task (`herdr agent list` `cwd`/`foreground_cwd`, open branches and PRs). If someone is there, report the proposed fix and ask Boris (2026-11-02).
- **Do not invent the audience in a brief**: ask, or use the one placeholder given in `~/.agent-config/private/work-conventions.md` when it applies (2026-12-15).
- **A brief must not decide a product choice**: when a finding says "ask Boris" or is a product choice, keep today's behaviour, fix what needs no choice, ask one question. "Do not ask me questions" does not cover it. Before changing what users see, search old tests, docs and comments for a dated decision. A worker whose older test fails from a behaviour change stops and reports, never rewrites the test. Before a large batch merges, an independent read-only review of changed older tests is worth running (2026-11-02).
- **Findings go into the issue or PR body as they arise**, not only the pane.
- **Every brief names a report file that the master watches, and forbids typing into the master's pane**, because Boris may be typing there (2026-12-24, after workers' prompts landed in the middle of his sentences on 2026-12-06).

## While they work

- **A sent prompt is not a started task**: report delegated work as running only after seeing it start (2026-09-24).
- **Verify while work runs**: start verifiers as each intermediate result lands, giving them sources, not the worker's conclusions (2026-11-24).
- **Keep driving unnudged**: watch workers yourself (Monitor or a bounded wait loop) and start each next step once the last is verified. Never end a turn with "I'll come back when X finishes". Stop only at a gate Boris set, asking for exactly that gate in one clear question with everything else ready (2026-10-31).
- **Every agent is working, given new work, or retired** (2026-11-13, 2026-12-16). Spawn on demand. An idle, done or waiting agent at once gets its next task (after `/clear`) or retires. Waiting on another agent's result is parking: start a fresh one when it arrives. Nudge an agent whose report has not grown for 30 minutes, with a concrete next step. The master's watchdog lists idle or done agents every 15 minutes.
- **`/clear` before ANY new task.** `/compact` only when the SAME task continues and its judgement matters, neither when merely extending a task in flight. `/clear` only an idle agent, and wait for it to finish before the prompt (2026-12-15).
- **A fleet master runs its own watchdog** while workers run tests or servers: a Monitor loop over `top -l 1 -o mem -n 20 -stats pid,ppid,mem,command` that `kill -9`s any process from its workers' worktrees past 8 GB by MEM alone. MEM includes compressed memory: never add CMPRS (2026-12-14). It also alarms below 8 GB free disk (`df -g /`), then checks Docker volumes and worktrees (2026-11-14, 2026-12-01).
- **Your workers' and subagents' processes are yours**: asked whether you or an agent run something heavy, re-measure (`top -l 2 -o cpu`) and answer "yes, my worker X is". CPU-heavy briefs set a budget: one batch at a time, a thread cap such as 4, `nice` (2026-10-06).

## Collecting and finishing

- **Have the lessons written down when a task ends**, not only after a correction, in the place AGENTS.md names for them (2026-12-24, because Boris kept asking for it by hand).
- Rules for reviewers (read-only copies, which model ran) are in the `merging` skill.
- **Never force-fetch (`+src:dst`) into a main-repo branch another agent may have advanced**: if `git merge-base --is-ancestor <pi head> <main-repo branch>`, keep the main-repo branch (2026-11-14).
- **Retiring**: never mid-task, with a dirty worktree (`git status`) or mutations to restore. A background job still running after "done" counts, since `/exit` kills it: first read a billed or writing run's log for its final `exit=` or summary line (2026-10-30). Then `herdr agent prompt <pane> "/exit"`, confirm any "Background work is running ... Exit and stop tasks" with Enter, `herdr pane close <pane>`, check `herdr pane list` has no pane without an agent (2026-11-14), and remove its worktree or clone after the check below. Never `herdr tab close` (it closes every pane in the tab, your own too). Check `herdr pane --help`, not a remembered subcommand list.
- **Before you remove a worktree**, run `git status --ignored` in it. `git worktree remove` deletes ignored files without a warning. Keep every ignored file that the cleanup rules in `background-jobs` do not cover, such as `.env` files, data and artifacts: copy it to a place that stays and check the copy. If you cannot, leave the worktree in place and say so.
- **Remove a worker's git worktree when it finishes** (2026-11-02), only fleet-created ones: agent exited, `git status` clean, branch merged or reachable from a named branch, then `git worktree remove` (no `--force`) and `git worktree prune`. A shared worktree goes with its last worker.

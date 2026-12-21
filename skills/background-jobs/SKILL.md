---
name: background-jobs
description: "Shell traps, timeouts, memory limits and cleanup on Boris's machines. Load before you run a gate, put a process in the background, start a dev server, watcher, Docker container or long test run, start anything that needs several GB of memory, or clean up containers, volumes, caches and temporary copies."
---

# Background jobs, memory and cleanup

## Processes

- **No background process may outlive its shell.** A cleanup line at the end of a script that can hit the tool timeout never runs (2026-09-02).
  - Before backgrounding: `trap 'trap - EXIT INT TERM HUP; kill 0' EXIT INT TERM HUP`. The reset is mandatory: a bare `trap "kill 0" EXIT INT TERM HUP` never exits in zsh (the Bash tool shell), since `kill 0` signals the shell, re-runs the TERM trap and loops at 100% CPU growing ~50 MB/s (2026-09-14). Stop such a shell with `kill -9 -PGID`, never TERM.
  - Bound each worker with `timeout N sh -c '...'`. `timeout` (without `--foreground`) starts a new process group that `kill 0` misses: kill a backgrounded `timeout` PID explicitly in the trap (2026-10-31).
  - In bash a signal trap must exit: `cleanup(){ trap - EXIT INT TERM HUP; ...; }; trap cleanup EXIT; trap 'cleanup; exit 143' INT TERM HUP`. After TERM, confirm the PID is gone (2026-11-03).
  - Before finishing: `ps -eo pid,ppid,pcpu,command | awk '$2==1 && $3>5'`.
- **A data collection Boris started runs non-stop**: after a timeout or crash restart at once and chain the next run, asking only for what needs his hands (login, CAPTCHA) (2026-12-06).

## Memory

- **Watch memory and swap** during gates or background shells (`top -l 1 -o mem -n 8 -stats pid,ppid,mem,cmprs,command`, `sysctl vm.swapusage`). Stop anything of yours past a few GB (fleet limit 8 GB by MEM, the one known exception in size is in `~/.agent-config/private/fleet-local.md`) and tell workers to. Run a new or changed test alone with a timeout first (2026-11-02).
- **One memory-heavy local server per machine, fleet-wide** (2026-10-17): one shared lock every worker takes (its path is in `~/.agent-config/private/fleet-local.md`), and the watchdog stops any extra server. Serialize heavy evals behind the merge gate. Close Chrome tabs you opened when done.
- **Your workers' and subagents' processes are yours**: asked whether you or an agent run something heavy, re-measure (`top -l 2 -o cpu`) and answer "yes, my worker X is". CPU-heavy briefs set a budget: one batch at a time, a thread cap such as 4, `nice` (2026-10-06).

## Cleanup

- **Never delete anything** (2026-10-22): no deleting, trashing, archiving or removing data in any system, even apparent duplicates, test data or Drive trash, even when asked to "fix". Report what should go and why. Overrides "fix, do not ask". Exceptions: items Boris names, each checked right before, moved to a recoverable trash (never permanent deletion) and logged, and what the cleanup and worktree rules above allow.
- **Every agent cleans up everything it created, as it goes and when it finishes** (2026-12-01): `docker rm -fv` test containers, the dangling volume a DB test leaves (compare `docker volume ls -q -f dangling=true` before and after, never `docker volume prune`), `.next`, caches, temp folders, review copies, Xcode `derivedDataPath` folders. Reviewers symlink the author's `node_modules`. Also approved for removal: finished pis clones, the master's temp build output, stopped Docker leftovers of the projects named in `~/.agent-config/private/fleet-local.md` (2026-11-14).

A fleet's worktrees: see the `fleet` skill. Everything else falls under the rule never to delete. A general request to clean up covers only this list: for the rest, list the items with their sizes and ask. Never run `docker system prune`, which removes other people's containers and, with `--volumes`, their data.

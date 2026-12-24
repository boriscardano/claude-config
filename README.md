# Shared agent configuration

This repository is the source of truth for personal Claude Code and Codex Markdown configuration.

- `AGENTS.md` contains the rules every session needs, at most 9,000 bytes. `CLAUDE.md` imports it for Claude Code.
- `skills/` contains portable Agent Skills. Both harnesses discover these through symlinks to this directory. Procedures live here and load only when needed: `fleet` (running herdr agents), `merging` (merge order and production proof), `background-jobs` (shell traps, memory, cleanup), `scheduled-tasks` (tasks that run unwatched) and `reader-documents` (documents and messages for readers).
- `private/` is ignored by git and exists only on Boris's machines. It holds notes that do not belong in a public repository, with a `README.md` that says when to read which file.
- `agents/` contains the canonical public Markdown specialist definitions. Two agents with internal references remain local-only because this is a public repository.

## Local installation

Clone this repository somewhere stable, for example `~/.agent-config`. Preserve existing paths as dated backups before replacing them. Then:

- Link both `~/.claude/skills` and `~/.agents/skills` to the checkout's `skills/` directory.
- Link each public Markdown agent from `agents/` into `~/.claude/agents`. Keep local-only agents as ordinary files in that directory.
- Install the private notes in the checkout's `private/` before you activate or update `AGENTS.md`, because its pointers lead there. If the installed `.gitignore` does not cover the folder yet, add `private/` to `.git/info/exclude` first, and confirm with `git check-ignore private/README.md`.
- Link `~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` to the corresponding files in the checkout.
- Back up and remove the active `~/.claude/commands` directory so legacy commands do not duplicate the skills.

Keep harness-specific settings, hooks, and Codex TOML agents local. Restart the relevant harness after changing global instructions or agent definitions. Both tools detect skill changes automatically, but restarting remains a safe fallback.

## Portable workflows

- `$polish` in Codex, `/polish` in Claude Code
- `$implement-issue` in Codex, `/implement-issue` in Claude Code
- `$batch-implement` in Codex, `/batch-implement` in Claude Code
- `$manage` in Codex, `/manage` in Claude Code
- `$techdebt` in Codex, `/techdebt` in Claude Code
- `$catchup` in Codex, `/catchup` in Claude Code

## Updating the configuration

Edit the Markdown files, commit the change on a feature branch, and open a pull request. Scan the diff for private details before pushing.

- After a correction, update the matching rule if there is one, otherwise add one of at most two sentences, specific and actionable, with a date.
- Repo-specific lessons and project facts go into that repo's `AGENTS.md` / `CLAUDE.md` (created if absent), README.md or docs/ through a PR, never agent memory. Short, anchored to evidence, deleted when untrue (2026-07-31, 2026-10-07).

This repository stays Markdown configuration: no tests, generators, hooks or tooling unless Boris asks, and no pytest (Boris, 2026-09-11).

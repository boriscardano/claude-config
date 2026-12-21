# Shared agent configuration

This repository is the source of truth for personal Claude Code and Codex Markdown configuration.

- `AGENTS.md` contains the rules every session needs, at most 9,000 bytes. `CLAUDE.md` imports it for Claude Code.
- `skills/` contains portable Agent Skills. Both harnesses discover these through symlinks to this directory. Procedures live here and load only when needed: `fleet` (running herdr agents), `merging` (merge order and production proof), `background-jobs` (shell traps, memory, cleanup) and `reader-documents` (documents and messages for readers).
- `private/` is ignored by git and exists only on Boris's machines. It holds account, machine, firm and project details, with a `README.md` that says when to read which file. This repository is public, so such details never go into a tracked file.
- `agents/` contains the canonical public Markdown specialist definitions. The two Aspire11 CRM and PitchBook agents remain local-only because this is a public repository.

## Local installation

Clone this repository somewhere stable, for example `~/.agent-config`. Preserve existing paths as dated backups before replacing them. Then:

- Link both `~/.claude/skills` and `~/.agents/skills` to the checkout's `skills/` directory.
- Link each public Markdown agent from `agents/` into `~/.claude/agents`. Keep local-only agents as ordinary files in that directory.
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

This repository stays Markdown configuration: no tests, generators, hooks or tooling unless Boris asks, and no pytest (Boris, 2026-09-11).

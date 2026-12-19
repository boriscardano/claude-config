---
name: catchup
description: Load the current repository's in-progress work into context so a coding task can be resumed safely.
---

# Catch up on in-progress work

Fetch the remote, identify the current branch, and preserve the working tree. On a feature branch, do not rebase automatically. Instead, show commits ahead of and behind the actual base branch.

Inspect the full local state: `git status`, unstaged and staged diffs, commits not on the base, stashes, worktrees, and the current user's open pull requests. Summarize unfinished work, possible conflicts, and what is ready to continue. Do not modify files, branches, or remote state beyond fetching.

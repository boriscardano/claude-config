#!/usr/bin/env python3
"""PreToolUse guard for the Bash tool — enforces CLAUDE.md git rules.

- DENY any `git push` that targets main/master (never push to main).

`gh pr merge` is deliberately NOT gated here. Boris asked for it to stop
prompting on 2026-09-02: an agent that has finished the work, run three polish
rounds and confirmed CI is green may merge without a confirmation. When to
merge is now decided purely at the instruction layer (CLAUDE.md), which is
also where the "come and ask when something is wrong or uncertain" rule lives.

Blocks when a push target cannot be determined. If the guard itself crashes, it
blocks only a command that plainly reads as a push to main or master, so a
broken guard never stops every Bash call.

It reads shell text, nothing more: a push inside a script, another language or
a message to another terminal passes.
"""

import json
import os
import re
import subprocess
import sys

PROTECTED = {"main", "master"}
WRAPPERS = {"sudo", "command", "env", "nohup", "time", "timeout", "caffeinate", "xargs"}
SHELLS = {"bash", "sh", "zsh", "dash", "fish"}
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "{", "!"}
GIT_VALUE_OPTS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}


PLAIN = re.compile(r"[^ \t\n\\'\"`$()|;&<>#]+")
SINGLE_QUOTED = re.compile(r"'([^']*)'?")
ANSI_QUOTED = re.compile(r"'((?:[^'\\]|\\.)*)'?", re.DOTALL)  # $'it\'s'
BACKTICKS = re.compile(r"`((?:[^`\\]|\\.)*)`?", re.DOTALL)
REDIRECT = re.compile(r"<<<|<<-?|[<>]+[&|]?")


def parse(text, i=0, closer="", heredocs=None):
    """Split shell text into simple commands. Returns (commands, end position).

    A command is a list of words without quotes, redirects and heredoc bodies.
    The commands of a nested shell, as in ( ), $( ) or backticks, come as a tuple.
    """
    commands, words = [], []
    word = redirect = None
    heredocs = [] if heredocs is None else heredocs  # opened, body still to come
    open_cases = 0

    def end_word():
        nonlocal word, redirect
        if word is None:
            return
        if redirect is None:
            words.append(word)
        elif redirect in ("<<", "<<-"):
            heredocs.append((word, redirect, words))
        word = redirect = None

    def end_command():
        nonlocal words, redirect, open_cases
        end_word()
        if words:
            first = next((w for w in words if w not in KEYWORDS), "")
            open_cases += (first == "case") - (first == "esac")
            commands.append(words)
        words, redirect = [], None

    def nested(start):
        """Parse a nested shell up to its closing bracket, return the position after it."""
        inner, after = parse(text, start, ")", heredocs)
        if inner:
            commands.append(tuple(inner))
        return after

    def substitution(i):
        """Position after a $(...) or backticks at i, or None if there is none."""
        if text.startswith("$(", i):
            return nested(i + 2)
        backticks = BACKTICKS.match(text, i)
        if backticks:
            commands.append(tuple(parse(backticks.group(1))[0]))
            return backticks.end()
        return None

    while i < len(text):
        c = text[i]
        plain = PLAIN.match(text, i)
        if plain:
            word = (word or "") + plain.group()
            i = plain.end()
        elif c == ")":
            end_command()
            i += 1
            if closer and not open_cases:
                return commands, i  # else the end of a case pattern
        elif c == "\\":
            if text[i + 1 : i + 2] != "\n":  # else a line continuation
                word = (word or "") + text[i + 1 : i + 2]
            i += 2
        elif c == "'":
            quoted = (ANSI_QUOTED if text[i - 1 : i] == "$" else SINGLE_QUOTED).match(
                text, i
            )
            word = (word or "") + quoted.group(1)
            i = quoted.end()
        elif c == '"':
            i += 1
            chunks = [word or ""]
            while i < len(text) and text[i] != '"':
                after = substitution(i)
                if after:
                    chunks.append("$()")
                    i = after
                elif text[i] == "\\":
                    escaped = text[i + 1 : i + 2]
                    if escaped != "\n":  # else a line continuation
                        chunks.append(escaped if escaped in '$`"\\' else "\\" + escaped)
                    i += 2
                else:
                    chunks.append(text[i])
                    i += 1
            word = "".join(chunks)
            i += 1
        elif c in "$`":
            after = substitution(i)
            word = (word or "") + ("$()" if after else c)
            i = after or i + 1
        elif c == "#":
            if word is None:  # a comment
                end = text.find("\n", i)
                i = len(text) if end < 0 else end
            else:
                word += c
                i += 1
        elif c in "<>":
            if word and word.isdigit():
                word = None  # fd number in front of a redirect (2>&1)
            end_word()
            redirect = REDIRECT.match(text, i).group()
            i += len(redirect)
        elif c == "\n":
            end_command()
            i += 1
            for delimiter, kind, reader in heredocs:
                indent = r"\t*" if kind == "<<-" else ""
                body_end = re.compile(
                    "^" + indent + re.escape(delimiter) + "$", re.MULTILINE
                ).search(text, i)
                if body_end:
                    if is_bare_shell(reader):
                        commands.append(tuple(parse(text[i : body_end.start()])[0]))
                    i = body_end.end()
            heredocs.clear()
        elif c == "(" and word and word.endswith("="):  # an array, not a command
            inner, i = parse(text, i + 1, ")", heredocs)
            commands += [seg for seg in inner if isinstance(seg, tuple)]
        elif c == "(":
            end_command()
            i = nested(i + 1)
        elif c in "|;&":
            end_command()
            i += 1
        else:  # blank
            end_word()
            i += 1
    end_command()
    return commands, i


def strip_wrappers(seg):
    """Drop leading keywords (then, do), VAR=val and wrappers (sudo, env, ...)."""
    seg = list(seg)
    while seg:
        if seg[0] in KEYWORDS or re.match(r"[A-Za-z_][A-Za-z0-9_]*=", seg[0]):
            seg.pop(0)
            continue
        if os.path.basename(seg[0]) in WRAPPERS:
            wrapper = os.path.basename(seg.pop(0))
            while seg and (seg[0].startswith("-") or seg[0] == "{}"):
                seg.pop(0)
            if (
                wrapper == "timeout"
                and seg
                and re.fullmatch(r"\d+(\.\d+)?[smhd]?", seg[0])
            ):
                seg.pop(0)
            continue
        break
    return seg


def resolve_path(path, base):
    path = os.path.expanduser(path)
    if os.path.isabs(path):
        return os.path.normpath(path)
    if not base:
        return ""
    return os.path.normpath(os.path.join(base, path))


def current_branch(workdir):
    if not workdir or not os.path.isdir(workdir):
        return ""
    try:
        r = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=workdir,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return r.stdout.strip()
    except Exception:
        return ""


def parse_git(seg, cwd):
    """Return (subcommand, args_after_subcommand, workdir) for a git segment."""
    workdir = cwd
    i = 1
    while i < len(seg):
        tok = seg[i]
        if tok == "-C" and i + 1 < len(seg):
            workdir = resolve_path(seg[i + 1], cwd)
            i += 2
            continue
        if tok in GIT_VALUE_OPTS and i + 1 < len(seg):
            i += 2
            continue
        if tok.startswith("-"):
            i += 1
            continue
        return tok, seg[i + 1 :], workdir
    return None, [], workdir


def resolve_dst(refspec, current):
    """Destination branch of a refspec, or None if it cannot be determined."""
    dst = refspec.split(":", 1)[1] if ":" in refspec else refspec
    dst = dst.lstrip("+")
    if dst.startswith("refs/heads/"):
        dst = dst[len("refs/heads/") :]
    if not dst:
        return None
    if "$" in dst or "`" in dst or dst == "HEAD":
        return current or None  # dynamic — best effort, else unknown
    return dst


DENY_TARGET = (
    "This push targets '%s'. CLAUDE.md forbids pushing to main/master "
    "— create a feature branch and open a PR instead."
)
DENY_CURRENT = (
    "This would push the current branch '%s' directly. CLAUDE.md forbids "
    "pushing to %s — create a feature branch and open a PR instead."
)
DENY_ALL = (
    "`git push %s` pushes every local branch, main/master too. CLAUDE.md "
    "forbids that. Push your feature branch by name."
)
DENY_CRASHED = (
    "The push guard failed on this command, and it reads like a push to "
    "main/master. Run the push on its own, with your feature branch by name."
)
DENY_UNKNOWN = (
    "Could not determine which branch this push targets (main/master must "
    "never be pushed directly). Re-run with an explicit literal refspec, "
    "e.g. `git push origin <feature-branch>`."
)


def note_branch(sub, args, workdir, branches):
    """Remember the branch that a checkout, switch or worktree add leaves in a folder."""
    names = [
        args[i + 1]
        for i, a in enumerate(args[:-1])
        if re.fullmatch(r"-[a-z]*[bBcC]|--(force-)?create", a)
    ]
    others = [a for a in args if not a.startswith("-") and a not in names]
    if sub == "worktree" and others[:1] == ["add"] and names and len(others) > 1:
        branches[resolve_path(others[1], workdir)] = names[0]
    elif sub in ("checkout", "switch"):
        if names:
            branches[workdir] = names[0]
        elif len(others) == 1 and others[0] in PROTECTED and "--" not in args[:-1]:
            branches[workdir] = others[0]
        elif len(others) == 1 or "-" in args:
            branches.pop(workdir, None)  # a branch or a file: ask git at the push


def push_denial(seg, cwd, branches):
    """Return a denial reason if this segment pushes to a protected branch."""
    if os.path.basename(seg[0]) != "git":
        return None
    sub, args, workdir = parse_git(seg, cwd)
    if sub != "push":
        note_branch(sub, args, workdir, branches)
        return None
    if {"--dry-run", "-n", "--help", "-h"} & set(args):
        return None
    for flag in ("--all", "--branches", "--mirror"):
        if flag in args:
            return DENY_ALL % flag
    positionals = [a for a in args if not a.startswith("-")]
    if "--tags" in args and len(positionals) <= 1:
        return None  # pushes tags only, not a branch
    branch = branches.get(workdir) or current_branch(workdir)
    if len(positionals) <= 1:
        # implicit refspec: pushes the current branch
        if branch in PROTECTED:
            return DENY_CURRENT % (branch, branch)
        if not branch:
            return DENY_UNKNOWN
        return None
    for refspec in positionals[1:]:
        dst = resolve_dst(refspec, branch)
        if dst is None:
            return DENY_UNKNOWN
        if dst in PROTECTED:
            return DENY_TARGET % dst
    return None


def shell_script(args):
    """The command string of `bash -c`, also written -lc or -euo pipefail -c."""
    has_c, i = False, 0
    while i < len(args) and args[i].startswith("-"):
        has_c = has_c or "c" in args[i]
        i += 2 if args[i][-1] in "oO" else 1  # -o takes a value
    return args[i] if has_c and i < len(args) else None


def is_bare_shell(seg):
    """True for a shell that reads its commands from a heredoc, as in `bash <<EOF`."""
    seg = strip_wrappers(seg)
    return (
        bool(seg)
        and os.path.basename(seg[0]) in SHELLS
        and all(arg.startswith("-") for arg in seg[1:])
    )


def analyze(command, cwd, branches, depth=0):
    """Return a deny reason, or None if the command is allowed."""
    if depth > 3:
        return None
    return check(parse(command)[0], cwd, branches, depth)


def check(commands, cwd, branches, depth):
    for seg in commands:
        if isinstance(seg, tuple):
            reason = check(
                seg, cwd, branches, depth
            )  # a cd in a nested shell stays there
            if reason:
                return reason
            continue
        seg = strip_wrappers(seg)
        if not seg:
            continue
        name = os.path.basename(seg[0])
        if name == "cd":
            cwd = resolve_path(seg[1], cwd) if len(seg) > 1 else os.path.expanduser("~")
            continue
        script = None
        if name == "eval":
            script = " ".join(seg[1:])
        elif name in SHELLS:
            script = shell_script(seg[1:])
        if script:
            reason = analyze(script, cwd, branches, depth + 1)
        else:
            reason = push_denial(seg, cwd, branches)
        if reason:
            return reason
    return None


def emit(decision, reason):
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": decision,
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


def main(raw):
    data = json.loads(raw)
    if data.get("tool_name") != "Bash":
        return
    command = (data.get("tool_input") or {}).get("command") or ""
    if "git" not in command or "push" not in command:
        return
    reason = analyze(command, data.get("cwd") or ".", {})
    if reason:
        emit("deny", reason)


if __name__ == "__main__":
    raw = ""
    try:
        raw = sys.stdin.read()
        main(raw)
    except Exception:
        # The command could not be judged: stop only what plainly reads as a push to
        # main. In the raw JSON a new line is a backslash and an n.
        if re.search(r"(\b|\\n)git\s+push\b[^\n\\;|&]*\b(main|master)\b", raw):
            emit("deny", DENY_CRASHED)

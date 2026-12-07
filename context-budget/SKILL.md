---
name: context-budget
description: Keeps an agent's context window lean and its token use low so long sessions stay accurate and don't hit usage limits. Covers reading less (search before reading, line ranges, capped command output), delegating wide searches to sub-agents, keeping always-loaded files small, checkpointing decisions to files before compacting or clearing, and protecting the prompt cache. Includes the context commands for Claude Code, Codex and Antigravity. Use in long sessions, large repos, when nearing a usage or rate limit, when answers get slower or start forgetting earlier facts, or when the user says "save tokens", "context is full" or "we keep hitting the limit".
---

# Context budget

Usage limits are mostly spent on input, not answers: whole files read for one function, logs pasted in full, the same file read three times, tool output nobody needed. A full context also costs quality, because earlier facts get compressed or lost. Treat the context window as a budget: everything that enters it should earn its place.

## 1. Read less

- **Search before reading.** `rg -n "<symbol>"` or `rg -l` first, then read only the lines around the hit. Read a whole file only when you need its structure.
- **Never re-read what you just wrote or read.** Your edit tool already confirmed the change. Re-read only if something else may have changed the file.
- **Cap every command's output.** Use `--stat`, `-q`, `| head -50`, `| tail -30` on failing logs, `wc -l` before printing, and counts instead of lists. Ask for the failing test's output, not the whole suite's.
- **Skip what is never worth reading:** lockfiles, minified or generated files, build output, vendored code, large data files. Sample a few rows of a dataset instead.
- **Prefer exact tools to summaries.** LSP "find references" or `grep` give the answer in a few lines; a generated codebase summary costs thousands of tokens and can be wrong.

## 2. Delegate wide work

When answering needs many files (a codebase-wide search, a survey of call sites, reading long logs), hand it to a sub-agent. It works in its own context and returns only its conclusion. Ask it for a short, specific answer with `file:line` references. Don't delegate a lookup you can do in one or two tool calls: the briefing costs more than it saves.

## 3. Keep always-loaded files small

Project instruction files (CLAUDE.md, AGENTS.md, rules) load into every session. Keep each one short (well under ~200 lines). Put workflow detail in skills, which load only when used, and point to docs instead of copying them. A skill's SKILL.md stays short; long reference material goes in separate files it links to.

## 4. Checkpoint, then compact or clear

Before the context fills, and before switching to an unrelated task:

1. **Write state to files, not to the conversation:** decisions to `DECISIONS.md`, flow changes to `FLOW.md`, and open threads to a short handoff note (goal, done, next step, files, open questions). A new session should be able to continue from these files alone.
2. **Compact with a focus** when continuing the same task (`/compact keep the failing auth test and the fix plan`).
3. **Clear** when starting an unrelated task. Old context from a different task only adds noise.
4. **One task per session** where possible. Resume from the notes, not by replaying old transcripts.

## 5. Protect the prompt cache

Repeated context is cheaper while the start of the conversation stays the same. Avoid changing it mid-task: switching models, connecting or removing tool servers, or changing reasoning effort usually forces the whole context to be processed again at full price. Make those changes between tasks, right after a clear.

## 6. Write less, too

Show diffs, not whole files. Don't restate the question or repeat earlier answers. Never shorten code, exact errors, commands, numbers or safety warnings to save tokens.

## Tool commands (checked against official docs, December 2026)

| Need | Claude Code | Codex CLI | Antigravity |
|---|---|---|---|
| See context usage | `/context` | `/status` | `/context` |
| See token use and limits | `/usage` (also `/cost`, `/stats`) | `/usage` | not documented |
| Summarize to free space | `/compact [focus]` | `/compact` | `/compact [focus]` |
| Fresh conversation | `/clear` (also `/new`) | `/new` or `/clear` | not documented |
| Auto-compaction | on; tune with `/autocompact` | not documented | on; no setting documented |

Claude Code notes: skill bodies load only when invoked, and SKILL.md should stay under about 500 lines. Tool-server (MCP) tools are deferred by default, and a single tool result is capped at about 25,000 tokens (`MAX_MCP_OUTPUT_TOKENS`). Editing CLAUDE.md mid-session keeps the cache but takes effect only after `/clear` or `/compact`. These details change between releases: check `/help` or the docs when a command doesn't behave as described here.

## Rules

- Never trade correctness for tokens. If you need a file to be sure, read it.
- Say so when context is the problem ("context is near full; checkpointing to the handoff note, then compacting") rather than silently degrading.

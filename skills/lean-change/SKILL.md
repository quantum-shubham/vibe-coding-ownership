---
name: lean-change
description: Keeps every code change to the smallest complete version that fully solves the task. Maps what the change must reach (callers, tests, config, exports), then works down a reuse ladder (is it needed, does the codebase already have it, does the standard library or an installed dependency cover it) before writing anything new, and never cuts validation, security, data safety or accessibility. Use before and while writing, fixing or refactoring code, and when the user says "keep it small", "minimal change", "no over-engineering" or "don't add what I didn't ask for".
---

# Lean change

Every line an agent adds is a line a human must read, own and maintain. Most AI-written bloat is not wrong code: it is right code nobody needed, such as options for imagined users, wrappers around one call, or a fresh helper next to an existing one. The fix is to decide what the change must reach before writing, then add as little as finishes the job.

Lean means least new code, never an unfinished change. A change that skips a caller it breaks is not lean, it is broken.

## 1. Map the reach (before writing)

List every place the change must touch: the code itself, its callers (`grep`/LSP references), tests and fixtures, config and env, exports and public APIs, docs that describe it. Then ask what it could break for users: data it could lose or expose, callers that stop working, behaviour someone relies on. That list is the scope. Anything outside it is not.

## 2. Climb the reuse ladder

Stop at the first rung that fully works:

1. **Not needed.** Is this part required for the task as asked? Leave out unrequested options, flags, layers and "for later" code. Name what you left out in one line.
2. **Already here.** A helper, component, service or pattern in this codebase. Use it the way its neighbours do.
3. **Standard library or platform.** Prefer it, unless the project has its own wrapper. The project's own component beats a native one.
4. **Installed dependency.** Use what the project already ships. Never add a dependency for a few lines.
5. **New code.** The minimum that works, in the structure and style the codebase already uses.

## 3. Rules while writing

- Keep values in the shape the platform gives them. No conversions, wrappers or abstractions the task doesn't need.
- Bug fix: find every caller of the function you touch, then fix the root cause once in the shared code, not at each call site.
- Code you move or merge keeps its error handling and validation.
- Between two options of the same size, pick the one that is correct on edge cases.
- New non-trivial logic (a branch, a loop, a parser, money, security, a new script) gets one small test or assert-based self-check. Trivial changes need none.
- A shortcut with a known limit gets a comment: `limit: <what breaks>, <when to upgrade>`.
- Comment the "why" the code can't show, in one line. Never narrate the "what".
- Deleting beats adding. If the change makes something dead, remove it.

## 4. Never cut

Validation at trust boundaries, error handling that prevents data loss, security checks, accessibility, calibration that real hardware needs, and anything the user explicitly asked for.

## Output

End the reply with at most two lines:

```
Skipped: <what you deliberately left out, or "nothing">
Risk: <anything not checked that the user must know, or "none known">
```

# Skill routing (load on demand)

Open this file only when a specialist could help. Load one or two rows and say which skill and why in one line. If `ROUTING.local.md` exists next to this file, it lists the skills actually installed on this machine: use it instead.

The authority order in SKILL.md §1 applies to every row: other skills give checklists and facts, never scope or requirements. "Optional" skills are other people's projects. Use them only if they are installed, and never install one without the user's OK.

## This pack

| Task | Use |
|---|---|
| Any code change, before and while writing | `lean-change` |
| Before saying "done" on your own change | `self-review` |
| Long session, big repo, nearing a usage limit, or a slow, bloated context | `context-budget` |
| Map a whole system or repo as one Excalidraw diagram | `master-architecture` |
| Design or review for scale, load, slowness, duplicates or outages | `system-design-ladder` |

## Clarify and plan

| Task | Optional skill (if installed) | Notes |
|---|---|---|
| Vague idea, big plan, open decision | A one-question-at-a-time interview skill (`grilling`) | Settled answers go into the spec and DECISIONS.md |
| New feature needing a design | A brainstorming skill (`superpowers:brainstorming`) | Feeds the spec. The human writes the gate |
| Spec → steps | A plan-writing skill (`superpowers:writing-plans`) | Plans contain no commit steps (Hard Rules) |

## Understand code

| Task | Use | Notes |
|---|---|---|
| Who calls this, what breaks if it changes | LSP "find references", then `grep`/`rg` | Exact. Prefer this to any generated summary |
| Unfamiliar area of a big repo | A sub-agent search (`context-budget`), or a code-graph tool (`graphify`) if present | Generated graphs miss some imports: confirm with grep |
| Diagram of the whole system | `master-architecture` | Facts from code only; date the map |

## Review (reviewers read the uncommitted workspace)

| Step | Use | Notes |
|---|---|---|
| 1, always | `self-review` | Each finding needs a concrete failing case |
| 2, non-trivial diffs | An independent reviewer: Claude Code `/code-review`, or a review skill/agent in a fresh context | Give it the diff, not your conclusions |
| 3, security-sensitive | A security review skill (`security-audit`) | It decides what is a finding |

## Debug and test

| Task | Use | Notes |
|---|---|---|
| Bug, failing test, odd behaviour | A debugging-discipline skill (`superpowers:systematic-debugging`) | Root cause before any fix; stop after 3 failed fixes and report |
| New logic | One failing test first (`lean-change` rule; `superpowers:test-driven-development` if present) | No tautological tests |
| About to say done | `self-review` step "Proof" | Show the command and its output |

## Do not route

- Reviewers that only read committed ranges (`main...HEAD`): they miss the uncommitted work this workflow produces.
- Skills that commit, push, install, upload or write to shared data as a built-in step, unless the user asked for exactly that.
- Generated docs or graphs as truth: they point you to code; the code decides.

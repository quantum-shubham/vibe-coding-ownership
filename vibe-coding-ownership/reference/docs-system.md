# The docs system

How the living docs work: what to keep, in what format, and how to keep them true. SKILL.md links here; read the section you need, not the whole file.

## Setting up docs

- **New project:** offer to scaffold only the docs the project needs, from [templates/](../templates/). The minimum is README index, `DECISIONS.md` and `FLOW.md`. Add `LIVE_STATE.md` when behaviour depends on flags, env vars or config overrides. Add the other templates only when they would change implementation. Fill placeholders with the user's real decisions, put unknowns under "Open Questions", and never invent requirements to fill a template.
- **Existing project with docs:** read the relevant ones. Offer to add `DECISIONS.md` and `FLOW.md` if missing. Don't mass-generate the other templates.
- **Small or throwaway task, or the user declines:** proceed, but still follow "How the agent treats docs" below and log real decisions.

## Project structure

```
README.md                 # what it is, how to run it, index of current docs
docs/
├── DECISIONS.md          # Required – the "why", with status per decision
├── FLOW.md               # Required – current execution path, by function name
├── LIVE_STATE.md         # Recommended when flags/env/config change behaviour
├── specs/                # Specs for risky changes, each ending with "As built"
├── incidents/            # Short post-incident notes (what, impact, cause, fix, follow-up tickets)
├── RUNBOOK.md            # Recommended for anything run in production
├── archive/              # Superseded docs, each with a dated "superseded by" banner
└── PRD / ARCHITECTURE / DATABASE / SECURITY / CODE_STYLE / TESTING / DESIGN_SYSTEM / AGENTS / API / UX_FLOWS
                          # Only the ones this project needs
```

A root-level `CLAUDE.md` / `AGENTS.md` (or the coding tool's rules file) must point to the README index. It must also say: "Code wins over docs; flag any doc that disagrees with the code."

## Required living documents

### DECISIONS.md (Mandatory)

Only **real decisions** get an entry: a choice between options that affects behaviour, data, cost or risk. Routine edits do not. This is a decision log, not a diary.

```markdown
## D-NNN [YYYY-MM-DD] – Short Title
- **Status**: live | dormant (built, switched off) | reversed by D-MMM | superseded by D-MMM
- **Problem / trigger**: what went wrong or what is needed, with a real example (id, input, error, metric)
- **Options considered**: including "do nothing"
- **Chosen and why**:
- **Evidence**: what was measured before / after, on what data, and its size; say if labels or checks were AI-generated
- **Trade-offs accepted**:
- **Switch / rollback**: flag, env var or revert step (or "none — irreversible")
- **Pass/fail gate**: what had to hold to ship, and whether it held
- **Where in code**: file + function names (not line numbers)
```

Rules:
- Never delete or rewrite old entries. When a decision is reversed, **append** a new entry and change the old entry's Status line to `reversed by D-MMM`. Reversals are the facts most often lost.
- Code that implements a non-obvious decision gets a one-line comment naming the decision (`# D-014: guard merges only; assign guard lost recall`), so the reason appears in the diff a reviewer reads.

### FLOW.md (Mandatory)

How execution actually travels through the codebase:
- the entry points (including cron / schedulers / triggers, with their real cadence)
- the main call chains, in order
- which modules call which
- what was modified in the current session

Rules:
- Name **functions and files, never line numbers**. Line numbers rot within weeks.
- Header: `Verified against code: YYYY-MM-DD (commit abc123)`. Update it in the same change that alters control flow, routing, middleware, scheduling or module boundaries.
- Describe each behaviour (for example a validation chain or gate order) in **one** canonical place, preferably a docstring next to the code. Other docs link to it instead of restating it. Six copies means six places to forget.

### LIVE_STATE.md (Recommended)

A table of every behaviour switch: flag or env var, code default, production value, since when, and decision id. This answers "what is production doing right now?", which code defaults alone cannot when env overrides exist. Generate it from config or startup logs where possible rather than writing it by hand.

Starter files: [templates/DECISIONS.md](../templates/DECISIONS.md), [templates/FLOW.md](../templates/FLOW.md), [templates/LIVE_STATE.md](../templates/LIVE_STATE.md), [templates/SPEC.md](../templates/SPEC.md).

## Spec before build, "as built" after

For a risky or non-trivial change, write a short spec ([templates/SPEC.md](../templates/SPEC.md)) **before** the agent builds. The human writes or edits it:
- the problem, with real failing examples
- the pass/fail gate, chosen **before** seeing results, including what must not get worse
- scope and non-goals
- the rollback switch

After building, append an **"As built"** section covering:
- what differs from the plan
- measured results against the gate
- whether it shipped live, dormant, or not at all

If the gate failed, ship it switched off (or don't ship it) and record that. Written gates are what stop "looks better" changes from shipping blind.

## Optional templates

Use only when the project needs them, and read a template only when creating or reviewing that document.

| File | Template | Purpose |
|---|---|---|
| PRD.md | [templates/PRD.md](../templates/PRD.md) | Problem, users, stories, features, MVP scope, non-goals, Definition of Done |
| DESIGN_SYSTEM.md | [templates/DESIGN_SYSTEM.md](../templates/DESIGN_SYSTEM.md) | Colors, typography, spacing, components, states, responsive, accessibility |
| ARCHITECTURE.md | [templates/ARCHITECTURE.md](../templates/ARCHITECTURE.md) | Pattern, stack, components, data flow, dependency rules, failure scenarios |
| DATABASE.md | [templates/DATABASE.md](../templates/DATABASE.md) | Engine, naming, tables, relations, constraints, indexes, migrations (prefer generating from the live schema / migrations) |
| SECURITY.md | [templates/SECURITY.md](../templates/SECURITY.md) | Threat model, authn/authz, secrets, API, data protection, logging, uploads, checklist |
| CODE_STYLE.md | [templates/CODE_STYLE.md](../templates/CODE_STYLE.md) | Naming, structure, error handling, comments, formatting, do/don't |
| TESTING.md | [templates/TESTING.md](../templates/TESTING.md) | Test types, tools, critical flows, coverage, commands, Definition of Done |
| AGENTS.md | [templates/AGENTS.md](../templates/AGENTS.md) | Operational instructions for the coding agent |

## How the agent treats docs

- Read the index and relevant docs before coding, and **verify any doc claim the change depends on against the code**. If a doc is wrong, say so. Then fix it if it is in scope, or flag it in the summary.
- Treat AI-written docs like AI-written code: **check every factual claim against the code before handing the change to the human to commit**. Never state infrastructure facts that weren't verified (indexes, schedules, locks, versions, limits).
- Prefer docs **generated from the system** (schema from migrations or the DB, flags from config, endpoints from routes) over prose about it.
- Update DECISIONS.md and FLOW.md on non-trivial edits, in the same diff. Append reversals; don't edit history away.
- Don't create walkthroughs, decks, speaker notes or long "explain the system" documents as maintained docs. If the human wants one for learning or a talk, put it outside the repo, or in `docs/archive/` with a dated "point-in-time, not maintained" banner.
- Never treat "the AI wrote it and the tests pass" as sufficient ownership.
- After a substantial session, offer the quiz.

## Doc hygiene (keeps docs true)

- **Status header on every living doc:** `Status: current | draft | archived — superseded by <doc>` · `Owner: <name/role>` · `Verified against code: YYYY-MM-DD`. Status lines are only useful when they're kept true: update them when the state changes ("not implemented" → "built, dormant" → "live").
- **One index.** The README lists current docs. Everything superseded moves to `docs/archive/` with a dated banner. Never point readers to a stale doc as "current".
- **Cite function names, not line numbers**, in any doc meant to last. Line numbers are fine in dated one-off investigations, pinned to a commit.
- **One description per behaviour**; others link to it.
- **Hand-offs to other teams/repos** (API consumers, upstream services) live in that team's repo or tracker. Keep only a one-line link here, since their completion can't be known from this repo.
- **Follow-ups become tickets**, not prose lists. Incident and plan docs link the ticket.
- **Copy-paste content must work.** SQL, commands and query strings in docs are run or validated before the change is handed over.
- **Eval and prompt changes:** version prompts in the repo with a header (parent version, change, metric before/after, eval-set size), and make it possible to tell which version is live. Report human-labelled and AI-labelled results separately. Keep generated reports out of git.
- **No secrets, personal names, client data or internal hosts** in docs that could be shared. Use placeholders.
- **Suggest small commits with specific messages** for docs too, so history explains why a doc changed. The human makes the commit.
- **Monthly ~15-minute sweep:** archive docs not verified in about 90 days, mark reversed decisions, fix status lines that lie.


## Keep the system lightweight

- **Few, true docs beat many, stale ones.** A small set an agent can read in full is worth more than a large set it samples at random.
- Document decisions that actually affect implementation, and tie every requirement to a verifiable outcome.
- Expect about 10–15 minutes of doc work per meaningful change. If it is taking much longer, the docs are too many or too descriptive.

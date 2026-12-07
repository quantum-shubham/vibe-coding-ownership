# AI Coding Agent Instructions

## Project Context
Project: [Name]
Purpose: 
Primary Users: 

## Source of Truth
- Start from the README index, then DECISIONS.md (live entries), LIVE_STATE.md and FLOW.md.
- **Code wins over docs.** Before relying on a doc claim, check it in the code. A doc with no recent "Verified against code" date is unverified.
- If a doc disagrees with the code, say so. Fix the doc if it is in scope, otherwise flag it.
- Do not override a recorded decision (DECISIONS.md, status `live`) without naming it and asking first.

## General Rules
- Understand existing code before modifying it
- Reuse existing components and utilities
- Follow Design System, Architecture, Database, Security, and Code Style
- Do not invent business requirements
- Do not expose secrets
- Avoid unnecessary dependencies and unrelated changes

## Planning (non-trivial tasks)
1. Inspect relevant documentation
2. Inspect relevant code
3. Identify affected files, dependencies, DB/API changes, tests required
4. Create a concise implementation plan
5. For risky changes (behaviour, thresholds, migrations, anything hard to undo): write docs/specs/<name>.md with a pass/fail gate and a rollback, chosen before building
6. Flag any conflicts

## Implementation
- Make focused changes
- Preserve existing behavior
- Avoid unnecessary rewrites
- Keep code maintainable

## Validation
After implementation:
1. Run tests, lint, type-check, build
2. Review changed files for unintended edits
3. In the same change: update DECISIONS.md (real decisions only; append reversals), FLOW.md, LIVE_STATE.md if switches changed, and the spec's "As built"
4. Offer a short quiz on the key changes (answered without the docs open)

## Documentation
- Update docs whenever product behavior, architecture, schema, API, security rules, or conventions change, in the same diff as the code.
- Cite function and file names, not line numbers. Describe each behaviour in one place and link to it elsewhere.
- Verify every factual claim in a doc you write (indexes, schedules, locks, versions) against the code. Run or validate any SQL or commands in it.
- Do not create walkthroughs, decks or long "explain the system" docs as maintained docs.
- Keep secrets, personal names and client data out of docs.

## Conflict Handling
If requirements conflict: do not guess. Identify the conflict and ask for clarification.

## Completion Criteria
A task is complete only when:
- Requirements are satisfied
- Tests + build pass
- Security checklist items are met
- DECISIONS.md and FLOW.md are updated (and LIVE_STATE.md / spec "As built" where relevant)
- Docs touched by the change are true against the code
- No unintended files changed
- Human has demonstrated understanding (quiz) or explicitly waived it for a trivial change

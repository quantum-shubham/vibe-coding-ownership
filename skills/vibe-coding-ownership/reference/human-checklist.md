# Human Checklist

## Before implementation
- [ ] Problem and target user are clear
- [ ] MVP and non-goals written
- [ ] Critical flows include loading / empty / success / error states
- [ ] Architecture, data model, and API decisions agree
- [ ] Security and ownership rules are explicit
- [ ] Agent instructions point to the README index and say "code wins over docs"
- [ ] For a risky change: I wrote or edited the spec, including the pass/fail gate and rollback, before the agent builds

## During implementation
- Build one coherent feature at a time
- Give the agent file references and acceptance criteria
- Resolve meaningful conflicts instead of letting the agent invent requirements
- Keep secrets out of prompts, repos, and logs

## Before accepting major changes
- [ ] DECISIONS.md has an entry with status, evidence and rollback (reversals appended, not edited away)
- [ ] FLOW.md reflects current entry points and recent modifications, by function name, with a fresh "verified" date
- [ ] LIVE_STATE.md updated if any flag/env/config changed
- [ ] Spec "As built" compares results to the gate; failed gate = shipped off or not shipped
- [ ] I read the doc changes alongside the code diff, and they match
- [ ] Without the docs open, I can say what changed, why, and how I'd know it broke
- [ ] I passed the AI's quiz (or explicitly waived it for a small change)

## Monthly (~15 min)
- [ ] Docs not verified in ~90 days are re-checked or archived
- [ ] Reversed decisions are marked reversed
- [ ] No status line claims something that is no longer true

## Before delivery
- [ ] Tests, lint, type-check, and build completed
- [ ] Critical user journeys verified
- [ ] Permissions, invalid inputs, and failures checked
- [ ] Changed files reviewed for unintended edits
- [ ] Docs reflect the implemented behavior
- [ ] Remaining limitations recorded

# Practical Workflow Prompts

## Turn idea into documentation
```
Read the existing repository and relevant docs.
My idea: [idea]. Users: [users]. Constraints: [constraints].
Draft a PRD with MVP scope, non-goals, user stories, acceptance criteria, and edge cases.
Mark assumptions and unresolved decisions explicitly.
Do not choose a new stack or implement code yet.
```

## Spec a risky change (before building)
```
Problem: [what is wrong], real examples: [ids/inputs/errors].
Read DECISIONS.md, LIVE_STATE.md and the relevant code first; name any live decision this touches.
Draft docs/specs/[name].md from the SPEC template: options (incl. do nothing),
a pass/fail gate decided now (must improve / must not regress / measured with), scope, rollback.
Do not implement yet. I will edit and approve the gate.
```

## Implement one feature
```
Implement [feature] using the relevant docs in /docs.
Inspect existing code first. Identify affected files and a concise plan.
Reuse current patterns. Respect scope, permissions, and SECURITY.md.
Verify acceptance criteria, run applicable checks, update DECISIONS.md + FLOW.md.
Report what changed, what you tested, and any unresolved limitations.
```

## Fix a bug
```
Observed: [what happens]. Expected: [what should happen]. Steps: [steps].
Inspect the affected flow, find root cause, make a focused fix.
Verify the reproduction no longer fails and check adjacent behavior.
Do not rewrite unrelated features. Update FLOW.md if control flow changed.
```

## Review before release
```
Review the changed files against PRD, Architecture, API contracts, and SECURITY.md.
Check permissions, validation, failure states, and migrations.
Report concrete findings with impact and file locations.
Separate verified issues from questions.
```

## Audit existing docs
```
Read-only. List every doc with: purpose, trigger, date, status claim.
Check each doc's concrete claims against the code (cite file + function).
Classify: decision record / living description / one-off / hand-off / generated output.
Report: claims that are false today, stale status lines, reversed decisions not marked,
duplicate descriptions of the same behaviour, broken copy-paste content, secrets or personal data.
Recommend keep / fix / merge / archive / move / delete per doc. Change nothing.
```

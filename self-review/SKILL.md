---
name: self-review
description: The agent's own check of its uncommitted work before it says "done", "fixed" or "ready". Collects the full workspace change (diff against HEAD plus untracked files), then checks scope, size, correctness on callers and edge cases, and safety, proves the result by running the project's real checks, and reports only what was actually run. Use at the end of any non-trivial code change, before handing work to a human to commit, or when the user says "check your work", "review what you changed" or "are you sure it works".
---

# Self review

Agents most often fail at the last step: they stop when the code looks right, not when it is shown to work. They also review the wrong thing. In a workflow where the human commits, nearly all of the agent's work is uncommitted, so any review of `main...HEAD` sees nothing. This skill reviews exactly what will be handed over, and keeps only findings that come with a concrete failing case.

**Not for:** reviewing someone else's branch or pull request. Use a full multi-lens review for that.

## 1. Collect the whole change

```bash
git status --short                         # everything touched, including untracked
git diff HEAD --stat                       # size of the change
git diff HEAD                              # staged and unstaged together
git ls-files --others --exclude-standard   # new files: read each one in full
```

Not a git repo? List every file you created or edited this session from your own record, and read each one.

## 2. Four passes over the diff

| Pass | Ask | Typical catch |
|---|---|---|
| Scope | Does every hunk trace back to the task? | Drive-by reformatting, stray debug prints, a scratch file left in the repo, an edited lockfile |
| Size | Could any part be deleted and the task still be done? (`lean-change` ladder) | An unused parameter, a one-call wrapper, a helper that duplicates an existing one, dead branches |
| Correctness | For each changed function: who calls it (`grep`/LSP), and what happens with empty, null, huge, duplicate, concurrent or failing input? | A changed signature with an old caller, an unhandled error path, an off-by-one |
| Safety | Secrets, input reaching a shell, SQL, path or prompt, destructive data operations, migrations, auth checks | A key in a test fixture, a missing permission check, a migration that locks a big table |

Keep a finding only if you can name the input or state that makes it fail. "Might be an issue" without a failing case is dropped, not reported.

## 3. Fix, then prove

- In implementation mode, fix your own confirmed findings now. Each fix goes back through the passes.
- Run the checks the project already has for what changed: tests, lint, type-check, build. Find them in the manifest, Makefile or CI config. Don't invent new ones.
- New non-trivial logic without any test gets one small test.
- A check you could not run is reported as not run, with the reason. It is never reported as passing.

## Output

```
Self review: <N> files, +<added>/-<removed>
Fixed: <finding → fix>, or "nothing found"
Ran: <command> → <result>   (one line per check)
Not run: <check and why>, or "none"
Open risk: <anything the human should look at>, or "none"
```

## Rules

- Read the full diff, not a summary of it. Read new files in full.
- Never stage, commit or push as part of the review.
- If the diff is large (roughly 500+ changed lines, or many files), say so and recommend an independent second review in a fresh context.

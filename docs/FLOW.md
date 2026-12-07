# Flow

Status: current · Owner: quantum-shubham · Verified against code: 2026-12-07

## How a coding task moves through the skills

1. The agent sees the skill descriptions at session start. A coding task loads `skills/vibe-coding-ownership/SKILL.md`.
2. **§3 Classify:** investigation, review, planning or implementation. Investigation and review change no files.
3. **§4 Start:** read the project's README index, DECISIONS, LIVE_STATE and FLOW. Gather context the `context-budget` way. Open `reference/ROUTING.md` (or `ROUTING.local.md`) only when a specialist could help.
4. **Implementation:** `lean-change` sets scope (reach map, then reuse ladder).
5. **§5 Verify:** `self-review` (whole uncommitted diff, four passes, run the real checks), then an independent review for non-trivial changes.
6. **§6 Docs** in the same change, **§7 Report** only what actually ran, **§8 Quiz** for major changes.
7. Hand over: changed files plus a suggested commit message. The human commits.

## master-architecture

`spec.json` (facts) → `scripts/build.py` `build()` → for each section: `place()` lays out rows of blocks (`card`, `note`, `code`, `table`, `group`), then `arrow()` joins blocks by id → `.excalidraw` JSON. `__main__` checks that element ids are unique; `build()` fails if an arrow names an unknown id.

## Repo tooling

- `install.sh`: links each `skills/<name>/` into the tools' skills folders (`--remove` undoes it).
- `scripts/check.py`: frontmatter, plugin manifests, links, example build, private-word scan. Run it, plus `claude plugin validate . --strict`, before every push.

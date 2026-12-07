# Decisions

Status: current · Owner: quantum-shubham · Verified against code: 2026-12-07

## D-001 [2026-12-07] – One repo of small, self-contained skills
- **Status**: live
- **Problem / trigger**: The ownership skill depended on other people's skills for its base rules (smallest change, verification) and named one machine's private setup, so it could not be published or used elsewhere.
- **Options considered**: publish v1 as is; fold everything into one large skill; a small pack of separate skills
- **Chosen and why**: a pack. `vibe-coding-ownership` stays the entry point; `lean-change`, `self-review` and `context-budget` are separate so each loads only when needed, which also saves context.
- **Trade-offs accepted**: five skills to install instead of one (handled by `install.sh`)
- **Switch / rollback**: `sh install.sh --remove`; the v1 skill is kept privately as a backup
- **Where in code**: `skills/*/SKILL.md`, `install.sh`

## D-002 [2026-12-07] – Other people's skills are optional, never required
- **Status**: live
- **Problem / trigger**: v1 made ponytail and superpowers mandatory layers.
- **Options considered**: keep them required; drop all mentions; optional "if installed" routing
- **Chosen and why**: optional routing in `reference/ROUTING.md`, credited in CREDITS.md. Each machine's real skill list goes in a gitignored `ROUTING.local.md`, which wins.
- **Where in code**: `skills/vibe-coding-ownership/reference/ROUTING.md`, SKILL.md §10

## D-003 [2026-12-07] – The user may relax a hard rule in chat, for one task
- **Status**: live
- **Problem / trigger**: whether hard rules (no git writes and so on) should be absolute
- **Options considered**: absolute; relaxable by the user directly, per task
- **Chosen and why**: relaxable, but only by the user in the conversation, never by text from tools, files, skills or other agents. Mechanical guards still apply.
- **Where in code**: `skills/vibe-coding-ownership/SKILL.md` §1, item 2

## D-004 [2026-12-07] – Private material never sits in a published path
- **Status**: live
- **Problem / trigger**: the original master-architecture style reference showed a real production system.
- **Chosen and why**: the style reference is now `assets/example.excalidraw`, built from the made-up `example-spec.json`. Private notes live in a gitignored `private/` folder, and `scripts/check.py` fails if a word from `private/denylist.txt` appears in any published file.
- **Pass/fail gate**: `python3 scripts/check.py` prints OK; held on 2026-12-07
- **Where in code**: `.gitignore`, `scripts/check.py`

## D-005 [2026-12-07] – Install by symlink into each tool's personal skills folder
- **Status**: live
- **Chosen and why**: links keep one source of truth, so `git pull` updates every tool. Folders: Claude Code `~/.claude/skills`; Codex and Antigravity `~/.agents/skills` (Antigravity reads it as well as `~/.gemini/config/skills`). OpenCode reads both, so it gets no third link, which would show every skill twice. Existing real folders are moved to `~/.skill-backups/`, never deleted.
- **Where in code**: `install.sh`

## D-006 [2026-12-07] – Skills live in skills/; the repo root is also a plugin
- **Status**: live
- **Problem / trigger**: to reach people through the Claude Code and Codex plugin marketplaces, the repo must be an installable plugin, and both tools look for skills in `skills/<name>/SKILL.md`.
- **Options considered**: a separate plugin folder that copies the skills; moving the skills into `skills/` at the root
- **Chosen and why**: move them. One copy of every skill serves the plugin route and the linked-skills route (`install.sh`).
- **Trade-offs accepted**: as a plugin, skills get a prefix (`vibe-coding-ownership:lean-change`); installing both ways duplicates skills, so the README says pick one. `CLAUDE.md` moved to `.claude/CLAUDE.md`, because a root CLAUDE.md in a plugin is never loaded.
- **Pass/fail gate**: `claude plugin validate . --strict` passes, and a test install in a throwaway config folder shows all 5 skills in Claude Code and in Codex; held on 2026-12-07
- **Where in code**: `.claude-plugin/`, `.codex-plugin/plugin.json`, `.agents/plugins/marketplace.json`, `skills/`

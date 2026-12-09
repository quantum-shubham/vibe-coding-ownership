# Vibe Coding Ownership

Skills that make AI coding agents change less, prove more, and leave the human owning every change. Plain Markdown skills in the open [Agent Skills](https://agentskills.io) format, for Claude Code, Codex, Antigravity and OpenCode.

AI agents write code fast, but the code often comes back bigger than needed, "done" without being checked, and understood by nobody. This pack adds the missing discipline as a few short skills that load only when needed. Installed, the whole pack adds about 1,460 tokens to a session (measured with `claude plugin details`, December 2026); each skill's full text loads only when it is used.

## Skills

| Skill | What it does | Use it when |
|---|---|---|
| [`vibe-coding-ownership`](skills/vibe-coding-ownership/SKILL.md) | The master workflow: authority order, hard rules (no git writes, no production data, no surprise installs), task modes, living docs (DECISIONS / FLOW / LIVE_STATE), specs with pass/fail gates, verification and a pre-acceptance quiz | Any coding task |
| [`lean-change`](skills/lean-change/SKILL.md) | The smallest complete change: map what the change must reach, then reuse before writing | Before and while writing code |
| [`self-review`](skills/self-review/SKILL.md) | The agent checks its own uncommitted diff for scope, size, correctness and safety, then proves it by running the real checks | Before saying "done" |
| [`context-budget`](skills/context-budget/SKILL.md) | Keeps the context window lean and token use low: read less, delegate wide searches, checkpoint to files, protect the prompt cache | Long sessions, big repos, near usage limits |
| [`master-architecture`](skills/master-architecture/SKILL.md) | Draws a whole system as one readable Excalidraw map from a JSON list of facts | "Draw our architecture", onboarding maps |
| [`system-design-ladder`](skills/system-design-ladder/SKILL.md) | Adds each piece of a system (load balancer, cache, replicas, shards, queue, rate limit, circuit breaker…) only when a measured problem calls for it, and reviews a codebase for the failures each one prevents | "Will this scale", designing for more users, slowness, duplicates or outages under load |

## How they fit

```
task ─► vibe-coding-ownership: pick the mode, read the docs
          ├─ investigation / review ─► findings, no files changed
          └─ implementation
               ├─ lean-change     smallest complete change
               ├─ self-review     check and prove your own diff
               ├─ docs            DECISIONS / FLOW / LIVE_STATE in the same change
               └─ hand over       changed files + suggested commit message; the human commits
context-budget runs alongside the whole session
```

## Install

Pick **one** way. Using both gives you every skill twice.

### As a plugin (Claude Code, Codex)

**Claude Code** (2.1.275 or later):

```
/plugin install vibe-coding-ownership --marketplace quantum-shubham/vibe-coding-ownership
```

On older versions: `/plugin marketplace add quantum-shubham/vibe-coding-ownership`, then `/plugin install vibe-coding-ownership@vibe-coding-ownership`. Update later with `/plugin marketplace update vibe-coding-ownership`.

**Codex:**

```sh
codex plugin marketplace add quantum-shubham/vibe-coding-ownership
codex plugin add vibe-coding-ownership@vibe-coding-ownership
```

As a plugin, skills are named with the plugin prefix, for example `vibe-coding-ownership:lean-change`.

### As linked skills (all tools, including Antigravity and OpenCode)

```sh
git clone https://github.com/quantum-shubham/vibe-coding-ownership.git
cd vibe-coding-ownership
sh install.sh
```

`install.sh` links each skill into:

| Tool | Folder |
|---|---|
| Claude Code | `~/.claude/skills` |
| Codex, Antigravity | `~/.agents/skills` |
| OpenCode | reads both folders above, so it needs no link of its own |

The skills are links, not copies, so `git pull` updates every tool at once. A real folder with the same name is moved to `~/.skill-backups/`, never deleted. `sh install.sh --remove` removes only the links that point into this repo.

Start a new session afterwards so the tools pick the skills up. Call one by name (`/lean-change` in Claude Code and Antigravity, `$lean-change` in Codex), or just describe the task: each skill's description tells the agent when to load it.

## Make it yours

- **Your machine's skills:** create `skills/vibe-coding-ownership/reference/ROUTING.local.md` listing the skills you have installed. It wins over the public `ROUTING.md`, and it is gitignored.
- **Project docs:** templates for DECISIONS, FLOW, LIVE_STATE, SPEC and more are in [`skills/vibe-coding-ownership/templates/`](skills/vibe-coding-ownership/templates/).

## Check before publishing

```sh
python3 scripts/check.py
claude plugin validate . --strict
```

`check.py` covers:
- every skill's frontmatter and size
- that the Claude and Codex plugin manifests parse and agree on the name
- that every relative link resolves
- that `master-architecture` still builds its example
- that no published file contains a word from your private list, if you keep one in `private/denylist.txt` (gitignored)

## Docs

- [docs/DECISIONS.md](docs/DECISIONS.md): why the pack is built this way
- [docs/FLOW.md](docs/FLOW.md): how a task moves through the skills
- [CREDITS.md](CREDITS.md): ideas and formats this builds on

## Related

[agent-powerups](https://github.com/quantum-shubham/agent-powerups): 32 portable skills, 7 sub-agents and a working safety guard for the same four tools.

## License

[MIT](LICENSE)

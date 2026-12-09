# Credits

Every file in this repo is written for this project. No text or code is copied from another skill or repository. These are the ideas, formats and docs it builds on, with thanks.

## Ideas

| Idea | Where we use it | Thanks to |
|---|---|---|
| "Smallest complete change" as a standing rule for coding agents | `lean-change` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) |
| Decision records that are appended, never rewritten | `vibe-coding-ownership` (DECISIONS.md) | Michael Nygard, "Documenting Architecture Decisions" (2011) |
| Deep modules and keeping interfaces small | `lean-change` | John Ousterhout, *A Philosophy of Software Design* |
| Teaching system design as one problem, one box at a time, and the five starting questions (requirements, estimate, bottleneck, trade-off, monitoring) | `system-design-ladder` | Zachary Huang, ["Give Me 44 Minutes, I'll Make System Design Click Forever"](https://www.youtube.com/watch?v=AhPWujejHCs) (video) |
| The four golden signals; rough network round-trip times; exponential backoff with jitter | `system-design-ladder` | Google, *Site Reliability Engineering*; Peter Norvig, "Teach Yourself Programming in Ten Years" (timings table); the AWS Builders' Library on timeouts, retries and backoff with jitter |

## Formats and facts

| What | How we use it |
|---|---|
| [Agent Skills](https://agentskills.io) open format | The format of every `SKILL.md` |
| [Excalidraw](https://excalidraw.com) file format (MIT) | The output of `master-architecture/scripts/build.py` |
| Official docs for [Claude Code](https://code.claude.com/docs), [Codex CLI](https://github.com/openai/codex) and [Antigravity](https://antigravity.google) | The commands table in `context-budget`, checked December 2026 |

## Optional skills we route to

`vibe-coding-ownership/reference/ROUTING.md` names a few skills from other projects as optional extras, used only if you have installed them. They are not included here. Thanks to their authors: [mattpocock/skills](https://github.com/mattpocock/skills) (`grilling`), [obra/superpowers](https://github.com/obra/superpowers), [graphify](https://github.com/Graphify-Labs/graphify) and [cloudflare/security-audit-skill](https://github.com/cloudflare/security-audit-skill).

If your work influenced this project and is missing here, please open an issue.

# Agent instructions

- Start from [README.md](README.md); the docs index is there. Code wins over docs: flag any doc that disagrees with the code.
- Every skill is `skills/<name>/SKILL.md` in the Agent Skills format. The repo root is also a Claude Code and Codex plugin (`.claude-plugin/`, `.codex-plugin/`, `.agents/plugins/`); keep their names in step. Keep SKILL.md short; put detail in that skill's `reference/` files.
- Run `python3 scripts/check.py` and `claude plugin validate . --strict` after any change, and record real decisions in `docs/DECISIONS.md`.
- Never put anything from `private/` or a `*.local.md` file into a published file. Never commit or push; hand over to the human.

"""Check the skill pack before publishing. Stdlib only.

    python3 scripts/check.py

Checks every skills/<name>/SKILL.md (frontmatter, name, description length, size), the Claude
and Codex plugin manifests, every relative Markdown link, that master-architecture still builds
its example, and, if private/denylist.txt
exists (gitignored; one word per line), that no published file contains a private word.
"""
import json
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
errors = []


def published(path):
    rel = path.relative_to(ROOT).as_posix()  # mirror .gitignore: private/ and *.local.md never ship
    return not (rel.startswith(("private/", ".git/")) or rel.endswith(".local.md") or "__pycache__" in rel)


files = [p for p in ROOT.rglob("*") if p.is_file() and published(p) and p.name != ".DS_Store"]

# 1. skills: frontmatter and size (Agent Skills format: name <= 64 chars, description <= 1024)
skills = sorted(ROOT.glob("skills/*/SKILL.md"))
for s in skills:
    text = s.read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        errors.append(f"{s.parent.name}: SKILL.md has no frontmatter")
        continue
    meta = dict(re.findall(r"^(\w+): (.*)$", m.group(1), re.M))
    if meta.get("name") != s.parent.name or not re.fullmatch(r"[a-z0-9-]{1,64}", meta.get("name", "")):
        errors.append(f"{s.parent.name}: name must equal the folder name (lowercase, digits, hyphens)")
    if not 1 <= len(meta.get("description", "")) <= 1024:
        errors.append(f"{s.parent.name}: description must be 1-1024 characters ({len(meta.get('description', ''))})")
    if text.count("\n") > 500:
        errors.append(f"{s.parent.name}: SKILL.md is over 500 lines; move detail to reference files")

# 2. plugin manifests parse and agree on the plugin name
manifests = [".claude-plugin/marketplace.json", ".claude-plugin/plugin.json",
             ".codex-plugin/plugin.json", ".agents/plugins/marketplace.json"]
names = set()
for m in manifests:
    try:
        d = json.loads((ROOT / m).read_text(encoding="utf-8"))
        names.add(d["name"])
        names.update(p["name"] for p in d.get("plugins", []))
    except (OSError, ValueError, KeyError) as e:
        errors.append(f"{m}: {e}")
if len(names) > 1:
    errors.append(f"plugin manifests disagree on the name: {sorted(names)}")

# 3. relative links resolve
for md in (p for p in files if p.suffix == ".md"):
    for target in re.findall(r"\]\(([^)#\s]+)", md.read_text(encoding="utf-8")):
        if not re.match(r"[a-z]+:", target) and not (md.parent / target).exists():
            errors.append(f"{md.relative_to(ROOT)}: broken link {target}")

# 4. master-architecture builds its example, and a wrapped subtitle stays above the first row
build = ROOT / "skills/master-architecture/scripts/build.py"
spec = json.loads((ROOT / "skills/master-architecture/assets/example-spec.json").read_text())
spec["sections"][0]["subtitle"] = "word " * 900
with tempfile.TemporaryDirectory() as d:
    sp, op = pathlib.Path(d, "spec.json"), pathlib.Path(d, "out.excalidraw")
    sp.write_text(json.dumps(spec))
    run = subprocess.run([sys.executable, "-I", str(build), str(sp), str(op)], capture_output=True, text=True)
    if run.returncode:
        errors.append(f"master-architecture: build failed: {run.stderr.strip()[-300:]}")
    else:
        els = json.loads(op.read_text())["elements"]
        sub = next(e for e in els if e["type"] == "text" and e["text"].startswith("word"))
        first = min((e for e in els if e["type"] == "rectangle" and e["y"] > sub["y"]), key=lambda e: e["y"])
        if sub["y"] + sub["height"] > first["y"]:
            errors.append("master-architecture: a long section subtitle overlaps the first row")

# 5. no private words in anything that would be published
deny = ROOT / "private/denylist.txt"
if deny.exists():
    words = [w.strip().lower() for w in deny.read_text().splitlines() if w.strip() and not w.startswith("#")]
    for p in files:
        try:
            body = p.read_text(encoding="utf-8").lower()
        except UnicodeDecodeError:
            continue
        errors += [f"{p.relative_to(ROOT)}: contains private word '{w}'" for w in words if w in body]

print("\n".join(errors) or f"OK: {len(skills)} skills, {len(files)} published files checked"
      + ("" if deny.exists() else " (no private/denylist.txt, private-word scan skipped)"))
sys.exit(1 if errors else 0)

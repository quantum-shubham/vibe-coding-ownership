---
name: master-architecture
description: Draw a whole codebase or system as one big "master architecture" Excalidraw map in one house style - a title, a colour legend, a "How to read this" note, then numbered section bands top to bottom (big picture -> request path -> backend/jobs -> stages -> deep dives -> storage -> ops -> at-a-glance table), each with cards of real facts, "In plain words" sticky notes, code excerpts and labelled arrows. Use this whenever the user asks for the architecture, master diagram, system map, "the complete architecture", an overview/onboarding diagram of a repo or service, or to draw/redraw/update "our architecture" in excalidraw, even if they don't name the style. For a small single-concept diagram, a general diagram tool fits better.
---

# Master architecture map

`assets/example.excalidraw` (built from `assets/example-spec.json`) shows the house style on a small made-up system. Every map should look and read like it, scaled up to the real system (a full map usually has 8-10 sections). `scripts/build.py` produces that look from a JSON spec, so you write facts, not coordinates.

## Why this style works

It is a document you read top to bottom, not a poster of boxes. Each numbered section answers one question, starts wide and zooms in, and every box carries real facts (ports, table names, timeouts, p50s, file paths) so a new engineer can learn the system from it. Sticky notes translate each section into plain words for non-engineers. Keep all three layers: the picture, the facts, the plain words.

## Workflow

1. **Ground truth first.** Read the real code before drawing. Trace entry points (HTTP routes, CLIs, schedulers, queue consumers) → handlers → services → stores, queues and external calls, and write a short fact sheet with `file:line` for each. Use `grep`/LSP, or a sub-agent for a wide repo. Every card bullet must be something you saw in code or config. Unknown? Leave it out or write `unverified`. A plausible but wrong map is worse than none.
2. **Plan the sections.** Use the reference order and drop what the system lacks:
   1. The big picture: who talks to whom (people/apps, containers, DB, storage, AI, downstream readers)
   2. The request path: from entry to a queued/handled job (one card per step, left to right)
   3. The backend: how jobs/workers/schedulers run (states, limits, retries, fencing)
   4. The stages of every job (one card per stage with timings and what it does)
   5+. Deep dives on the 1-3 most important or surprising parts (code excerpts go here)
   N-2. Storage and delivery: what is saved, where, who reads it
   N-1. Running it: monitoring, alerts, ops
   N. X at a glance: a table (clients x features, crawlers x options, endpoints x auth...)
   Give each section a subtitle naming the files it covers (`app/api/endpoints.py + worker/tasks.py`) plus one headline fact.
3. **Write the spec** (format below) in the scratchpad, or next to the output if the user wants it kept.
4. **Build:** `python3 <this skill's folder>/scripts/build.py spec.json out.excalidraw` (standard library only; `uv run --no-project python …` also works). It asserts every arrow id exists.
5. **Look at it:** if an Excalidraw-to-PNG renderer is available, render and read the image; otherwise ask the user to open the file at excalidraw.com (File → Open) and describe what looks wrong. Fix overlaps, too-wide rows (set `w` or split the row), or arrows that cross cards (reorder cards or rows), then rebuild.
6. **Deliver** the `.excalidraw` where the user wants it. In a project, default to `docs/architecture/00-master-architecture.excalidraw`, with the spec beside it as `00-master-architecture.spec.json` so the next update edits the spec, not the drawing. Further zoomed-in maps follow the same naming: `01-<topic>.excalidraw`.

## Colour legend (one meaning per colour, keep it the same across maps)

| colour | use for |
|---|---|
| violet | people, browsers, client apps, downstream readers |
| blue | API layer, HTTP endpoints, request path |
| cyan | job backend, queues, schedulers |
| green | workers, pipeline stages |
| yellow | AI / LLM calls, prompts, schemas |
| pink | validation, fact-checking, output building |
| gray | storage, databases, buckets, config |
| orange | ops, monitoring, tracing |

Put only the colours you use in `legend`. A section band takes its section's colour; cards default to it.

## Writing rules

- Card title: the thing (`Worker container`). Subtitle: what it physically is (`python -m worker: 1 process, 4 jobs at once, 8 GB`). Bullets: 2-5 short facts, lowercase, no full stops.
- Real numbers over adjectives: `600 s whole job`, `p50 29 s, p95 85 s`, `host port 9133 -> 9123`.
- Arrow labels are the real call: `POST /api/analyze`, `LISTEN/NOTIFY`, `poll every 2 s`. Solid = call/write, dashed = reply/read/stream back.
- One "In plain words" note per section, 1-3 sentences a non-engineer understands.
- Section 1 cards use `"size": "lg"` (centred, bigger title); later sections use normal cards.
- Code excerpts: 10-16 lines, simplified, title says the file. Colour kinds: `def` (class/def lines), `key` (fields/assignments), `str` (strings, docs), `comment`.

## Spec format

```json
{
  "title": "Service: the complete architecture",
  "subtitle": "What it covers, as deployed on <date> (<commit>).",
  "legend": [["People & apps", "violet"], ["API", "blue"]],
  "how_to_read": "Follow the sections top to bottom. Sticky notes explain in plain words.",
  "width": 4400,
  "sections": [
    {
      "title": "The big picture: who talks to whom",
      "subtitle": "files covered + one headline fact",
      "color": "violet",
      "row_gap": 110,
      "rows": [
        {"gap": 300, "items": [
          {"id": "api", "size": "lg", "color": "blue", "title": "API", "subtitle": "FastAPI", "bullets": ["checks the key"], "w": 600}
        ]},
        [
          {"type": "note", "title": "In plain words", "text": "...", "w": 600},
          {"type": "code", "id": "c1", "title": "model.py (excerpt)", "lines": [["class X(Base):", "def"], "    # comment"]},
          {"type": "group", "id": "g1", "label": "in parallel (3 threads)", "color": "pink", "items": [{"id": "a", "title": "5a · Step"}]},
          {"type": "table", "header": ["Client", "Feature"], "key_cols": 1, "rows": [["Acme (1)", "yes"], ["Globex", "-"]]}
        ]
      ],
      "arrows": [{"from": "api", "to": "db", "label": "insert job", "dashed": false, "both": false}]
    }
  ]
}
```

- A row is a list of blocks, or `{"gap": N, "items": [...]}`. Use gap ~300 when arrows between neighbours carry labels, ~50 for a tight left-to-right step chain.
- `w` is optional everywhere; text wraps to it. Width of the page defaults to the widest row.
- Arrows join any blocks with an `id` in the same section (cards, notes, code, groups). Side-by-side boxes get a straight horizontal arrow (a two-way pair is split high/low), stacked boxes a vertical one, otherwise an elbow.
- Table cells: `yes`/any text = green, `-`/`no`/empty = grey, first `key_cols` columns = blue.
- Anything the builder can't express (a loop-over arrow, a freehand annotation): build first, then add it by editing the JSON, or tell the user to drag it in Excalidraw. Arrows are bound, so moving cards keeps them attached.

`assets/example-spec.json` uses every block type; build it to see the style quickly.

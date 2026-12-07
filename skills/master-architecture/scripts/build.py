"""Build a master-architecture .excalidraw file from a JSON spec.

Usage: python3 build.py spec.json out.excalidraw
Spec format: see ../SKILL.md ("Spec format"). Stdlib only.
"""
import json
import random
import sys

# name -> (stroke, fill, title text, band stroke, band fill): the house palette, one meaning per colour
PALETTE = {
    "violet": ("#6741d9", "#e5dbff", "#5f3dc4", "#d0bfff", "#f8f5ff"),
    "blue":   ("#1971c2", "#d0ebff", "#1864ab", "#a5d8ff", "#f3f9ff"),
    "cyan":   ("#0c8599", "#c5f6fa", "#0b7285", "#99e9f2", "#f3fdfe"),
    "green":  ("#2f9e44", "#d3f9d8", "#2b8a3e", "#b2f2bb", "#f4fcf5"),
    "yellow": ("#e67700", "#fff3bf", "#d9480f", "#ffe066", "#fffcf2"),
    "pink":   ("#c2255c", "#ffdeeb", "#a61e4d", "#fcc2d7", "#fff6fa"),
    "gray":   ("#495057", "#f1f3f5", "#343a40", "#ced4da", "#f8f9fa"),
    "orange": ("#e8590c", "#ffe8cc", "#d9480f", "#ffd8a8", "#fff9f2"),
}
INK, MUTED, ARROW = "#343a40", "#495057", "#495057"
CODE_COLORS = {"comment": "#adb5bd", "def": "#74c0fc", "key": "#ffd43b", "str": "#b2f2bb", "plain": "#e9ecef"}
CHAR_W = 0.53  # Excalifont average glyph width / font size, measured on the reference
PAD = 18

els, boxes, rnd = [], {}, random.Random(7)


def nid(kind):
    return f"{kind}-{len(els):04d}"


def base(kind, x, y, w, h, stroke, bg="transparent", sw=1, **kw):
    e = {"id": nid(kind[:4]), "type": kind, "x": x, "y": y, "width": w, "height": h, "angle": 0,
         "strokeColor": stroke, "backgroundColor": bg, "fillStyle": "solid", "strokeWidth": sw,
         "strokeStyle": "solid", "roughness": 1, "opacity": 100, "groupIds": [], "frameId": None,
         "roundness": None, "seed": rnd.randint(1, 2**31), "version": 1, "versionNonce": rnd.randint(1, 2**31),
         "isDeleted": False, "boundElements": None, "updated": 1761548400000, "link": None, "locked": False}
    e.update(kw)
    els.append(e)
    return e


def tw(s, fs):
    return max((len(l) for l in s.split("\n")), default=0) * fs * CHAR_W


def text(x, y, s, fs, color=INK, align="left", family=5, container=None):
    lines = s.count("\n") + 1
    w = tw(s, fs)
    if align == "center" and container is None:
        x -= w / 2
    return base("text", x, y, w, lines * fs * 1.25, color, text=s, originalText=s, fontSize=fs,
                fontFamily=family, textAlign=align, verticalAlign="middle" if container else "top",
                containerId=container, autoResize=True, lineHeight=1.25)


def rect(x, y, w, h, stroke, bg, sw=2, dashed=False, rough=1):
    return base("rectangle", x, y, w, h, stroke, bg, sw, roundness={"type": 3},
                strokeStyle="dashed" if dashed else "solid", roughness=rough)


def wrap(s, fs, width, indent=""):
    per = max(10, int(width / (fs * CHAR_W)))
    out = []
    for para in s.split("\n"):
        line = ""
        for word in para.split():
            if line and len(line) + 1 + len(word) > per:
                out.append(line)
                line = indent + word
            else:
                line = f"{line} {word}" if line else word
        out.append(line)
    return "\n".join(out)


# ---------- blocks: each returns (width, height) and draws at (x, y) when draw=True ----------

def card(b, x, y, draw):
    st, bg, tc = PALETTE[b.get("color", "blue")][:3]
    lg = b.get("size") == "lg"
    tfs, bfs = (26, 16) if lg else (24, 18)
    w = b.get("w") or min(900, max(320, PAD * 2 + max(
        [tw(b["title"], tfs), tw(b.get("subtitle", ""), bfs)] + [tw("•  " + t, bfs) for t in b.get("bullets", [])])))
    inner = w - PAD * 2
    sub = wrap(b.get("subtitle", ""), bfs, inner)
    bul = "\n".join(wrap("•  " + t, bfs, inner, indent="    ") for t in b.get("bullets", []))
    h = PAD + tfs * 1.25 + (8 + (sub.count("\n") + 1) * bfs * 1.25 if sub else 0) \
        + (10 + (bul.count("\n") + 1) * bfs * 1.25 if bul else 0) + PAD
    if draw:
        boxes[b["id"]] = rect(x, y, w, h, st, bg)
        cy = y + PAD
        text(x + w / 2 if lg else x + PAD, cy, b["title"], tfs, tc, "center" if lg else "left")
        cy += tfs * 1.25 + 8
        if sub:
            text(x + w / 2 if lg else x + PAD, cy, sub, bfs, INK, "center" if lg else "left")
            cy += (sub.count("\n") + 1) * bfs * 1.25 + 10
        if bul:
            text(x + PAD, cy, bul, bfs, INK)
    return w, h


def note(b, x, y, draw):
    w = b.get("w", 600)
    body = wrap(b["text"], 19, w - PAD * 2)
    h = PAD + 26 + 8 + (body.count("\n") + 1) * 19 * 1.25 + PAD
    if draw:
        r = rect(x, y, w, h, "#f08c00", "#fff9db", sw=1)
        if "id" in b:
            boxes[b["id"]] = r
        text(x + PAD, y + PAD, b.get("title", "In plain words"), 21, "#d9480f")
        text(x + PAD, y + PAD + 34, body, 19, INK)
    return w, h


def code(b, x, y, draw):
    lines = [l if isinstance(l, list) else [l, "comment" if l.lstrip().startswith(("#", "//")) else "plain"]
             for l in b["lines"]]
    w = b.get("w") or 40 + max(tw(l[0], 19) * 1.15 for l in lines + [[b.get("title", ""), ""]])
    h = 16 + 36 + len(lines) * 25.75 + 20
    if draw:
        r = rect(x, y, w, h, INK, "#1f2329", sw=2, rough=0)
        if "id" in b:
            boxes[b["id"]] = r
        text(x + 20, y + 16, b.get("title", ""), 18, CODE_COLORS["comment"], family=3)
        for i, (s, kind) in enumerate(lines):
            text(x + 20, y + 52 + i * 25.75, s, 19, CODE_COLORS.get(kind, CODE_COLORS["plain"]), family=3)
    return w, h


def table(b, x, y, draw):
    rows, keys = [b["header"]] + b["rows"], b.get("key_cols", 1)
    widths = [max(230, 40 + max(tw(str(r[c]), 18) for r in rows)) for c in range(len(b["header"]))]
    w, h = sum(widths), 42 + 41 * len(b["rows"])
    if draw:
        for ri, r in enumerate(rows):
            cx, cy, ch = x, y + (0 if ri == 0 else 42 + 41 * (ri - 1)), 42 if ri == 0 else 41
            for ci, v in enumerate(r):
                v = str(v)
                if ri == 0:
                    st, bg, tc = INK, "#e9ecef", "#1e1e1e"
                elif ci < keys:
                    st, bg, tc = "#1864ab", "#e7f5ff", "#1e1e1e"
                elif v in ("", "-", "no"):
                    st, bg, tc, v = "#adb5bd", "#f8f9fa", "#868e96", v or "-"
                else:
                    st, bg, tc = "#2f9e44", "#d3f9d8", "#1e1e1e"
                rect(cx, cy, widths[ci], ch, st, bg, sw=1)
                text(cx + widths[ci] / 2, cy + 10, v, 18 if ri == 0 else 17, tc, "center")
                cx += widths[ci]
    return w, h


def group(b, x, y, draw, color):
    st, _, tc = PALETTE[b.get("color", color)][:3]
    gap = b.get("gap", 40)
    sizes = [BLOCKS[i.get("type", "card")](i, 0, 0, False) for i in b["items"]]
    w = 60 + sum(s[0] for s in sizes) + gap * (len(sizes) - 1)
    h = 16 + 28 + 16 + max(s[1] for s in sizes) + 30
    if draw:
        r = rect(x, y, w, h, st, "#fff0f6" if b.get("color", color) == "pink" else PALETTE[b.get("color", color)][4],
                 sw=1, dashed=True)
        if "id" in b:
            boxes[b["id"]] = r
        text(x + 30, y + 16, b.get("label", ""), 22, tc)
        cx = x + 30
        for i, s in zip(b["items"], sizes):
            i.setdefault("color", b.get("color", color))
            BLOCKS[i.get("type", "card")](i, cx, y + 60, True)
            cx += s[0] + gap
    return w, h


BLOCKS = {"card": card, "note": note, "code": code, "table": table}


def place(b, x, y, draw, color):
    if b.get("type") == "group":
        return group(b, x, y, draw, color)
    if b.get("type", "card") == "card":
        b.setdefault("color", color)
    return BLOCKS[b.get("type", "card")](b, x, y, draw)


# ---------- arrows ----------

def arrow(a, pairs):
    s, t = boxes[a["from"]], boxes[a["to"]]
    sx0, sy0, sx1, sy1 = s["x"], s["y"], s["x"] + s["width"], s["y"] + s["height"]
    tx0, ty0, tx1, ty1 = t["x"], t["y"], t["x"] + t["width"], t["y"] + t["height"]
    oy0, oy1 = max(sy0, ty0), min(sy1, ty1)
    ox0, ox1 = max(sx0, tx0), min(sx1, tx1)
    if oy1 - oy0 > 40 and (sx1 <= tx0 or tx1 <= sx0):  # side by side: horizontal
        ym = oy0 + min(70, (oy1 - oy0) / 2)
        if (a["to"], a["from"]) in pairs:  # two-way pair: forward high, back low
            ym = oy0 + 60 if sx1 <= tx0 else oy1 - 40
        x0, x1 = (sx1, tx0) if sx1 <= tx0 else (sx0, tx1)
        pts = [[0, 0], [x1 - x0, 0]]
        ox, oy = x0, ym
    elif ox1 - ox0 > 40:  # stacked: vertical
        xm = (ox0 + ox1) / 2
        y0, y1 = (sy1, ty0) if sy1 <= ty0 else (sy0, ty1)
        pts, ox, oy = [[0, 0], [0, y1 - y0]], xm, y0
    else:  # elbow: leave from the bottom/top, turn once, enter from the side
        down = ty0 > sy1
        x0, y0 = (sx0 + sx1) / 2, sy1 if down else sy0
        xe = tx0 if tx0 > x0 else tx1
        ye = (ty0 + ty1) / 2
        pts, ox, oy = [[0, 0], [0, ye - y0], [xe - x0, ye - y0]], x0, y0
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    ar = base("arrow", ox, oy, max(xs) - min(xs), max(ys) - min(ys), ARROW, sw=2, points=pts,
              strokeStyle="dashed" if a.get("dashed") else "solid", lastCommittedPoint=None,
              startArrowhead="arrow" if a.get("both") else None, endArrowhead="arrow", elbowed=False,
              startBinding={"elementId": s["id"], "focus": 0.0, "gap": 6},
              endBinding={"elementId": t["id"], "focus": 0.0, "gap": 6})
    for r in (s, t):
        r["boundElements"] = (r["boundElements"] or []) + [{"type": "arrow", "id": ar["id"]}]
    if a.get("label"):
        mid = len(pts) // 2
        p, q = pts[mid - 1], pts[mid]
        lbl = a["label"]
        lw, lh = tw(lbl, 16), (lbl.count("\n") + 1) * 20
        lt = text(ox + (p[0] + q[0]) / 2 - lw / 2, oy + (p[1] + q[1]) / 2 - lh / 2, lbl, 16, MUTED, "center",
                  container=ar["id"])
        ar["boundElements"] = [{"type": "text", "id": lt["id"]}]


# ---------- page ----------

def build(spec):
    secs = spec["sections"]
    row_w = []
    for s in secs:
        for row in s["rows"]:
            items = row["items"] if isinstance(row, dict) else row
            gap = row.get("gap", 120) if isinstance(row, dict) else 120
            row_w.append(80 + sum(place(b, 0, 0, False, s.get("color", "blue"))[0] for b in items)
                         + gap * (len(items) - 1))
    legend = spec.get("legend", [])
    W = spec.get("width") or max([2400, 270 * len(legend) + 900] + row_w)

    text(0, 0, spec["title"], 76, "#1e1e1e")
    if spec.get("subtitle"):
        text(4, 104, spec["subtitle"], 26, MUTED)
    for i, (label, color) in enumerate(legend):
        st, bg, tc = PALETTE[color][:3]
        rect(270 * i, 170, 250, 49, st, bg)
        text(270 * i + 125, 182, label, 20, tc, "center")
    if spec.get("how_to_read"):
        hx = max(270 * len(legend) + 30, 0)
        body = wrap(spec["how_to_read"], 19, W - hx - 36)
        rect(hx, 160, W - hx, 60 + (body.count("\n") + 1) * 24, "#f08c00", "#fff9db", sw=1)
        text(hx + 18, 178, "How to read this", 21, "#d9480f")
        text(hx + 18, 212, body, 19, INK)

    y = 330
    for n, s in enumerate(secs, 1):
        color = s.get("color", "blue")
        st, _, tc, bst, bbg = PALETTE[color]
        band = rect(0, y, W, 0, bst, bbg)
        text(26, y + 18, f"{n}  {s['title']}", 46, tc)
        sub = wrap(s.get("subtitle", ""), 22, W - 60)
        if sub:
            text(26, y + 80, sub, 22, MUTED)
        cy = y + 128 + sub.count("\n") * 28  # count wrapped lines, or long subtitles overlap the first row
        for row in s["rows"]:
            items = row["items"] if isinstance(row, dict) else row
            gap = row.get("gap", 120) if isinstance(row, dict) else 120
            cx, rh = 40, 0
            for b in items:
                w, h = place(b, cx, cy, True, color)
                cx, rh = cx + w + gap, max(rh, h)
            cy += rh + s.get("row_gap", 110)
        band["height"] = cy - s.get("row_gap", 110) + 40 - y
        pairs = {(a["from"], a["to"]) for a in s.get("arrows", [])}
        for a in s.get("arrows", []):
            missing = [k for k in (a["from"], a["to"]) if k not in boxes]
            assert not missing, f"section {n}: arrow refers to unknown id(s) {missing}"
            arrow(a, pairs)
        y += band["height"] + 90

    return {"type": "excalidraw", "version": 2, "source": "https://excalidraw.com", "elements": els,
            "appState": {"gridSize": None, "viewBackgroundColor": "#ffffff"}, "files": {}}


if __name__ == "__main__":
    spec_path, out_path = sys.argv[1], sys.argv[2]
    doc = build(json.load(open(spec_path)))
    ids = [e["id"] for e in doc["elements"]]
    assert len(ids) == len(set(ids)), "duplicate element ids"
    json.dump(doc, open(out_path, "w"), indent=1)
    print(f"wrote {out_path}: {len(ids)} elements")

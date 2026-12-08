#!/usr/bin/env python3
"""Static site generator for clionenene.github.io.

Reads data/site.json and writes plain HTML (no runtime build step needed on
GitHub Pages). Standard library only:

    python scripts/build.py

Outputs: index.html, publications/index.html, projects/<slug>/index.html, 404.html
Record sleeves are drawn here with code (see JACKETS); they are concept art,
never data.
"""
from __future__ import annotations

import html
import json
import math
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
P = DATA["person"]
SITE = P["site"].rstrip("/") + "/"
ME = {"Koki Fukuda", "福田 航希"}

SERIF = "Newsreader, Georgia, serif"
MONO = "IBM Plex Mono, ui-monospace, monospace"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def strip_tags(s: str) -> str:
    return re.sub(r"<[^>]+>", "", s)


def concept(cid):
    return next(c for c in DATA["concepts"] if c["id"] == cid)


def project(slug):
    return next(p for p in DATA["projects"] if p["slug"] == slug)


def pub(pid):
    return next(p for p in DATA["publications"] if p["id"] == pid)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ---------------------------------------------------------------------------
# Record sleeves (creative coding). viewBox 0 0 400 400, no ids so they can be
# inlined many times on one page.
# ---------------------------------------------------------------------------

def _frame(p, fg, title, tag, title_style="italic"):
    """House style shared by every sleeve: catalogue number, year, rule, title."""
    return (
        f'<text x="28" y="40" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{fg}">{esc(p["cat"])}</text>'
        f'<text x="372" y="40" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{fg}">{p["year"]}</text>'
        f'<line x1="28" y1="54" x2="372" y2="54" stroke="{fg}" stroke-opacity=".35" stroke-width="1"/>'
        f'<line x1="28" y1="338" x2="372" y2="338" stroke="{fg}" stroke-opacity=".35" stroke-width="1"/>'
        f'<text x="28" y="372" font-family="{SERIF}" font-size="27" font-style="{title_style}" fill="{fg}">{esc(title)}</text>'
        f'<text x="372" y="371" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{fg}" fill-opacity=".8">{esc(tag)}</text>'
    )


def jacket_self_voice(p):
    c = p["palette"]
    rnd = random.Random(5)
    bumps = [(0.10, 0.055, 0.75), (0.26, 0.07, 1.0), (0.43, 0.05, 0.55), (0.6, 0.075, 0.9), (0.79, 0.06, 0.5), (0.93, 0.03, 0.25)]

    def env(t):
        return min(1.0, sum(h * math.exp(-((t - m) / w) ** 2) for m, w, h in bumps))

    axis = 196
    out = [f'<rect width="400" height="400" fill="{c["bg"]}"/>']
    out.append(f'<line x1="28" y1="{axis}" x2="372" y2="{axis}" stroke="{c["ink"]}" stroke-width="1"/>')
    n = 56
    for i in range(n):
        t = i / (n - 1)
        x = 34 + t * 326
        a = env(t) * (0.55 + 0.45 * rnd.random()) * 104
        if a > 1.5:
            out.append(f'<rect x="{x - 1.3:.1f}" y="{axis - 4 - a:.1f}" width="2.6" height="{a:.1f}" rx="1.3" fill="{c["ink"]}"/>')
        # the imagined voice: smoother, smaller, a little late — a reflection that does not quite match
        b = env(max(0.0, t - 0.035)) * 82
        if b > 2:
            xb = x + 2.5
            out.append(f'<line x1="{xb:.1f}" y1="{axis + 5}" x2="{xb:.1f}" y2="{axis + 5 + b:.1f}" stroke="{c["accent"]}" stroke-width="1"/>')
            out.append(f'<circle cx="{xb:.1f}" cy="{axis + 5 + b:.1f}" r="1.7" fill="{c["accent"]}"/>')
    out.append(f'<text x="28" y="80" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{c["ink"]}" fill-opacity=".7">PLAYBACK</text>')
    out.append(f'<text x="28" y="322" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{c["accent"]}">IMAGERY</text>')
    out.append(_frame(p, c["ink"], "Playback / Imagery", "INTERSPEECH"))
    return "".join(out)


def jacket_elevate(p):
    c = p["palette"]
    out = [f'<rect width="400" height="400" fill="{c["bg"]}"/>']
    cx0, cy0 = 200, 192
    k_max = 15
    for k in range(k_max):
        r = 22 + k * 7.6
        cx = cx0 + 22 * math.cos(k * 0.42) - 10
        cy = cy0 + 14 * math.sin(k * 0.42)
        op = 0.18 + 0.05 * k
        out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{c["ink"]}" stroke-opacity="{min(op, .92):.2f}" stroke-width="1"/>')
    # arrowhead riding the outermost loop: the voice comes back around
    k = k_max - 1
    r = 22 + k * 7.6
    cx = cx0 + 22 * math.cos(k * 0.42) - 10
    cy = cy0 + 14 * math.sin(k * 0.42)
    th = -0.95
    ax, ay = cx + r * math.cos(th), cy + r * math.sin(th)
    tx, ty = -math.sin(th), math.cos(th)  # tangent (clockwise)
    nx, ny = math.cos(th), math.sin(th)
    s = 9
    pts = [(ax + tx * s, ay + ty * s), (ax - tx * 2 + nx * 6, ay - ty * 2 + ny * 6), (ax - tx * 2 - nx * 6, ay - ty * 2 - ny * 6)]
    out.append('<polygon points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts) + f'" fill="{c["accent"]}"/>')
    out.append(f'<circle cx="{cx0 - 10 + 22:.1f}" cy="{cy0:.1f}" r="5" fill="{c["accent"]}"/>')
    out.append(
        f'<text x="28" y="40" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{c["ink"]}">{esc(p["cat"])}</text>'
        f'<text x="372" y="40" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1.5" fill="{c["ink"]}">{p["year"]}</text>'
        f'<line x1="28" y1="54" x2="372" y2="54" stroke="{c["ink"]}" stroke-opacity=".35"/>'
        f'<line x1="28" y1="338" x2="372" y2="338" stroke="{c["ink"]}" stroke-opacity=".35"/>'
        f'<text x="26" y="376" font-family="{SERIF}" font-size="40" letter-spacing="9" fill="{c["ink"]}">ELEVATE</text>'
        f'<text x="372" y="371" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.5" fill="{c["ink"]}" fill-opacity=".8">INTERACTION</text>'
    )
    return "".join(out)


def jacket_music(p):
    c = p["palette"]
    fg = c["ink"]
    cx, cy, R = 200, 194, 118
    out = [f'<rect width="400" height="400" fill="{c["bg"]}"/>']
    for r, op in ((R, .45), (R * 0.66, .14), (R * 0.33, .14)):
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r:.1f}" fill="none" stroke="{fg}" stroke-opacity="{op}" stroke-width="1"/>')
    out.append(f'<line x1="{cx - R - 14}" y1="{cy}" x2="{cx + R + 14}" y2="{cy}" stroke="{fg}" stroke-opacity=".3"/>')
    out.append(f'<line x1="{cx}" y1="{cy - R - 14}" x2="{cx}" y2="{cy + R + 14}" stroke="{fg}" stroke-opacity=".3"/>')
    out.append(f'<text x="{cx + R + 2}" y="{cy - 8}" text-anchor="end" font-family="{MONO}" font-size="9" letter-spacing="1.2" fill="{fg}" fill-opacity=".6">VALENCE</text>')
    out.append(f'<text x="{cx + 8}" y="{cy - R + 4}" font-family="{MONO}" font-size="9" letter-spacing="1.2" fill="{fg}" fill-opacity=".6">AROUSAL</text>')
    a = (cx + 70, cy - 62)   # text
    b = (cx - 58, cy - 40)   # composed
    t = (cx + 20, cy - 16)   # generated
    out.append(f'<polygon points="{a[0]},{a[1]} {b[0]},{b[1]} {t[0]},{t[1]}" fill="{fg}" fill-opacity=".06" stroke="{fg}" stroke-opacity=".55" stroke-width="1"/>')
    out.append(f'<polygon points="{a[0]},{a[1]-9} {a[0]-8},{a[1]+6} {a[0]+8},{a[1]+6}" fill="{c["accent"]}"/>')
    out.append(f'<rect x="{b[0]-7}" y="{b[1]-7}" width="14" height="14" fill="{fg}"/>')
    out.append(f'<circle cx="{t[0]}" cy="{t[1]}" r="7" fill="{c["label"]}"/>')
    out.append(_frame(p, fg, "Perceived emotion", "SIG-MUS"))
    return "".join(out)


def jacket_delay(p):
    c = p["palette"]
    fg, dark = c["ink"], c["accent"]
    out = [f'<rect width="400" height="400" fill="{c["bg"]}"/>']
    y1, y2 = 132, 252
    out.append(f'<line x1="28" y1="{y1}" x2="372" y2="{y1}" stroke="{fg}" stroke-opacity=".55"/>')
    out.append(f'<line x1="28" y1="{y2}" x2="372" y2="{y2}" stroke="{fg}" stroke-opacity=".55"/>')
    ex = 112
    out.append(f'<rect x="{ex - 2}" y="{y1 - 30}" width="4" height="60" fill="{dark}"/>')
    out.append(f'<text x="{ex + 10}" y="{y1 - 20}" font-family="{MONO}" font-size="9" letter-spacing="1.2" fill="{fg}" fill-opacity=".8">EVENT</text>')
    # a tolerance window: an unnormalized bell drawn over the voice line (concept, not a fit)
    mu, sd, h = 220, 62, 86
    pts = []
    for i in range(0, 121):
        x = 28 + i * (344 / 120)
        pts.append(f"{x:.1f},{y2 - h * math.exp(-((x - mu) / sd) ** 2):.1f}")
    out.append(f'<polyline points="{" ".join(pts)}" fill="none" stroke="{fg}" stroke-opacity=".7" stroke-width="1"/>')
    rnd = random.Random(3)
    vx0 = 196
    for i in range(22):
        x = vx0 + i * 4.2
        a = (math.sin(i / 21 * math.pi) ** 0.8) * (8 + 26 * rnd.random())
        out.append(f'<rect x="{x:.1f}" y="{y2 - a:.1f}" width="2.4" height="{2 * a:.1f}" rx="1.2" fill="{fg}"/>')
    # Δt bracket
    out.append(f'<line x1="{ex}" y1="{y2 + 34}" x2="{vx0}" y2="{y2 + 34}" stroke="{dark}" stroke-width="1.5"/>')
    out.append(f'<line x1="{ex}" y1="{y2 + 27}" x2="{ex}" y2="{y2 + 41}" stroke="{dark}" stroke-width="1.5"/>')
    out.append(f'<line x1="{vx0}" y1="{y2 + 27}" x2="{vx0}" y2="{y2 + 41}" stroke="{dark}" stroke-width="1.5"/>')
    out.append(f'<line x1="{ex}" y1="{y1 + 30}" x2="{ex}" y2="{y2 + 27}" stroke="{dark}" stroke-opacity=".5" stroke-dasharray="2 3"/>')
    out.append(f'<text x="{(ex + vx0) / 2:.0f}" y="{y2 + 66}" text-anchor="middle" font-family="{SERIF}" font-size="30" font-style="italic" fill="{dark}">+Δt</text>')
    out.append(f'<text x="{vx0 + 100}" y="{y2 + 24}" font-family="{MONO}" font-size="9" letter-spacing="1.2" fill="{fg}" fill-opacity=".8">VOICE</text>')
    out.append(_frame(p, fg, "Live commentary", "IEEE CoG"))
    return "".join(out)


def jacket_aaf(p):
    c = p["palette"]
    fg = c["ink"]
    out = [f'<rect width="400" height="400" fill="{c["bg"]}"/>']
    band_y, band_h = 232, 24
    out.append(f'<rect x="28" y="{band_y}" width="344" height="{band_h}" fill="{fg}" fill-opacity=".12"/>')
    out.append(f'<line x1="28" y1="{band_y}" x2="372" y2="{band_y}" stroke="{fg}" stroke-opacity=".5"/>')
    out.append(f'<line x1="28" y1="{band_y + band_h}" x2="372" y2="{band_y + band_h}" stroke="{fg}" stroke-opacity=".5"/>')
    # a stylised 2-down-1-up staircase homing in on the band (concept, not data)
    target = band_y + band_h / 2
    y0, x, dx = 84.0, 34.0, 11.0
    pts, marks = [], []
    y_prev = y0
    for k in range(31):
        base = target - (target - y0) * (0.86 ** k)
        y = base - (0.45 * (target - base) + 5) if k % 3 == 2 else base
        if k:
            pts.append((x, y_prev))
        pts.append((x, y))
        marks.append((x, y))
        y_prev = y
        x += dx
    out.append('<polyline points="' + " ".join(f"{a:.1f},{b:.1f}" for a, b in pts) + f'" fill="none" stroke="{fg}" stroke-width="1.6" stroke-linejoin="round"/>')
    for a, b in marks:
        out.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="2.2" fill="{c["accent"]}"/>')
    out.append(f'<text x="372" y="{band_y + band_h + 18}" text-anchor="end" font-family="{MONO}" font-size="9" letter-spacing="1.2" fill="{fg}" fill-opacity=".8">THRESHOLD</text>')
    out.append(_frame(p, fg, "Just noticeable", "AAF"))
    return "".join(out)


JACKETS = {
    "self-voice-gap": jacket_self_voice,
    "elevate": jacket_elevate,
    "perceived-emotion-music": jacket_music,
    "commentary-delay": jacket_delay,
    "aaf-emotion-threshold": jacket_aaf,
}


def jacket(p, attrs="", label=True):
    inner = JACKETS[p["slug"]](p)
    aria = f'role="img" aria-label="Sleeve artwork for {esc(p["title"])} (concept art)"' if label else 'aria-hidden="true" focusable="false"'
    return f'<svg viewBox="0 0 400 400" {attrs} {aria}>{inner}</svg>'


# ---------------------------------------------------------------------------
# Curiosity map
# ---------------------------------------------------------------------------
MAP_W, MAP_H = 1000, 720
SHELF_Y = 650
SLEEVE = 62


def shelf_positions():
    """Order records on the shelf by where their ideas sit, to keep strings tidy."""
    def mean_x(p):
        xs = [concept(c)["x"] for c in p["concepts"] if concept(c)["kind"] != "core"]
        return sum(xs) / len(xs)

    ordered = sorted(DATA["projects"], key=mean_x)
    n = len(ordered)
    x0, x1 = 120, 880
    return {p["slug"]: x0 + i * (x1 - x0) / (n - 1) for i, p in enumerate(ordered)}


def label_pos(c):
    big = c["kind"] == "core"
    off = 20 if big else 13
    lp = c.get("lp", "r")
    if lp == "r":
        return off, 6 if not big else 9, "start"
    if lp == "l":
        return -off, 6 if not big else 9, "end"
    if lp == "t":
        return 0, -off + (2 if not big else -2), "middle"
    if lp == "b":
        return 0, off + (11 if not big else 18), "middle"
    if lp == "bl":
        return -10, 36, "end"
    return off, 6, "start"


def curve(a, b, i):
    (x1, y1), (x2, y2) = a, b
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy) or 1
    k = 0.07 * (1 if i % 2 else -1)
    cx, cy = mx - dy / L * L * k, my + dx / L * L * k
    return f"M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}"


def map_svg():
    shelf = shelf_positions()
    out = [
        f'<svg class="map__svg" viewBox="0 0 {MAP_W} {MAP_H}" role="group" aria-label="Curiosity map: concepts and research records. Use Tab or the arrow keys to move between nodes, Enter to select, Escape to reset.">',
        '<g class="edges" aria-hidden="true">',
    ]
    for i, (a, b) in enumerate(DATA["edges"]):
        ca, cb = concept(a), concept(b)
        out.append(f'<path class="edge edge--concept" data-a="{a}" data-b="{b}" d="{curve((ca["x"], ca["y"]), (cb["x"], cb["y"]), i)}"/>')
    for p in DATA["projects"]:
        px = shelf[p["slug"]]
        top = SHELF_Y - SLEEVE - 4
        for cid in p["concepts"]:
            c = concept(cid)
            if c["kind"] == "core":
                continue
            d = f'M{px:.1f},{top:.1f} C{px:.1f},{top - 110:.1f} {c["x"]:.1f},{c["y"] + 120:.1f} {c["x"]:.1f},{c["y"]:.1f}'
            out.append(f'<path class="edge edge--project" data-a="{p["slug"]}" data-b="{cid}" d="{d}"/>')
    out.append("</g>")
    out.append(f'<line class="shelf" x1="40" y1="{SHELF_Y}" x2="{MAP_W - 40}" y2="{SHELF_Y}" aria-hidden="true"/>')
    out.append('<g class="nodes">')
    order = [c for c in DATA["concepts"] if c["kind"] == "core"] + [c for c in DATA["concepts"] if c["kind"] != "core"]
    for c in order:
        lx, ly, anchor = label_pos(c)
        kind = "core concept" if c["kind"] == "core" else "concept"
        r = 7 if c["kind"] == "core" else 4.5
        out.append(
            f'<g class="node node--{c["kind"]}" data-id="{c["id"]}" data-kind="concept" tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="{esc(c.get("full", c["label"]))}, {kind}" transform="translate({c["x"]} {c["y"]})">'
            f'<circle class="node__hit" r="24"/><circle class="node__ring" r="{r + 7}"/><circle class="node__dot" r="{r}"/>'
            f'<text class="node__label" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(c["label"])}</text></g>'
        )
    for p in DATA["projects"]:
        px = shelf[p["slug"]]
        y = SHELF_Y - SLEEVE / 2 - 2
        h = SLEEVE / 2
        out.append(
            f'<g class="node node--project" data-id="{p["slug"]}" data-kind="project" tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="{esc(p["title"])}, research record {esc(p["cat"])}" transform="translate({px:.1f} {y:.1f})">'
            f'<rect class="node__hit" x="{-h - 14}" y="{-h - 12}" width="{SLEEVE + 28}" height="{SLEEVE + 46}"/>'
            f'<rect class="node__ring" x="{-h - 6}" y="{-h - 6}" width="{SLEEVE + 12}" height="{SLEEVE + 12}"/>'
            + jacket(p, f'x="{-h}" y="{-h}" width="{SLEEVE}" height="{SLEEVE}" class="node__sleeve"', label=False)
            + f'<text class="node__label" x="0" y="{h + 24}" text-anchor="middle">{esc(p["short"])}</text></g>'
        )
    out.append("</g></svg>")
    return "".join(out)


def related_projects(cid):
    return [p for p in DATA["projects"] if cid in p["concepts"]]


def neighbours(cid):
    ns = []
    for a, b in DATA["edges"]:
        if a == cid:
            ns.append(b)
        elif b == cid:
            ns.append(a)
    return ns


def map_list(root):
    """Hierarchical fallback for small screens (and a readable outline for everyone)."""
    out = ['<div class="map-list">']
    for i, core in enumerate([c for c in DATA["concepts"] if c["kind"] == "core"]):
        out.append(f'<details class="map-list__core"{" open" if i == 0 else ""}><summary><span class="map-list__name">{esc(core["label"])}</span>'
                   f'<span class="map-list__q">{esc(core["question"])}</span></summary><ul>')
        for c in [c for c in DATA["concepts"] if c.get("group") == core["id"]]:
            projs = related_projects(c["id"])
            links = "".join(f'<li><a href="{root}projects/{p["slug"]}/">{esc(p["cat"])} — {esc(p["title"])}</a></li>' for p in projs)
            out.append(f'<li class="map-list__item"><p class="map-list__concept">{esc(c.get("full", c["label"]))}</p>'
                       f'<p class="map-list__cq">{esc(c["question"])}</p>'
                       + (f'<ul class="map-list__projects">{links}</ul>' if links else "") + "</li>")
        out.append("</ul></details>")
    out.append("</div>")
    return "".join(out)


# ---------------------------------------------------------------------------
# Pieces
# ---------------------------------------------------------------------------

def authors_html(names):
    parts = []
    for n in names:
        bare = n.rstrip("*")
        if bare in ME:
            parts.append(f'<span class="me">{esc(n)}</span>')
        else:
            parts.append(esc(n))
    sep = "，" if any(re.search(r"[぀-ヿ一-鿿]", n) for n in names) else ", "
    return sep.join(parts)


def ext_links(links, cls="links"):
    if not links:
        return ""
    items = "".join(f'<li><a href="{esc(l["url"])}" rel="noopener">{esc(l["label"])}<span class="ext" aria-hidden="true">↗</span></a></li>' for l in links)
    return f'<ul class="{cls}">{items}</ul>'


def record_html(p, root, heading="h3"):
    themes = " ".join(slugify(t) for t in p["themes"])
    concepts = " ".join(p["concepts"])
    tags = " · ".join(esc(t) for t in p["themes"])
    url = f"{root}projects/{p['slug']}/"
    role = "First author" if p["role"] == "lead" else "Co-author"
    audio = ""
    if p.get("audio"):
        a = p["audio"][0]
        audio = f'<button class="record__play" type="button" data-src="{esc(root + a["src"])}" aria-label="Play audio demo: {esc(a["label"])}">▶ Play</button>'
    return (
        f'<li class="record" data-slug="{p["slug"]}" data-year="{p["year"]}" data-themes="{themes}" data-concepts="{concepts}" data-role="{p["role"]}">'
        f'<article class="record__inner">'
        f'<a class="record__art" href="{url}" tabindex="-1" aria-hidden="true">'
        f'<span class="record__disc" style="--label:{p["palette"]["label"]}"></span>'
        f'<span class="record__sleeve">{jacket(p, label=False)}</span></a>'
        f'<div class="record__meta">'
        f'<p class="record__cat mono"><span>{esc(p["cat"])}</span><span>{p["year"]}</span><span>{esc(p["venue_short"])}</span></p>'
        f'<{heading} class="record__title"><a href="{url}">{esc(p["title"])}</a></{heading}>'
        f'<p class="record__line">{esc(p["oneliner"])}</p>'
        f'<p class="record__tags mono">{role} · {tags}</p>'
        f'{audio}'
        + ext_links(p["links"][:3], "record__links mono")
        + "</div></article></li>"
    )


def pub_entry(pb, root, show_project=True):
    title = f'<span class="pub__title" lang="{"ja" if pb["group"] == "domestic" else "en"}">{esc(pb["title"])}</span>'
    title_en = f'<span class="pub__title-en">{esc(pb["title_en"])} <span class="muted">(translated title)</span></span>' if pb.get("title_en") else ""
    venue = esc(pb["venue"])
    if pb.get("venue_en"):
        venue += f' <span class="muted">· {esc(pb["venue_en"])}</span>'
    detail = f', {esc(pb["detail"])}' if pb.get("detail") else ""
    note = f'<span class="pub__note">{esc(pb["note"])}</span>' if pb.get("note") else ""
    links = list(pb.get("links", []))
    proj = ""
    if show_project and pb.get("project"):
        proj = f'<li><a class="pub__project" href="{root}projects/{pb["project"]}/">Project page →</a></li>'
    link_items = "".join(f'<li><a href="{esc(l["url"])}" rel="noopener">{esc(l["label"])}<span class="ext" aria-hidden="true">↗</span></a></li>' for l in links)
    bib_id = f'bib-{pb["id"]}'
    return (
        f'<li class="pub" id="{esc(pb["id"])}">'
        f'<p class="pub__authors">{authors_html(pb["authors"])}</p>'
        f'<p class="pub__head">{title}{title_en}</p>'
        f'<p class="pub__venue">{venue}{detail}, <span class="mono">{esc(pb["date"])}</span>{note}</p>'
        f'<ul class="pub__links mono">{proj}{link_items}'
        f'<li><button class="bib-toggle" type="button" aria-expanded="false" aria-controls="{bib_id}">BibTeX</button></li></ul>'
        f'<div class="bib" id="{bib_id}" hidden><pre><code>{esc(pb["bibtex"])}</code></pre>'
        f'<button class="copy" type="button" data-copy="#{bib_id} code">Copy</button></div>'
        f"</li>"
    )


# ---------------------------------------------------------------------------
# Charts (real, reported values only)
# ---------------------------------------------------------------------------

def chart_dotplot(cd, accent):
    rows = cd["rows"]
    W, left, right, top, rh = 640, 132, 36, 14, 34
    H = top + rh * len(rows) + 48
    lo, hi = -0.7, 0.7

    def X(v):
        return left + (v - lo) / (hi - lo) * (W - left - right)

    o = [f'<svg viewBox="0 0 {W} {H}" class="chart__svg" role="img" aria-label="{esc(cd["title"])}. Values are listed in the table below.">']
    for t in (-0.6, -0.3, 0, 0.3, 0.6):
        x = X(t)
        o.append(f'<line class="{"axis-zero" if t == 0 else "grid"}" x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + rh * len(rows)}"/>')
        o.append(f'<text class="tick" x="{x:.1f}" y="{top + rh * len(rows) + 18}" text-anchor="middle">{t:+.1f}'.replace("+0.0", "0") + "</text>")
    o.append(f'<text class="axis-note" x="{X(-0.05):.1f}" y="{H - 6}" text-anchor="end">← lower in playback</text>')
    o.append(f'<text class="axis-note" x="{X(0.05):.1f}" y="{H - 6}">higher in playback →</text>')
    for i, r in enumerate(rows):
        y = top + rh * i + rh / 2
        o.append(f'<text class="row-label" x="{left - 14}" y="{y + 4:.1f}" text-anchor="end">{esc(r["label"])}</text>')
        if r.get("b") is None:
            o.append(f'<text class="row-na" x="{X(0) + 10:.1f}" y="{y + 4:.1f}">{esc(r.get("note", "n/a"))}</text>')
            continue
        tip = f'{r["label"]}: β = {r["b"]:.3f}'
        if r.get("lo") is not None:
            tip += f', 95% CI [{r["lo"]:.3f}, {r["hi"]:.3f}]'
            o.append(f'<line class="ci" x1="{X(r["lo"]):.1f}" y1="{y:.1f}" x2="{X(r["hi"]):.1f}" y2="{y:.1f}" style="stroke:{accent}"/>')
        fill = accent if r.get("primary") else "var(--ink)"
        o.append(f'<g class="tip" tabindex="0" data-tip="{esc(tip)}" aria-label="{esc(tip)}"><circle class="hit" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="14"/>'
                 f'<circle class="dot" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="5" style="fill:{fill}"/></g>')
        if r.get("primary"):
            o.append(f'<text class="val" x="{X(r["hi"]) + 8:.1f}" y="{y + 4:.1f}">β = {r["b"]:.3f}</text>')
    o.append("</svg>")
    table = "".join(
        f'<tr><th scope="row">{esc(r["label"])}</th><td>{"—" if r.get("b") is None else f"{r["b"]:.3f}"}</td>'
        f'<td>{f"[{r["lo"]:.3f}, {r["hi"]:.3f}]" if r.get("lo") is not None else "not reported"}</td></tr>'
        for r in rows
    )
    return _figure(cd, "".join(o), f'<table><thead><tr><th scope="col">Rating</th><th scope="col">β (playback − imagery)</th><th scope="col">95% CI</th></tr></thead><tbody>{table}</tbody></table>')


def _wrap(label, width=26):
    if len(label) <= width:
        return [label]
    cut = label.rfind(" ", 0, width)
    return [label[:cut], label[cut + 1:]]


def chart_dumbbell(cd, accent):
    rows = cd["rows"]
    W, left, right, top, rh = 680, 236, 64, 10, 50
    H = top + rh * len(rows) + 34

    def X(v):
        return left + (v - 1) / 6 * (W - left - right)

    sa, sb = cd["series"]
    o = [f'<svg viewBox="0 0 {W} {H}" class="chart__svg" role="img" aria-label="{esc(cd["title"])}. Values are listed in the table below.">']
    for t in range(1, 8):
        x = X(t)
        o.append(f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + rh * len(rows)}"/>')
        o.append(f'<text class="tick" x="{x:.1f}" y="{top + rh * len(rows) + 18}" text-anchor="middle">{t}</text>')
    o.append(f'<text class="tick" x="{W - 6}" y="{top + 2 + 8}" text-anchor="end">p</text>')
    for i, r in enumerate(rows):
        y = top + rh * i + rh / 2
        lines = _wrap(r["label"])
        for j, ln in enumerate(lines):
            dy = (j - (len(lines) - 1) / 2) * 16 + 4
            o.append(f'<text class="row-label" x="{left - 18}" y="{y + dy:.1f}" text-anchor="end">{esc(ln)}</text>')
        o.append(f'<line class="link" x1="{X(r["b"]):.1f}" y1="{y:.1f}" x2="{X(r["a"]):.1f}" y2="{y:.1f}"/>')
        tb = f'{sb["label"]}: {r["b"]:.2f}'
        ta = f'{sa["label"]}: {r["a"]:.2f}'
        o.append(f'<g class="tip" tabindex="0" data-tip="{esc(tb)}" aria-label="{esc(r["label"])} — {esc(tb)}"><circle class="hit" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="14"/>'
                 f'<circle class="dot dot--hollow" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="5.5"/></g>')
        o.append(f'<g class="tip" tabindex="0" data-tip="{esc(ta)}" aria-label="{esc(r["label"])} — {esc(ta)}"><circle class="hit" cx="{X(r["a"]):.1f}" cy="{y:.1f}" r="14"/>'
                 f'<circle class="dot" cx="{X(r["a"]):.1f}" cy="{y:.1f}" r="6" style="fill:{accent}"/></g>')
        sig = float(r["p"]) < 0.05
        o.append(f'<text class="pval{" pval--sig" if sig else ""}" x="{W - 6}" y="{y + 4:.1f}" text-anchor="end">{esc(r["p"])}</text>')
    o.append("</svg>")
    legend = (f'<ul class="legend mono"><li><span class="key key--fill" style="background:{accent}"></span>{esc(sa["label"])} (n = {sa["n"]})</li>'
              f'<li><span class="key key--hollow"></span>{esc(sb["label"])} (n = {sb["n"]})</li></ul>')
    table = "".join(f'<tr><th scope="row">{esc(r["label"])}</th><td>{r["a"]:.2f}</td><td>{r["b"]:.2f}</td><td>{esc(r["p"])}</td></tr>' for r in rows)
    return _figure(cd, legend + "".join(o), f'<table><thead><tr><th scope="col">Item</th><th scope="col">{esc(sa["label"])}</th><th scope="col">{esc(sb["label"])}</th><th scope="col">p</th></tr></thead><tbody>{table}</tbody></table>')


def _figure(cd, plot, table):
    return (
        f'<figure class="chart"><div class="chart__head"><p class="chart__title">{esc(cd["title"])}</p>'
        f'<p class="chart__sub">{esc(cd["subtitle"])}</p></div>'
        f'<div class="chart__scroll">{plot}</div>'
        f'<details class="chart__table"><summary class="mono">Show values as a table</summary>{table}</details>'
        f'<figcaption class="chart__source">{esc(cd["source"])}</figcaption></figure>'
    )


# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------
FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500'
    '&family=IBM+Plex+Sans+JP:wght@400;500&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400'
    '&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..600&display=swap">'
)

NAV = [("Curiosity", "#curiosity"), ("Discography", "#discography"), ("Publications", "publications/"),
       ("Notes", "#notes"), ("About", "#about"), ("Contact", "#contact")]


def shell(*, title, desc, body, root, path, current=None):
    nav = []
    for label, href in NAV:
        url = (root + href) if not href.startswith("#") else (href if root == "" else root + href)
        cur = ' aria-current="page"' if current == label else ""
        nav.append(f'<li><a href="{url}"{cur}>{label}</a></li>')
    canonical = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(P['name'])}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta name="theme-color" content="#F5F3ED">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{root}assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <div class="masthead__inner">
    <a class="masthead__name" href="{root or './'}">Koki Fukuda</a>
    <nav class="nav" aria-label="Primary"><ul>{''.join(nav)}</ul></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="colophon">
  <div class="wrap colophon__inner">
    <p>© {DATA['person'].get('updated','').split()[-1]} {esc(P['name'])} · <span lang="ja">{esc(P['name_ja'])}</span></p>
    <p>Sleeves are drawn with code from each project’s idea — concept art, not data. Set in Newsreader, IBM Plex Sans and IBM Plex Mono.</p>
    <p class="mono">Last updated {esc(P['updated'])}</p>
  </div>
</footer>
<div class="tooltip" role="status" aria-live="polite" hidden></div>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
"""


def section_head(no, title, dek, sid):
    return (f'<header class="section__head"><p class="section__no mono">§ {no}</p>'
            f'<h2 class="section__title" id="{sid}-title">{title}</h2>'
            f'<p class="section__dek">{dek}</p></header>')


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def triad(root):
    pts = {"voice": (40, 150), "self": (150, 30), "human": (260, 150)}
    o = ['<svg class="triad__svg" viewBox="0 0 300 190" aria-hidden="true" focusable="false">']
    keys = list(pts)
    for i in range(3):
        a, b = pts[keys[i]], pts[keys[(i + 1) % 3]]
        o.append(f'<path d="{curve(a, b, i)}" class="triad__edge"/>')
    for k, (x, y) in pts.items():
        o.append(f'<circle cx="{x}" cy="{y}" r="5" class="triad__dot"/>')
    o.append("</svg>")
    links = "".join(
        f'<a class="triad__link triad__link--{k}" href="{root}?node={k}#curiosity" data-node="{k}">{concept(k)["label"]}</a>'
        for k in pts
    )
    return f'<figure class="triad" aria-label="Three starting points">{"".join(o)}{links}<figcaption class="mono">Three starting points</figcaption></figure>'


def index_page():
    root = ""
    projects = DATA["projects"]
    years = sorted({p["year"] for p in projects}, reverse=True)
    n = len(projects)
    yr = f"{min(years)}–{max(years)}"

    hero = f"""
<section class="hero wrap" id="home" aria-labelledby="hero-name">
  <p class="hero__kicker mono">{esc(P['field'])}</p>
  <div class="hero__namebox">
    <h1 class="hero__name" id="hero-name">Koki<br>Fukuda</h1>
    <p class="hero__ja" lang="ja">{esc(P['name_ja'])}</p>
  </div>
  <div class="hero__grid">
    <p class="hero__question">{esc(P['question'])}</p>
    <div class="hero__intro">
      <p>{esc(P['intro'])}</p>
      <p class="hero__aff mono">{esc(P['affiliation'])}</p>
    </div>
    {triad(root)}
  </div>
  <ol class="paths">
    <li><a href="#curiosity"><span class="paths__no mono">01</span><span class="paths__title">Explore my curiosity</span><span class="paths__desc">A map of the questions behind the work</span><span class="paths__arrow" aria-hidden="true">→</span></a></li>
    <li><a href="#discography"><span class="paths__no mono">02</span><span class="paths__title">Browse my research</span><span class="paths__desc">{n} records, {yr}</span><span class="paths__arrow" aria-hidden="true">→</span></a></li>
  </ol>
</section>"""

    default_panel = """
<div class="panel__default">
  <p class="panel__kicker mono">How to read this map</p>
  <p class="panel__title">Start anywhere.</p>
  <p class="panel__lead">Each word is a question I keep returning to. The squares on the shelf are records — finished projects — and the strings show which questions they touch.</p>
  <ul class="panel__legend mono">
    <li><span class="lg lg--core"></span>Core concept</li>
    <li><span class="lg lg--concept"></span>Concept</li>
    <li><span class="lg lg--record"></span>Record</li>
  </ul>
  <p class="panel__hint mono">Hover to trace · Click or Enter to open · Arrow keys to move · Esc to reset</p>
</div>"""

    curiosity = f"""
<section class="section" id="curiosity" aria-labelledby="curiosity-title">
  <div class="wrap">
    {section_head('01', 'A Map of My Curiosity', 'Not a list of papers but the questions underneath them. Select an idea to read the question it holds and the research that grew out of it.', 'curiosity')}
    <div class="map" data-map>
      <div class="map__canvas">{map_svg()}</div>
      <aside class="map__panel" aria-live="polite" aria-label="Selected node">{default_panel}<div class="panel__content" hidden></div></aside>
    </div>
    {map_list(root)}
  </div>
</section>"""

    theme_chips = "".join(f'<button class="chip" type="button" data-filter="theme" data-value="{slugify(t)}" aria-pressed="false">{esc(t)}</button>' for t in DATA["themes"])
    year_chips = "".join(f'<button class="chip" type="button" data-filter="year" data-value="{y}" aria-pressed="false">{y}</button>' for y in years)
    records = "".join(record_html(p, root) for p in sorted(projects, key=lambda p: p["cat"], reverse=True))
    discography = f"""
<section class="section" id="discography" aria-labelledby="discography-title">
  <div class="wrap">
    {section_head('02', 'Research Discography', 'Every project, pressed as a record. Each sleeve is drawn from the idea of the study — concept art, not data. Open a record for the full project page.', 'discography')}
    <div class="controls" role="region" aria-label="Filter records">
      <div class="filter-group"><span class="filter-group__label mono">Theme</span>{theme_chips}</div>
      <div class="filter-group"><span class="filter-group__label mono">Year</span>{year_chips}</div>
      <div class="filter-group filter-group--view"><span class="filter-group__label mono">View</span>
        <button class="chip" type="button" data-view="sleeves" aria-pressed="true">Sleeves</button>
        <button class="chip" type="button" data-view="list" aria-pressed="false">List</button>
      </div>
    </div>
    <p class="linked mono" hidden><span class="linked__text"></span> <button class="linked__clear" type="button">Clear</button></p>
    <ul class="crate" data-view="sleeves">{records}</ul>
    <p class="crate__empty" hidden>No records match these filters. <button class="linked__clear-all" type="button">Reset filters</button></p>
  </div>
</section>"""

    intl = [p for p in DATA["publications"] if p["group"] == "international"]
    pubs = f"""
<section class="section section--quiet" id="publications" aria-labelledby="publications-title">
  <div class="wrap">
    {section_head('03', 'Publications', f'The plain academic list. International papers below; all {len(DATA["publications"])} papers, including domestic workshops in Japanese, on the full page.', 'publications')}
    <ol class="pubs">{''.join(pub_entry(p, root) for p in intl)}</ol>
    <p class="more"><a href="publications/">All publications, with BibTeX →</a></p>
  </div>
</section>"""

    tools = "".join(f'<li><a href="{esc(t["url"])}" rel="noopener">{esc(t["name"])}<span class="ext" aria-hidden="true">↗</span></a><span>{esc(t["desc"])}</span><span class="mono muted">{esc(t["stack"])}</span></li>' for t in DATA["tools"])
    if DATA["notes"]:
        notes_list = "".join(f'<li><a href="{esc(n["url"])}">{esc(n["title"])}</a> <span class="mono muted">{esc(n["date"])}</span></li>' for n in DATA["notes"])
        notes_body = f'<ol class="notes">{notes_list}</ol>'
    else:
        notes_body = '<p class="notes__empty">The notebook is still empty. Research notes, reading lists and small essays on voice and perception will be filed here.</p>'
    notes = f"""
<section class="section" id="notes" aria-labelledby="notes-title">
  <div class="wrap">
    {section_head('04', 'Notes', 'Working notes, half-formed thoughts and small tools made along the way.', 'notes')}
    <div class="notes-grid">
      <div>{notes_body}</div>
      <div><p class="mono label">Small tools</p><ul class="tools">{tools}</ul></div>
    </div>
  </div>
</section>"""

    A = DATA["about"]
    bio = "".join(f"<p>{b}</p>" for b in A["bio"])
    interests = "".join(f"<li>{esc(i)}</li>" for i in A["interests"])
    timeline = "".join(f'<li><span class="mono">{esc(t["when"])}</span><span><strong>{esc(t["what"])}</strong><br>{esc(t["where"])}</span></li>' for t in A["timeline"])
    about = f"""
<section class="section" id="about" aria-labelledby="about-title">
  <div class="wrap">
    {section_head('05', 'About', esc(P['affiliation']), 'about')}
    <div class="about">
      <div class="about__bio prose">{bio}<p class="about__ja" lang="ja">{esc(A['bio_ja'])}</p></div>
      <div class="about__side">
        <p class="mono label">Research interests</p><ul class="plain">{interests}</ul>
        <p class="mono label">Position</p><ul class="timeline">{timeline}</ul>
      </div>
    </div>
  </div>
</section>"""

    contact = f"""
<section class="section" id="contact" aria-labelledby="contact-title">
  <div class="wrap">
    {section_head('06', 'Contact', 'Questions about the work, collaborations, or a voice you would like to talk about.', 'contact')}
    <dl class="contact">
      <div><dt class="mono">Email</dt><dd><a class="js-email" data-u="{esc(P['email_user'])}" data-d="{esc(P['email_domain'])}" href="#contact">{esc(P['email_user'])} [at] {esc(P['email_domain'])}</a></dd></div>
      <div><dt class="mono">GitHub</dt><dd><a href="{esc(P['github'])}" rel="me noopener">@Clionenene<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt class="mono">ORCID</dt><dd><a href="{esc(P['orcid'])}" rel="me noopener">0009-0001-7164-8379<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt class="mono">Lab</dt><dd><a href="{esc(P['lab'])}" rel="noopener">Takamichi Laboratory, Keio University<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt class="mono">Based in</dt><dd>{esc(P['location'])}</dd></div>
    </dl>
  </div>
</section>"""

    site_data = {
        "concepts": [{k: c.get(k) for k in ("id", "label", "kind", "x", "y", "question", "lead", "full")} for c in DATA["concepts"]],
        "edges": DATA["edges"],
        "projects": [{"slug": p["slug"], "cat": p["cat"], "title": p["title"], "short": p["short"], "year": p["year"],
                      "venue": p["venue_short"], "oneliner": p["oneliner"], "question": p["question"],
                      "concepts": p["concepts"], "role": p["role"]} for p in projects],
        "shelf": {k: [round(v, 1), SHELF_Y - SLEEVE / 2 - 2] for k, v in shelf_positions().items()},
    }
    data_tag = f'<script type="application/json" id="site-data">{json.dumps(site_data, ensure_ascii=False).replace("</", "<\\/")}</script>'
    body = hero + curiosity + discography + pubs + notes + about + contact + data_tag
    return shell(title=f"{P['name']} — Speech Science × HCI",
                 desc=f"{P['name']} ({P['name_ja']}), {P['affiliation']}. {P['intro']}",
                 body=body, root=root, path="")


def project_page(p):
    root = "../../"
    c = p["palette"]
    concepts_links = "".join(
        f'<li><a href="{root}?node={cid}#curiosity">{esc(concept(cid).get("full", concept(cid)["label"]))}</a></li>' for cid in p["concepts"]
    )
    authors = authors_html(p["authors"])
    note = f' <span class="muted">— {esc(p["author_note"])}</span>' if p.get("author_note") else ""
    title_ja = f'<p class="project__ja" lang="ja">{esc(p["title_ja"])}</p>' if p.get("title_ja") else ""
    acronym = f'<p class="project__acronym mono">{esc(p["acronym"])}</p>' if p.get("acronym") else ""

    toc = [("question", "Question"), ("motivation", "Motivation"), ("method", "Method"), ("findings", "Key findings")]
    if p.get("chart"):
        toc.append(("figures", "Figures"))
    if p.get("audio"):
        toc.append(("audio", "Audio"))
    if p.get("open_questions"):
        toc.append(("next", "Open questions"))
    toc += [("materials", "Paper & materials"), ("bibtex", "BibTeX"), ("related", "Related records")]

    method_extra = ""
    if p.get("design"):
        d = p["design"]
        rows = "".join(f'<tr><th scope="row" class="mono">{esc(r["group"])}</th><td>{esc(r["b1"])}</td><td aria-hidden="true">→</td><td>{esc(r["b2"])}</td><td class="muted">{esc(r["note"])}</td></tr>' for r in d["rows"])
        method_extra = (f'<figure class="design"><table><thead><tr><th scope="col" class="mono">Group</th><th scope="col">Block 1</th><th aria-hidden="true"></th>'
                        f'<th scope="col">Block 2</th><th scope="col">Separates</th></tr></thead><tbody>{rows}</tbody></table>'
                        f'<figcaption>{esc(d["caption"])}</figcaption></figure>')
    elif p.get("steps"):
        steps = "".join(f'<li><span class="flow__no mono">{i + 1:02d}</span><span class="flow__t">{esc(s["t"])}</span><span class="flow__d">{esc(s["d"])}</span></li>' for i, s in enumerate(p["steps"]))
        method_extra = f'<figure class="flow-fig"><ol class="flow">{steps}</ol><figcaption>Procedure, simplified.</figcaption></figure>'

    figures = ""
    if p.get("chart") == "dotplot":
        figures = chart_dotplot(p["chart_data"], "#AD624A")
    elif p.get("chart") == "dumbbell":
        figures = chart_dumbbell(p["chart_data"], "#536B55")

    audio = ""
    if p.get("audio"):
        items = "".join(f'<li><p>{esc(a["label"])}</p><audio controls preload="none" src="{esc(root + a["src"])}"></audio></li>' for a in p["audio"])
        audio = f'<h2 id="audio">Audio</h2><ul class="audio">{items}</ul>'

    oq = ""
    if p.get("open_questions"):
        oq = '<h2 id="next">Open questions</h2><ul class="oq">' + "".join(f"<li>{esc(q)}</li>" for q in p["open_questions"]) + "</ul>"

    related_pubs = [pub(i) for i in p["pubs"]]
    pubs_html = "".join(pub_entry(pb, root, show_project=False) for pb in related_pubs)
    bib = related_pubs[0]["bibtex"]

    # related records: share at least two non-core concepts, most shared first
    def overlap(q):
        return len([x for x in set(p["concepts"]) & set(q["concepts"]) if concept(x)["kind"] != "core"])

    others = sorted([q for q in DATA["projects"] if q["slug"] != p["slug"]], key=lambda q: (-overlap(q), q["cat"]))
    rel = [q for q in others if overlap(q) >= 1][:3] or others[:3]
    rel_html = "".join(record_html(q, root, heading="h3") for q in rel)

    body = f"""
<article class="project" style="--accent:{c['accent']};--sleeve-bg:{c['bg']}">
  <div class="wrap">
    <nav class="crumbs mono" aria-label="Breadcrumb"><a href="{root}#discography">← Discography</a><span aria-hidden="true">/</span><span>{esc(p['cat'])}</span></nav>
    <header class="project__head">
      <div class="project__art">
        <div class="project__sleeve">{jacket(p)}</div>
        <p class="project__art-note mono">Sleeve: concept art, not data.</p>
      </div>
      <div class="project__intro">
        <p class="project__meta mono"><span>{esc(p['cat'])}</span><span>{p['year']}</span><span>{esc(p['venue_short'])}</span><span>{esc(p['role_label'])}</span></p>
        <h1 class="project__title">{esc(p['title'])}</h1>
        <p class="project__subtitle">{esc(p['subtitle'])}</p>
        {title_ja}{acronym}
        <p class="project__authors">{authors}{note}</p>
        <p class="project__venue">{esc(p['venue_full'])}</p>
        {ext_links(p['links'], 'actions mono')}
        <div class="project__concepts"><p class="mono label">Related curiosity nodes</p><ul class="tags">{concepts_links}</ul>
        <a class="trace mono" href="{root}?project={p['slug']}#curiosity">Trace this record on the map →</a></div>
      </div>
    </header>

    <section class="project__question" id="question" aria-labelledby="q-label">
      <p class="mono label" id="q-label">Research question</p>
      <p class="project__q">{esc(p['question'])}</p>
    </section>

    <div class="project__body">
      <nav class="toc mono" aria-label="On this page"><p>On this page</p><ol>{''.join(f'<li><a href="#{a}">{b}</a></li>' for a, b in toc)}</ol></nav>
      <div class="prose">
        <h2 id="motivation">Motivation</h2>
        {''.join(f'<p>{m}</p>' for m in p['motivation'])}
        <h2 id="method">Method</h2>
        {''.join(f'<p>{m}</p>' for m in p['method'])}
        {method_extra}
        <h2 id="findings">Key findings</h2>
        <ol class="findings">{''.join(f'<li>{f}</li>' for f in p['findings'])}</ol>
        {f'<h2 id="figures">Figures</h2>{figures}' if figures else ''}
        {audio}
        {oq}
        <h2 id="materials">Paper &amp; materials</h2>
        <ol class="pubs pubs--compact">{pubs_html}</ol>
        <h2 id="bibtex">BibTeX</h2>
        <div class="bib bib--open"><pre><code id="bib-main">{esc(bib)}</code></pre><button class="copy" type="button" data-copy="#bib-main">Copy</button></div>
      </div>
    </div>

    <section class="related" id="related" aria-labelledby="related-title">
      <h2 id="related-title" class="related__title">Related records</h2>
      <ul class="crate crate--small" data-view="sleeves">{rel_html}</ul>
    </section>
  </div>
</article>"""
    return shell(title=f"{p['title']} — {P['name']}", desc=p["oneliner"], body=body, root=root,
                 path=f"projects/{p['slug']}/", current="Discography")


def publications_page():
    root = "../"
    groups = [("international", "International conferences"), ("domestic", "Domestic conferences and workshops (in Japanese)")]
    parts = []
    for g, label in groups:
        items = [p for p in DATA["publications"] if p["group"] == g]
        parts.append(f'<section class="pubgroup" aria-labelledby="g-{g}"><h2 class="pubgroup__title" id="g-{g}">{label} <span class="mono muted">{len(items)}</span></h2>'
                     f'<ol class="pubs">{"".join(pub_entry(p, root) for p in items)}</ol></section>')
    body = f"""
<div class="wrap pubpage">
  <header class="pubpage__head">
    <p class="mono label">§ 03</p>
    <h1 class="pubpage__title">Publications</h1>
    <p class="pubpage__dek">A plain list for quick reference. <span class="me">Underlined</span> = me. Each entry links to its project page in the <a href="{root}#discography">Discography</a>.</p>
    <p class="mono muted">Also on <a href="{esc(P['orcid'])}" rel="noopener">ORCID</a></p>
  </header>
  {''.join(parts)}
</div>"""
    return shell(title=f"Publications — {P['name']}", desc=f"Publications by {P['name']} ({P['name_ja']}).", body=body, root=root,
                 path="publications/", current="Publications")


def not_found_page():
    body = """
<div class="wrap notfound">
  <p class="mono label">404 · Side C</p>
  <h1 class="pubpage__title">This track isn’t on the record.</h1>
  <p>The page you were looking for doesn’t exist. Try the <a href="/#curiosity">curiosity map</a> or the <a href="/#discography">discography</a>.</p>
</div>"""
    return shell(title=f"Not found — {P['name']}", desc="Page not found.", body=body, root="/", path="404.html")


def main():
    out = {
        ROOT / "index.html": index_page(),
        ROOT / "publications" / "index.html": publications_page(),
        ROOT / "404.html": not_found_page(),
    }
    for p in DATA["projects"]:
        out[ROOT / "projects" / p["slug"] / "index.html"] = project_page(p)
    for path, text in out.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()

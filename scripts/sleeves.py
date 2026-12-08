"""Record sleeves, drawn with code. viewBox 0 0 400 400, no ids, so each can be
inlined many times on one page. Concept art only — never data."""
from __future__ import annotations

import html
import math
import random

SERIF = "Newsreader, Georgia, serif"
MONO = "IBM Plex Mono, ui-monospace, monospace"


def esc(s) -> str:
    return html.escape(str(s), quote=True)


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



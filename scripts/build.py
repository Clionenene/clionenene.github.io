#!/usr/bin/env python3
"""Static site generator for clionenene.github.io (English + Japanese).

Reads data/site.json (English, the source of truth) and data/ja.json (Japanese
overrides keyed by id / slug) and writes plain HTML for GitHub Pages.
Standard library only, Python 3.12+:

    python scripts/build.py

English pages live at /, Japanese pages at /ja/. Record sleeves are drawn in
scripts/sleeves.py; they are concept art, never data.
"""
from __future__ import annotations

import copy
import html
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sleeves import JACKETS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EN = json.loads((ROOT / "data" / "site.json").read_text(encoding="utf-8"))
JA = json.loads((ROOT / "data" / "ja.json").read_text(encoding="utf-8"))
SITE = EN["person"]["site"].rstrip("/") + "/"
ME = {"Koki Fukuda", "福田 航希"}
LANGS = {"en": "", "ja": "ja/"}

# set per language in build_lang()
DATA: dict = {}
P: dict = {}
LANG = "en"

# ---------------------------------------------------------------------------
# Interface strings
# ---------------------------------------------------------------------------
UI = {
    "en": {
        "skip": "Skip to content",
        "nav": [("Curiosity", "#curiosity"), ("Discography", "#discography"), ("Publications", "publications/"),
                ("Notes", "#notes"), ("About", "#about"), ("Contact", "#contact")],
        "switch": "日本語", "switch_lang": "ja", "switch_label": "Japanese version",
        "title_home": "Koki Fukuda — Speech Science × HCI",
        "paths": [("Explore my curiosity", "A map of the questions behind the work", "#curiosity"),
                  ("Browse my research", "{n} records, {yr}", "#discography")],
        "triad_cap": "Three ways in",
        "map_title": "A Map of My Curiosity",
        "map_dek": "Not a list of papers but the questions underneath them. Select an idea to read the question it holds and the research that grew out of it.",
        "map_aria": "Curiosity map: concepts and research records. Use Tab or the arrow keys to move between nodes, Enter to select, Escape to reset.",
        "panel_kicker": "How to read this map",
        "panel_title": "Start anywhere.",
        "panel_lead": "Each word is a question I keep returning to. The squares on the shelf are records — finished projects — and the strings show which questions they touch.",
        "lg": ["Core concept", "Concept", "Record"],
        "panel_hint": "Hover to trace, click or press Enter to open, use the arrow keys to move, Esc to reset.",
        "core concept": "core concept", "concept": "concept", "record": "research record",
        "disc_title": "Research Discography",
        "disc_dek": "Every project, pressed as a record. Each sleeve is drawn from the idea of the study — concept art, not data. Open a record for the full project page.",
        "filter_aria": "Filter records", "theme": "Theme", "year": "Year", "view": "View", "sleeves": "Sleeves", "list": "List",
        "clear": "Clear", "empty": "No records match these filters.", "reset": "Reset filters",
        "shuffle": "Shuffle", "shuffle_aria": "Pull a record at random", "shuffle_map": "Shuffle a question",
        "lead": "First author", "co": "Co-author",
        "play": "Play", "play_aria": "Play audio demo: {x}",
        "sleeve_aria": "Sleeve artwork for {x} (concept art)",
        "pubs_title": "Publications",
        "pubs_dek": "The plain academic list. International papers below; all {n} papers, including domestic workshops in Japanese, on the full page.",
        "pubs_more": "All publications, with BibTeX →",
        "notes_title": "Notes", "notes_dek": "Working notes, half-formed thoughts and small tools made along the way.",
        "notes_empty": "The notebook is still empty. Research notes, reading lists and small essays on voice and perception will be filed here.",
        "tools": "Small tools",
        "about_title": "About", "interests": "Research interests", "position": "Position",
        "contact_title": "Contact", "contact_dek": "Questions about the work, collaborations, or a voice you would like to talk about.",
        "email": "Email", "github": "GitHub", "orcid": "ORCID", "lab": "Lab", "lab_name": "Takamichi Laboratory, Keio University", "based": "Based in",
        "foot_art": "Sleeves are drawn with code from each project’s idea — concept art, not data.",
        "updated": "Last updated {x}",
        "project_page": "Project page →", "bibtex": "BibTeX", "copy": "Copy", "translated": "translated title",
        "crumbs": "← Discography", "art_note": "Sleeve: concept art, not data.",
        "nodes": "Related curiosity nodes", "trace": "Trace this record on the map →",
        "rq": "Research question", "toc": "On this page",
        "toc_items": {"question": "Question", "motivation": "Motivation", "method": "Method", "findings": "Key findings",
                      "figures": "Figures", "audio": "Audio", "next": "Open questions", "materials": "Paper & materials",
                      "bibtex": "BibTeX", "related": "Related records"},
        "procedure": "Procedure, simplified.",
        "design_head": ["Group", "Block 1", "Block 2", "Separates"],
        "related": "Related records",
        "table": "Show values as a table", "values_below": "Values are listed in the table below.",
        "dot_head": ["Rating", "β (playback − imagery)", "95% CI"], "not_reported": "not reported",
        "axis_lo": "← lower in playback", "axis_hi": "higher in playback →",
        "item": "Item",
        "pubpage_dek": "A plain list for quick reference. <span class=\"me\">Underlined</span> = me. Each entry links to its project page in the <a href=\"{home}#discography\">Discography</a>.",
        "also": "Also on <a href=\"{orcid}\" rel=\"noopener\">ORCID</a>.",
        "groups": {"international": "International conferences", "domestic": "Domestic conferences and workshops (in Japanese)"},
        "nf_kicker": "404", "nf_title": "This track isn’t on the record.",
        "nf_body": "The page you were looking for doesn’t exist. Try the <a href=\"{home}#curiosity\">curiosity map</a> or the <a href=\"{home}#discography\">discography</a>.",
        "months": ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."],
    },
    "ja": {
        "skip": "本文へ移動",
        "nav": [("問いの地図", "#curiosity"), ("ディスコグラフィ", "#discography"), ("業績", "publications/"),
                ("ノート", "#notes"), ("プロフィール", "#about"), ("連絡先", "#contact")],
        "switch": "English", "switch_lang": "en", "switch_label": "English version",
        "title_home": "福田 航希 — 音声科学 × HCI",
        "paths": [("問いの地図を歩く", "研究の根にある問いのつながり", "#curiosity"),
                  ("研究を見る", "{n}枚のレコード（{yr}）", "#discography")],
        "triad_cap": "三つの入り口",
        "map_title": "問いの地図",
        "map_dek": "論文の一覧ではなく，その下にある問いの地図です．言葉を選ぶと，その言葉が抱える問いと，そこから生まれた研究が表示されます．",
        "map_aria": "問いの地図．概念と研究レコードのネットワークです．Tab か矢印キーで移動，Enter で選択，Esc で解除します．",
        "panel_kicker": "地図の読み方",
        "panel_title": "どこからでも．",
        "panel_lead": "それぞれの言葉は，私が何度も立ち返る問いです．棚に並ぶ四角はレコード，つまり完成した研究で，糸はそれがどの問いに触れているかを示しています．",
        "lg": ["中心となる概念", "概念", "レコード"],
        "panel_hint": "ホバーでつながりをたどり，クリックか Enter で開きます．矢印キーで移動し，Esc で元に戻ります．",
        "core concept": "中心となる概念", "concept": "概念", "record": "研究レコード",
        "disc_title": "リサーチ・ディスコグラフィ",
        "disc_dek": "研究をレコードとして並べました．ジャケットは各研究のアイデアから描いたもので，データではなくコンセプトアートです．レコードを開くと詳しいページに移ります．",
        "filter_aria": "レコードの絞り込み", "theme": "テーマ", "year": "年", "view": "表示", "sleeves": "ジャケット", "list": "リスト",
        "clear": "解除", "empty": "条件に合うレコードはありません．", "reset": "絞り込みを解除",
        "shuffle": "シャッフル", "shuffle_aria": "レコードをランダムに1枚選ぶ", "shuffle_map": "問いをシャッフル",
        "lead": "筆頭著者", "co": "共著",
        "play": "再生", "play_aria": "音声デモを再生：{x}",
        "sleeve_aria": "「{x}」のジャケット（コンセプトアート）",
        "pubs_title": "業績",
        "pubs_dek": "通常の業績一覧です．ここには国際会議の論文を載せています．国内研究会を含む全{n}件は一覧ページにあります．",
        "pubs_more": "すべての業績と BibTeX →",
        "notes_title": "ノート", "notes_dek": "研究メモや考えかけのこと，途中で作った小さな道具．",
        "notes_empty": "ノートはまだ空です．声と知覚についての研究メモや読書リスト，短い文章をここに置いていきます．",
        "tools": "小さな道具",
        "about_title": "プロフィール", "interests": "研究関心", "position": "所属",
        "contact_title": "連絡先", "contact_dek": "研究についての質問や共同研究の相談など，お気軽にどうぞ．",
        "email": "メール", "github": "GitHub", "orcid": "ORCID", "lab": "研究室", "lab_name": "慶應義塾大学 高道研究室", "based": "拠点",
        "foot_art": "ジャケットは各研究のアイデアからコードで描いたコンセプトアートで，データではありません．",
        "updated": "最終更新 {x}",
        "project_page": "研究ページ →", "bibtex": "BibTeX", "copy": "コピー", "translated": "英訳",
        "crumbs": "← ディスコグラフィ", "art_note": "ジャケットはコンセプトアートで，データではありません．",
        "nodes": "関連する問い", "trace": "このレコードを地図でたどる →",
        "rq": "研究上の問い", "toc": "このページの内容",
        "toc_items": {"question": "問い", "motivation": "背景", "method": "方法", "findings": "主な結果",
                      "figures": "図", "audio": "音声", "next": "残された問い", "materials": "論文と資料",
                      "bibtex": "BibTeX", "related": "関連するレコード"},
        "procedure": "手順の概略．",
        "design_head": ["群", "ブロック1", "ブロック2", "推定するもの"],
        "related": "関連するレコード",
        "table": "表で数値を見る", "values_below": "数値は下の表にあります．",
        "dot_head": ["評価項目", "β（再生 − 想像）", "95% 信頼区間"], "not_reported": "記載なし",
        "axis_lo": "← 再生のほうが低い", "axis_hi": "再生のほうが高い →",
        "item": "項目",
        "pubpage_dek": "すぐに参照できる通常の一覧です．<span class=\"me\">下線</span>が本人です．各項目から<a href=\"{home}#discography\">ディスコグラフィ</a>の研究ページに移動できます．",
        "also": "<a href=\"{orcid}\" rel=\"noopener\">ORCID</a> にも掲載しています．",
        "groups": {"international": "国際会議", "domestic": "国内会議・研究会"},
        "nf_kicker": "404", "nf_title": "この曲は収録されていません．",
        "nf_body": "お探しのページは見つかりませんでした．<a href=\"{home}#curiosity\">問いの地図</a>か<a href=\"{home}#discography\">ディスコグラフィ</a>からどうぞ．",
    },
}


def t(key, **kw):
    v = UI[LANG][key]
    return v.format(**kw) if kw and isinstance(v, str) else v


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def merge(base, over):
    if isinstance(base, dict) and isinstance(over, dict):
        out = dict(base)
        for k, v in over.items():
            out[k] = merge(base[k], v) if k in base else v
        return out
    if (isinstance(base, list) and isinstance(over, list) and len(base) == len(over) and base
            and all(isinstance(x, dict) for x in base + over)):
        return [merge(b, o) for b, o in zip(base, over)]
    return over


def localize(lang):
    d = copy.deepcopy(EN)
    d["theme_labels"] = {x: x for x in d["themes"]}
    if lang == "en":
        return d
    o = JA
    d["person"] = merge(d["person"], o.get("person", {}))
    d["about"] = merge(d["about"], o.get("about", {}))
    d["concepts"] = [merge(c, o.get("concepts", {}).get(c["id"], {})) for c in d["concepts"]]
    d["projects"] = [merge(p, o.get("projects", {}).get(p["slug"], {})) for p in d["projects"]]
    d["publications"] = [merge(p, o.get("publications", {}).get(p["id"], {})) for p in d["publications"]]
    d["theme_labels"].update(o.get("themes", {}))
    for tl in d["tools"]:
        tl["desc"] = o.get("tools", {}).get(tl["name"], tl["desc"])
    return d


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def concept(cid):
    return next(c for c in DATA["concepts"] if c["id"] == cid)


def pub(pid):
    return next(p for p in DATA["publications"] if p["id"] == pid)


def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def fmt_date(s):
    m = re.fullmatch(r"(\d{4})年(\d{1,2})月", s)
    if m and LANG == "en":
        return f'{UI["en"]["months"][int(m[2]) - 1]} {m[1]}'
    m = re.fullmatch(r"([A-Z][a-z]{2,3})\.? (\d{4})", s)
    if m and LANG == "ja":
        mon = [x.rstrip(".") for x in UI["en"]["months"]].index(m[1]) + 1
        return f"{m[2]}年{mon}月"
    if LANG == "ja" and re.fullmatch(r"\d{4}", s):
        return f"{s}年"
    return s


def jacket(p, attrs="", label=True):
    inner = JACKETS[p["slug"]](p)
    aria = f'role="img" aria-label="{esc(t("sleeve_aria", x=p["title"]))}"' if label else 'aria-hidden="true" focusable="false"'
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
        return off, 9 if big else 6, "start"
    if lp == "l":
        return -off, 9 if big else 6, "end"
    if lp == "t":
        return 0, -off + (-2 if big else 2), "middle"
    if lp == "b":
        return 0, off + (18 if big else 11), "middle"
    if lp == "bl":
        return -10, 36, "end"
    return off, 6, "start"


def curve(a, b, i):
    (x1, y1), (x2, y2) = a, b
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    k = 0.07 * (1 if i % 2 else -1)
    cx, cy = mx - dy * k, my + dx * k
    return f"M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}"


def map_svg():
    shelf = shelf_positions()
    out = [f'<svg class="map__svg" viewBox="0 0 {MAP_W} {MAP_H}" role="group" aria-label="{esc(t("map_aria"))}">',
           '<g class="edges" aria-hidden="true">']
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
        kind = t("core concept") if c["kind"] == "core" else t("concept")
        r = 7 if c["kind"] == "core" else 4.5
        out.append(
            f'<g class="node node--{c["kind"]}" data-id="{c["id"]}" tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="{esc(c.get("full", c["label"]))}, {kind}" transform="translate({c["x"]} {c["y"]})">'
            f'<circle class="node__hit" r="24"/><circle class="node__ring" r="{r + 7}"/><circle class="node__dot" r="{r}"/>'
            f'<text class="node__label" x="{lx}" y="{ly}" text-anchor="{anchor}">{esc(c["label"])}</text></g>')
    for p in DATA["projects"]:
        px = shelf[p["slug"]]
        y = SHELF_Y - SLEEVE / 2 - 2
        h = SLEEVE / 2
        out.append(
            f'<g class="node node--project" data-id="{p["slug"]}" tabindex="0" role="button" aria-pressed="false" '
            f'aria-label="{esc(p["title"])}, {t("record")} {esc(p["cat"])}" transform="translate({px:.1f} {y:.1f})">'
            f'<rect class="node__hit" x="{-h - 14}" y="{-h - 12}" width="{SLEEVE + 28}" height="{SLEEVE + 46}"/>'
            f'<rect class="node__ring" x="{-h - 6}" y="{-h - 6}" width="{SLEEVE + 12}" height="{SLEEVE + 12}"/>'
            + jacket(p, f'x="{-h}" y="{-h}" width="{SLEEVE}" height="{SLEEVE}" class="node__sleeve"', label=False)
            + f'<text class="node__label" x="0" y="{h + 24}" text-anchor="middle">{esc(p["short"])}</text></g>')
    out.append("</g></svg>")
    return "".join(out)


def related_projects(cid):
    return [p for p in DATA["projects"] if cid in p["concepts"]]


def map_list(home):
    """Hierarchical outline used on small screens."""
    out = ['<div class="map-list">']
    for i, core in enumerate([c for c in DATA["concepts"] if c["kind"] == "core"]):
        out.append(f'<details class="map-list__core"{" open" if i == 0 else ""}><summary><span class="map-list__name">{esc(core["label"])}</span>'
                   f'<span class="map-list__q">{esc(core["question"])}</span></summary><ul>')
        for c in [c for c in DATA["concepts"] if c.get("group") == core["id"]]:
            links = "".join(f'<li><a href="{home}projects/{p["slug"]}/">{esc(p["title"])}</a></li>' for p in related_projects(c["id"]))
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
    parts = [f'<span class="me">{esc(n)}</span>' if n.rstrip("*") in ME else esc(n) for n in names]
    sep = "，" if any(re.search(r"[぀-ヿ一-鿿]", n) for n in names) else ", "
    return sep.join(parts)


def ext_links(links, cls="links"):
    if not links:
        return ""
    items = "".join(f'<li><a href="{esc(l["url"])}" rel="noopener">{esc(l["label"])}<span class="ext" aria-hidden="true">↗</span></a></li>' for l in links)
    return f'<ul class="{cls}">{items}</ul>'


SHUFFLE_ICON = ('<svg class="shuffle__icon" viewBox="0 0 20 20" width="16" height="16" aria-hidden="true" focusable="false">'
                '<path d="M2 6h3c2.5 0 3.5 1.5 5 4s2.5 4 5 4h3M2 14h3c1.4 0 2.3-.5 3-1.3M12 7.3c.7-.8 1.6-1.3 3-1.3h3'
                'M16 3.5 18.5 6 16 8.5M16 11.5 18.5 14 16 16.5"/></svg>')


def shuffle_button(cls, label, aria=None):
    a = f' aria-label="{esc(aria)}"' if aria else ""
    return f'<button class="shuffle {cls}" type="button"{a}>{SHUFFLE_ICON}<span>{esc(label)}</span></button>'


def record_html(p, home, heading="h3"):
    themes = " ".join(slugify(x) for x in p["themes"])
    tags = " · ".join(esc(DATA["theme_labels"][x]) for x in p["themes"])
    url = f"{home}projects/{p['slug']}/"
    role = t("lead") if p["role"] == "lead" else t("co")
    audio = ""
    if p.get("audio"):
        a = p["audio"][0]
        audio = f'<button class="record__play" type="button" data-src="{esc(home + a["src"])}" aria-label="{esc(t("play_aria", x=a["label"]))}">▶ {t("play")}</button>'
    return (
        f'<li class="record" data-slug="{p["slug"]}" data-year="{p["year"]}" data-themes="{themes}" data-concepts="{" ".join(p["concepts"])}" data-role="{p["role"]}">'
        f'<article class="record__inner">'
        f'<a class="record__art" href="{url}" tabindex="-1" aria-hidden="true">'
        f'<span class="record__disc" style="--label:{p["palette"]["label"]}"><span class="record__spin"></span></span>'
        f'<span class="record__sleeve">{jacket(p, label=False)}</span></a>'
        f'<div class="record__meta">'
        f'<p class="record__cat mono"><span>{esc(p["cat"])}</span><span>{p["year"]}</span><span>{esc(p["venue_short"])}</span></p>'
        f'<{heading} class="record__title"><a href="{url}">{esc(p["title"])}</a></{heading}>'
        f'<p class="record__line">{esc(p["oneliner"])}</p>'
        f'<p class="record__tags">{role} · {tags}</p>'
        f'{audio}'
        + ext_links(p["links"][:3], "record__links mono")
        + "</div></article></li>")


def pub_entry(pb, home, show_project=True):
    dom = pb["group"] == "domestic"
    title = f'<span class="pub__title" lang="{"ja" if dom else "en"}">{esc(pb["title"])}</span>'
    title_en = ""
    if pb.get("title_en") and LANG == "en":
        title_en = f'<span class="pub__title-en">{esc(pb["title_en"])} <span class="muted">({t("translated")})</span></span>'
    venue = esc(pb["venue"])
    if pb.get("venue_en") and LANG == "en":
        venue += f' <span class="muted">· {esc(pb["venue_en"])}</span>'
    detail = f', {esc(pb["detail"])}' if pb.get("detail") else ""
    note = f'<span class="pub__note">{esc(pb["note"])}</span>' if pb.get("note") else ""
    proj = f'<li><a class="pub__project" href="{home}projects/{pb["project"]}/">{t("project_page")}</a></li>' if show_project and pb.get("project") else ""
    link_items = "".join(f'<li><a href="{esc(l["url"])}" rel="noopener">{esc(l["label"])}<span class="ext" aria-hidden="true">↗</span></a></li>' for l in pb.get("links", []))
    bib_id = f'bib-{pb["id"]}'
    return (
        f'<li class="pub" id="{esc(pb["id"])}">'
        f'<p class="pub__authors">{authors_html(pb["authors"])}</p>'
        f'<p class="pub__head">{title}{title_en}</p>'
        f'<p class="pub__venue">{venue}{detail}, <span class="mono">{esc(fmt_date(pb["date"]))}</span>{note}</p>'
        f'<ul class="pub__links mono">{proj}{link_items}'
        f'<li><button class="bib-toggle" type="button" aria-expanded="false" aria-controls="{bib_id}">{t("bibtex")}</button></li></ul>'
        f'<div class="bib" id="{bib_id}" hidden><pre><code>{esc(pb["bibtex"])}</code></pre>'
        f'<button class="copy" type="button" data-copy="#{bib_id} code">{t("copy")}</button></div></li>')


# ---------------------------------------------------------------------------
# Charts (values reported in the papers only)
# ---------------------------------------------------------------------------

def chart_dotplot(cd, accent):
    rows = cd["rows"]
    W, left, right, top, rh = 640, 132, 36, 14, 34
    H = top + rh * len(rows) + 48
    lo, hi = -0.7, 0.7

    def X(v):
        return left + (v - lo) / (hi - lo) * (W - left - right)

    o = [f'<svg viewBox="0 0 {W} {H}" class="chart__svg" role="img" aria-label="{esc(cd["title"])}. {esc(t("values_below"))}">']
    for tv in (-0.6, -0.3, 0, 0.3, 0.6):
        x = X(tv)
        o.append(f'<line class="{"axis-zero" if tv == 0 else "grid"}" x1="{x:.1f}" y1="{top - 4}" x2="{x:.1f}" y2="{top + rh * len(rows)}"/>')
        lab = "0" if tv == 0 else f"{tv:+.1f}"
        o.append(f'<text class="tick" x="{x:.1f}" y="{top + rh * len(rows) + 18}" text-anchor="middle">{lab}</text>')
    o.append(f'<text class="axis-note" x="{X(-0.05):.1f}" y="{H - 6}" text-anchor="end">{esc(cd.get("axis_lo", t("axis_lo")))}</text>')
    o.append(f'<text class="axis-note" x="{X(0.05):.1f}" y="{H - 6}">{esc(cd.get("axis_hi", t("axis_hi")))}</text>')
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
    h = t("dot_head")
    body = "".join(
        f'<tr><th scope="row">{esc(r["label"])}</th><td>{"—" if r.get("b") is None else f"{r["b"]:.3f}"}</td>'
        f'<td>{f"[{r["lo"]:.3f}, {r["hi"]:.3f}]" if r.get("lo") is not None else t("not_reported")}</td></tr>' for r in rows)
    return _figure(cd, "".join(o), f'<table><thead><tr><th scope="col">{h[0]}</th><th scope="col">{h[1]}</th><th scope="col">{h[2]}</th></tr></thead><tbody>{body}</tbody></table>')


def _wrap(label, width):
    if len(label) <= width:
        return [label]
    cut = label.rfind(" ", 0, width)
    if cut < 0:  # no spaces (Japanese): split in the middle
        cut = math.ceil(len(label) / 2)
        return [label[:cut], label[cut:]]
    return [label[:cut], label[cut + 1:]]


def chart_dumbbell(cd, accent):
    rows = cd["rows"]
    W, left, right, top, rh = 680, 236, 64, 10, 50
    H = top + rh * len(rows) + 34
    wrap = 26 if LANG == "en" else 15

    def X(v):
        return left + (v - 1) / 6 * (W - left - right)

    sa, sb = cd["series"]
    o = [f'<svg viewBox="0 0 {W} {H}" class="chart__svg" role="img" aria-label="{esc(cd["title"])}. {esc(t("values_below"))}">']
    for tv in range(1, 8):
        x = X(tv)
        o.append(f'<line class="grid" x1="{x:.1f}" y1="{top}" x2="{x:.1f}" y2="{top + rh * len(rows)}"/>')
        o.append(f'<text class="tick" x="{x:.1f}" y="{top + rh * len(rows) + 18}" text-anchor="middle">{tv}</text>')
    o.append(f'<text class="tick" x="{W - 6}" y="{top + 10}" text-anchor="end">p</text>')
    for i, r in enumerate(rows):
        y = top + rh * i + rh / 2
        lines = _wrap(r["label"], wrap)
        for j, ln in enumerate(lines):
            dy = (j - (len(lines) - 1) / 2) * 16 + 4
            o.append(f'<text class="row-label" x="{left - 18}" y="{y + dy:.1f}" text-anchor="end">{esc(ln)}</text>')
        o.append(f'<line class="link" x1="{X(r["b"]):.1f}" y1="{y:.1f}" x2="{X(r["a"]):.1f}" y2="{y:.1f}"/>')
        tb, ta = f'{sb["label"]}: {r["b"]:.2f}', f'{sa["label"]}: {r["a"]:.2f}'
        o.append(f'<g class="tip" tabindex="0" data-tip="{esc(tb)}" aria-label="{esc(r["label"])}: {esc(tb)}"><circle class="hit" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="14"/>'
                 f'<circle class="dot dot--hollow" cx="{X(r["b"]):.1f}" cy="{y:.1f}" r="5.5"/></g>')
        o.append(f'<g class="tip" tabindex="0" data-tip="{esc(ta)}" aria-label="{esc(r["label"])}: {esc(ta)}"><circle class="hit" cx="{X(r["a"]):.1f}" cy="{y:.1f}" r="14"/>'
                 f'<circle class="dot" cx="{X(r["a"]):.1f}" cy="{y:.1f}" r="6" style="fill:{accent}"/></g>')
        o.append(f'<text class="pval{" pval--sig" if float(r["p"]) < 0.05 else ""}" x="{W - 6}" y="{y + 4:.1f}" text-anchor="end">{esc(r["p"])}</text>')
    o.append("</svg>")
    legend = (f'<ul class="legend"><li><span class="key key--fill" style="background:{accent}"></span>{esc(sa["label"])} (n = {sa["n"]})</li>'
              f'<li><span class="key key--hollow"></span>{esc(sb["label"])} (n = {sb["n"]})</li></ul>')
    body = "".join(f'<tr><th scope="row">{esc(r["label"])}</th><td>{r["a"]:.2f}</td><td>{r["b"]:.2f}</td><td>{esc(r["p"])}</td></tr>' for r in rows)
    return _figure(cd, legend + "".join(o), f'<table><thead><tr><th scope="col">{t("item")}</th><th scope="col">{esc(sa["label"])}</th><th scope="col">{esc(sb["label"])}</th><th scope="col">p</th></tr></thead><tbody>{body}</tbody></table>')


def _figure(cd, plot, table):
    return (f'<figure class="chart"><div class="chart__head"><p class="chart__title">{esc(cd["title"])}</p>'
            f'<p class="chart__sub">{esc(cd["subtitle"])}</p></div>'
            f'<div class="chart__scroll">{plot}</div>'
            f'<details class="chart__table"><summary>{t("table")}</summary>{table}</details>'
            f'<figcaption class="chart__source">{esc(cd["source"])}</figcaption></figure>')


# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------

def fonts():
    fam = ("family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans+JP:wght@400;500"
           "&family=IBM+Plex+Sans:ital,wght@0,400;0,500;0,600;1,400"
           "&family=Newsreader:ital,opsz,wght@0,6..72,300..600;1,6..72,300..600")
    if LANG == "ja":
        fam += "&family=Shippori+Mincho:wght@400;500;600"
    return ('<link rel="preconnect" href="https://fonts.googleapis.com">'
            '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{fam}&display=swap">')


def shell(*, title, desc, body, path, depth, current=None):
    """path: page path below the language prefix ('' for home)."""
    root = "../" * (depth + (1 if LANG == "ja" else 0)) if depth >= 0 else "/"
    home = root + LANGS[LANG] if depth >= 0 else "/" + LANGS[LANG]
    nav = []
    for label, href in t("nav"):
        url = href if (href.startswith("#") and depth == 0) else home + href
        cur = ' aria-current="page"' if current == href else ""
        nav.append(f'<li><a href="{url}"{cur}>{label}</a></li>')
    other = "ja" if LANG == "en" else "en"
    other_url = (root + LANGS[other] + path) if depth >= 0 else "/" + LANGS[other]
    lang_link = (f'<a class="lang-switch" href="{other_url}" hreflang="{other}" lang="{other}" '
                 f'aria-label="{t("switch_label")}">{t("switch")}</a>')
    alts = "".join(f'<link rel="alternate" hreflang="{lg}" href="{SITE}{pre}{path}">' for lg, pre in LANGS.items())
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{path}">'
    canonical = SITE + LANGS[LANG] + path
    year = re.search(r"\d{4}", P["updated"])[0]
    return f"""<!doctype html>
<html lang="{LANG}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="author" content="{esc(P['name'])}">
<link rel="canonical" href="{canonical}">
{alts}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{'ja_JP' if LANG == 'ja' else 'en_US'}">
<meta name="theme-color" content="#F5F3ED">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
{fonts()}
<link rel="stylesheet" href="{root}assets/css/site.css">
</head>
<body>
<a class="skip" href="#main">{t('skip')}</a>
<header class="masthead">
  <div class="masthead__inner">
    <a class="masthead__name" href="{home or './'}">{esc(P['name'] if LANG == 'en' else P['name_ja'])}</a>
    <nav class="nav" aria-label="Primary"><ul>{''.join(nav)}</ul></nav>
    {lang_link}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="colophon">
  <div class="wrap colophon__inner">
    <p>© {year} {esc(P['name'])} · <span lang="ja">{esc(P['name_ja'])}</span></p>
    <p>{t('foot_art')}</p>
    <p>{esc(t('updated', x=P['updated']))}</p>
  </div>
</footer>
<div class="tooltip" role="status" aria-live="polite" hidden></div>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
"""


def section_head(title, dek, sid):
    return (f'<header class="section__head"><h2 class="section__title" id="{sid}-title">{title}</h2>'
            f'<p class="section__dek">{dek}</p></header>')


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def triad(home):
    pts = {"voice": (40, 150), "self": (150, 30), "human": (260, 150)}
    o = ['<svg class="triad__svg" viewBox="0 0 300 190" aria-hidden="true" focusable="false">']
    keys = list(pts)
    for i in range(3):
        o.append(f'<path d="{curve(pts[keys[i]], pts[keys[(i + 1) % 3]], i)}" class="triad__edge"/>')
    # a few faint offshoots: the rest of the map, implied
    for (x, y), (dx, dy) in [((40, 150), (-30, -40)), ((150, 30), (60, -22)), ((260, 150), (34, -46)), ((150, 30), (-62, -14))]:
        o.append(f'<path d="M{x},{y} q{dx * .5},{dy * .2} {dx},{dy}" class="triad__twig"/><circle cx="{x + dx}" cy="{y + dy}" r="2.5" class="triad__bud"/>')
    for x, y in pts.values():
        o.append(f'<circle cx="{x}" cy="{y}" r="5.5" class="triad__dot"/>')
    o.append("</svg>")
    links = "".join(f'<a class="triad__link triad__link--{k}" href="{home}?node={k}#curiosity" data-node="{k}">{esc(concept(k)["label"])}</a>' for k in pts)
    return f'<figure class="triad">{"".join(o)}{links}<figcaption>{t("triad_cap")}</figcaption></figure>'


def index_page():
    home = "" if LANG == "en" else ""
    projects = DATA["projects"]
    years = sorted({p["year"] for p in projects}, reverse=True)
    n = len(projects)
    yr = f"{min(years)}–{max(years)}"
    name_html = "Koki<br>Fukuda" if LANG == "en" else "福田<br>航希"
    side = P["name_ja"] if LANG == "en" else P["name"]
    paths = "".join(
        f'<li><a href="{href}"><span class="paths__title">{esc(a)}</span><span class="paths__desc">{esc(b.format(n=n, yr=yr))}</span>'
        f'<span class="paths__arrow" aria-hidden="true">→</span></a></li>' for a, b, href in t("paths"))

    hero = f"""
<section class="hero wrap" id="home" aria-labelledby="hero-name">
  <div class="hero__top">
    <div class="hero__id">
      <p class="hero__kicker">{esc(P['field'])}</p>
      <div class="hero__namebox">
        <h1 class="hero__name" id="hero-name">{name_html}</h1>
        <p class="hero__side" lang="{'ja' if LANG == 'en' else 'en'}">{esc(side)}</p>
      </div>
    </div>
    {triad(home)}
  </div>
  <div class="hero__grid">
    <p class="hero__question">{esc(P['question'])}</p>
    <div class="hero__intro">
      <p>{esc(P['intro'])}</p>
      <p class="hero__aff">{esc(P['affiliation'])}</p>
    </div>
  </div>
  <ul class="paths">{paths}</ul>
</section>"""

    lg = t("lg")
    default_panel = f"""
<div class="panel__default">
  <p class="panel__kicker">{t('panel_kicker')}</p>
  <p class="panel__title">{t('panel_title')}</p>
  <p class="panel__lead">{t('panel_lead')}</p>
  <ul class="panel__legend">
    <li><span class="lg lg--core"></span>{lg[0]}</li>
    <li><span class="lg lg--concept"></span>{lg[1]}</li>
    <li><span class="lg lg--record"></span>{lg[2]}</li>
  </ul>
  <p class="panel__hint">{t('panel_hint')}</p>
  {shuffle_button('shuffle--map', t('shuffle_map'))}
</div>"""

    curiosity = f"""
<section class="section" id="curiosity" aria-labelledby="curiosity-title">
  <div class="wrap">
    {section_head(t('map_title'), t('map_dek'), 'curiosity')}
    <div class="map" data-map>
      <div class="map__canvas">{map_svg()}</div>
      <aside class="map__panel" aria-live="polite">{default_panel}<div class="panel__content" hidden></div></aside>
    </div>
    {map_list(home)}
  </div>
</section>"""

    theme_chips = "".join(f'<button class="chip" type="button" data-filter="theme" data-value="{slugify(x)}" aria-pressed="false">{esc(DATA["theme_labels"][x])}</button>' for x in DATA["themes"])
    year_chips = "".join(f'<button class="chip" type="button" data-filter="year" data-value="{y}" aria-pressed="false">{y}</button>' for y in years)
    records = "".join(record_html(p, home) for p in sorted(projects, key=lambda p: p["cat"], reverse=True))
    discography = f"""
<section class="section section--disc" id="discography" aria-labelledby="discography-title">
  <div class="wrap">
    {section_head(t('disc_title'), t('disc_dek'), 'discography')}
    <div class="controls" role="region" aria-label="{t('filter_aria')}">
      <div class="filter-group"><span class="filter-group__label">{t('theme')}</span>{theme_chips}</div>
      <div class="filter-group"><span class="filter-group__label">{t('year')}</span>{year_chips}</div>
      <div class="filter-group filter-group--view"><span class="filter-group__label">{t('view')}</span>
        <button class="chip" type="button" data-view="sleeves" aria-pressed="true">{t('sleeves')}</button>
        <button class="chip" type="button" data-view="list" aria-pressed="false">{t('list')}</button>
      </div>
      {shuffle_button('shuffle--crate', t('shuffle'), t('shuffle_aria'))}
    </div>
    <p class="visually-hidden" aria-live="polite" data-now-playing></p>
    <p class="linked" hidden><span class="linked__text"></span> <button class="linked__clear" type="button">{t('clear')}</button></p>
    <ul class="crate" data-view="sleeves">{records}</ul>
    <p class="crate__empty" hidden>{t('empty')} <button class="linked__clear-all" type="button">{t('reset')}</button></p>
  </div>
</section>"""

    intl = [p for p in DATA["publications"] if p["group"] == "international"]
    pubs = f"""
<section class="section section--quiet" id="publications" aria-labelledby="publications-title">
  <div class="wrap">
    {section_head(t('pubs_title'), t('pubs_dek', n=len(DATA['publications'])), 'publications')}
    <ol class="pubs">{''.join(pub_entry(p, home) for p in intl)}</ol>
    <p class="more"><a href="publications/">{t('pubs_more')}</a></p>
  </div>
</section>"""

    tools = "".join(f'<li><a href="{esc(x["url"])}" rel="noopener">{esc(x["name"])}<span class="ext" aria-hidden="true">↗</span></a><span>{esc(x["desc"])}</span></li>' for x in DATA["tools"])
    if DATA["notes"]:
        notes_body = '<ol class="notes">' + "".join(f'<li><a href="{esc(x["url"])}">{esc(x["title"])}</a> <span class="mono muted">{esc(x["date"])}</span></li>' for x in DATA["notes"]) + "</ol>"
    else:
        notes_body = f'<p class="notes__empty">{t("notes_empty")}</p>'
    notes = f"""
<section class="section" id="notes" aria-labelledby="notes-title">
  <div class="wrap">
    {section_head(t('notes_title'), t('notes_dek'), 'notes')}
    <div class="notes-grid">
      <div>{notes_body}</div>
      <div><p class="label">{t('tools')}</p><ul class="tools">{tools}</ul></div>
    </div>
  </div>
</section>"""

    A = DATA["about"]
    bio = "".join(f"<p>{b}</p>" for b in A["bio"])
    bio_ja = f'<p class="about__ja" lang="ja">{esc(A["bio_ja"])}</p>' if LANG == "en" else ""
    interests = "".join(f"<li>{esc(i)}</li>" for i in A["interests"])
    timeline = "".join(f'<li><span class="mono">{esc(x["when"])}</span><span><strong>{esc(x["what"])}</strong><br>{esc(x["where"])}</span></li>' for x in A["timeline"])
    about = f"""
<section class="section" id="about" aria-labelledby="about-title">
  <div class="wrap">
    {section_head(t('about_title'), esc(P['affiliation']), 'about')}
    <div class="about">
      <div class="about__bio prose">{bio}{bio_ja}</div>
      <div class="about__side">
        <p class="label">{t('interests')}</p><ul class="plain">{interests}</ul>
        <p class="label">{t('position')}</p><ul class="timeline">{timeline}</ul>
      </div>
    </div>
  </div>
</section>"""

    contact = f"""
<section class="section" id="contact" aria-labelledby="contact-title">
  <div class="wrap">
    {section_head(t('contact_title'), t('contact_dek'), 'contact')}
    <dl class="contact">
      <div><dt>{t('email')}</dt><dd><a class="js-email" data-u="{esc(P['email_user'])}" data-d="{esc(P['email_domain'])}" href="#contact">{esc(P['email_user'])} [at] {esc(P['email_domain'])}</a></dd></div>
      <div><dt>{t('github')}</dt><dd><a href="{esc(P['github'])}" rel="me noopener">@Clionenene<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt>{t('orcid')}</dt><dd><a href="{esc(P['orcid'])}" rel="me noopener">0009-0001-7164-8379<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt>{t('lab')}</dt><dd><a href="{esc(P['lab'])}" rel="noopener">{t('lab_name')}<span class="ext" aria-hidden="true">↗</span></a></dd></div>
      <div><dt>{t('based')}</dt><dd>{esc(P['location'])}</dd></div>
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
    data_tag = '<script type="application/json" id="site-data">' + json.dumps(site_data, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    return shell(title=t("title_home"),
                 desc=f"{P['name']} ({P['name_ja']}), {P['affiliation']}. {P['intro']}",
                 body=hero + curiosity + discography + pubs + notes + about + contact + data_tag, path="", depth=0)


def project_page(p):
    home = "../../"
    c = p["palette"]
    concepts_links = "".join(f'<li><a href="{home}?node={cid}#curiosity">{esc(concept(cid).get("full", concept(cid)["label"]))}</a></li>' for cid in p["concepts"])
    note = f' <span class="muted">{esc(p["author_note"])}</span>' if p.get("author_note") else ""
    title_ja = f'<p class="project__ja" lang="ja">{esc(p["title_ja"])}</p>' if p.get("title_ja") and LANG == "en" else ""
    acronym = f'<p class="project__acronym">{esc(p["acronym"])}</p>' if p.get("acronym") else ""
    ti = t("toc_items")
    toc = ["question", "motivation", "method", "findings"]
    if p.get("chart"):
        toc.append("figures")
    if p.get("audio"):
        toc.append("audio")
    if p.get("open_questions"):
        toc.append("next")
    toc += ["materials", "bibtex", "related"]

    method_extra = ""
    if p.get("design"):
        d = p["design"]
        dh = t("design_head")
        rows = "".join(f'<tr><th scope="row">{esc(r["group"])}</th><td>{esc(r["b1"])}</td><td aria-hidden="true">→</td><td>{esc(r["b2"])}</td><td class="muted">{esc(r["note"])}</td></tr>' for r in d["rows"])
        method_extra = (f'<figure class="design"><div class="scroll"><table><thead><tr><th scope="col">{dh[0]}</th><th scope="col">{dh[1]}</th><th aria-hidden="true"></th>'
                        f'<th scope="col">{dh[2]}</th><th scope="col">{dh[3]}</th></tr></thead><tbody>{rows}</tbody></table></div>'
                        f'<figcaption>{esc(d["caption"])}</figcaption></figure>')
    elif p.get("steps"):
        steps = "".join(f'<li><span class="flow__no">{i + 1}</span><span class="flow__t">{esc(s["t"])}</span><span class="flow__d">{esc(s["d"])}</span></li>' for i, s in enumerate(p["steps"]))
        method_extra = f'<figure class="flow-fig"><ol class="flow">{steps}</ol><figcaption>{t("procedure")}</figcaption></figure>'

    figures = ""
    if p.get("chart") == "dotplot":
        figures = chart_dotplot(p["chart_data"], "#AD624A")
    elif p.get("chart") == "dumbbell":
        figures = chart_dumbbell(p["chart_data"], "#536B55")
    audio = ""
    if p.get("audio"):
        items = "".join(f'<li><p>{esc(a["label"])}</p><audio controls preload="none" src="{esc(home + a["src"])}"></audio></li>' for a in p["audio"])
        audio = f'<h2 id="audio">{ti["audio"]}</h2><ul class="audio">{items}</ul>'
    oq = f'<h2 id="next">{ti["next"]}</h2><ul class="oq">' + "".join(f"<li>{esc(q)}</li>" for q in p["open_questions"]) + "</ul>" if p.get("open_questions") else ""

    related_pubs = [pub(i) for i in p["pubs"]]
    pubs_html = "".join(pub_entry(pb, home, show_project=False) for pb in related_pubs)

    def overlap(q):
        return len([x for x in set(p["concepts"]) & set(q["concepts"]) if concept(x)["kind"] != "core"])

    others = sorted([q for q in DATA["projects"] if q["slug"] != p["slug"]], key=lambda q: (-overlap(q), q["cat"]))
    rel = [q for q in others if overlap(q) >= 1][:3] or others[:3]

    body = f"""
<article class="project" style="--accent:{c['accent']};--sleeve-bg:{c['bg']}">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{home}#discography">{t('crumbs')}</a><span aria-hidden="true">/</span><span class="mono">{esc(p['cat'])}</span></nav>
    <header class="project__head">
      <div class="project__art">
        <div class="project__sleeve">{jacket(p)}</div>
        <p class="project__art-note">{t('art_note')}</p>
      </div>
      <div class="project__intro">
        <p class="project__meta"><span class="mono">{esc(p['cat'])}</span><span class="mono">{p['year']}</span><span class="mono">{esc(p['venue_short'])}</span><span>{esc(p['role_label'])}</span></p>
        <h1 class="project__title">{esc(p['title'])}</h1>
        <p class="project__subtitle">{esc(p['subtitle'])}</p>
        {title_ja}{acronym}
        <p class="project__authors">{authors_html(p['authors'])}{note}</p>
        <p class="project__venue">{esc(p['venue_full'])}</p>
        {ext_links(p['links'], 'actions')}
        <div class="project__concepts"><p class="label">{t('nodes')}</p><ul class="tags">{concepts_links}</ul>
        <a class="trace" href="{home}?project={p['slug']}#curiosity">{t('trace')}</a></div>
      </div>
    </header>
    <section class="project__question" id="question" aria-labelledby="q-label">
      <p class="label" id="q-label">{t('rq')}</p>
      <p class="project__q">{esc(p['question'])}</p>
    </section>
    <div class="project__body">
      <nav class="toc" aria-label="{t('toc')}"><p>{t('toc')}</p><ol>{''.join(f'<li><a href="#{k}">{ti[k]}</a></li>' for k in toc)}</ol></nav>
      <div class="prose">
        <h2 id="motivation">{ti['motivation']}</h2>
        {''.join(f'<p>{m}</p>' for m in p['motivation'])}
        <h2 id="method">{ti['method']}</h2>
        {''.join(f'<p>{m}</p>' for m in p['method'])}
        {method_extra}
        <h2 id="findings">{ti['findings']}</h2>
        <ol class="findings">{''.join(f'<li>{f}</li>' for f in p['findings'])}</ol>
        {f'<h2 id="figures">{ti["figures"]}</h2>{figures}' if figures else ''}
        {audio}
        {oq}
        <h2 id="materials">{esc(ti['materials'])}</h2>
        <ol class="pubs pubs--compact">{pubs_html}</ol>
        <h2 id="bibtex">{ti['bibtex']}</h2>
        <div class="bib bib--open"><pre><code id="bib-main">{esc(related_pubs[0]['bibtex'])}</code></pre><button class="copy" type="button" data-copy="#bib-main">{t('copy')}</button></div>
      </div>
    </div>
    <section class="related" id="related" aria-labelledby="related-title">
      <h2 id="related-title" class="related__title">{t('related')}</h2>
      <ul class="crate crate--small" data-view="sleeves">{''.join(record_html(q, home) for q in rel)}</ul>
    </section>
  </div>
</article>"""
    return shell(title=f"{p['title']} — {P['name'] if LANG == 'en' else P['name_ja']}", desc=p["oneliner"], body=body,
                 path=f"projects/{p['slug']}/", depth=2, current="#discography")


def publications_page():
    home = "../"
    parts = []
    for g, label in t("groups").items():
        items = [p for p in DATA["publications"] if p["group"] == g]
        parts.append(f'<section class="pubgroup" aria-labelledby="g-{g}"><h2 class="pubgroup__title" id="g-{g}">{label} <span class="muted count">{len(items)}</span></h2>'
                     f'<ol class="pubs">{"".join(pub_entry(p, home) for p in items)}</ol></section>')
    body = f"""
<div class="wrap pubpage">
  <header class="pubpage__head">
    <h1 class="pubpage__title">{t('pubs_title')}</h1>
    <p class="pubpage__dek">{t('pubpage_dek', home=home)}</p>
    <p class="muted">{t('also', orcid=esc(P['orcid']))}</p>
  </header>
  {''.join(parts)}
</div>"""
    return shell(title=f"{t('pubs_title')} — {P['name'] if LANG == 'en' else P['name_ja']}",
                 desc=f"{t('pubs_title')}: {P['name']} ({P['name_ja']}).", body=body, path="publications/", depth=1, current="publications/")


def not_found_page():
    home = "/" + LANGS[LANG]
    body = f"""
<div class="wrap notfound">
  <p class="label">{t('nf_kicker')}</p>
  <h1 class="pubpage__title">{t('nf_title')}</h1>
  <p>{t('nf_body', home=home)}</p>
</div>"""
    return shell(title=f"404 — {P['name']}", desc="Page not found.", body=body, path="404.html", depth=-1)


def build_lang(lang):
    global DATA, P, LANG
    LANG = lang
    DATA = localize(lang)
    P = DATA["person"]
    base = ROOT / LANGS[lang] if LANGS[lang] else ROOT
    out = {base / "index.html": index_page(), base / "publications" / "index.html": publications_page()}
    if lang == "en":
        out[ROOT / "404.html"] = not_found_page()
    for p in DATA["projects"]:
        out[base / "projects" / p["slug"] / "index.html"] = project_page(p)
    return out


def main():
    for lang in LANGS:
        for path, text in build_lang(lang).items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
            print("wrote", path.relative_to(ROOT))


if __name__ == "__main__":
    main()

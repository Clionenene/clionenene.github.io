# clionenene.github.io

Personal site of Koki Fukuda (福田 航希) — speech science × HCI, Takamichi Lab, Keio University.
Live at <https://clionenene.github.io/>.

*An academic portfolio meets an independent record store*: a **Curiosity Map** of research
questions, a **Research Discography** of projects (each with a sleeve drawn in code), and a plain
**Publications** list. The map and the discography are linked both ways.

## Editing

All content lives in [`data/site.json`](data/site.json) (English). Japanese text lives in
[`data/ja.json`](data/ja.json), keyed by concept id / project slug / publication id; anything not
translated there falls back to English. English pages are built at `/`, Japanese pages at `/ja/`,
and every page links to its counterpart. Edit, then rebuild:

```sh
python scripts/build.py      # Python 3.12+, standard library only
```

This regenerates `index.html`, `publications/`, `projects/<slug>/`, the same under `ja/`, and `404.html`. Commit the
generated files too — GitHub Pages serves them as they are (no Jekyll; see `.nojekyll`).

| To… | Edit in `data/site.json` |
|---|---|
| Add a paper | `publications` (and link it from a project's `pubs`) |
| Add a project / record | `projects` — needs a sleeve function in `JACKETS` in `scripts/sleeves.py` |
| Change a question on the map | `concepts[].question` / `lead` |
| Move a node | `concepts[].x`, `y` (map is 1000 × 720), label side `lp`: `r`, `l`, `t`, `b`, `bl` |
| Connect ideas | `edges`; a project's links come from its `concepts` |
| Add an audio demo | `projects[].audio: [{ "label": "…", "src": "assets/audio/…" }]` — a play control appears only when this is filled |
| Add a note | `notes: [{ "title": "…", "url": "…", "date": "…" }]` |

Only publish work that is already public. Sleeve artwork is concept art, never data; charts on
project pages use values reported in the papers.

## Preview locally

```sh
python -m http.server 8000
```

Then open <http://localhost:8000/>.

## Files

- `assets/css/site.css` — design system (paper, ink, three accents; Newsreader / IBM Plex)
- `assets/js/site.js` — map tracing & selection, discography filters and linking, shuffle (records and questions), BibTeX copy, chart tooltips
- `scripts/build.py` — generator (both languages), map layout, charts
- `scripts/sleeves.py` — record sleeve artwork

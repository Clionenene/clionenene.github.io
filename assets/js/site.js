/* Koki Fukuda — site behaviour. No dependencies.
   Curiosity map  <->  Discography are wired together here. */
(() => {
  "use strict";
  const $ = (s, el = document) => el.querySelector(s);
  const JA = document.documentElement.lang === "ja";
  const T = JA ? {
    copied: "コピーしました", manual: "選択してコピー", pause: "❚❚ 一時停止",
    core: "中心となる概念", concept: "概念", connected: "つながる問い", related: "関連する研究",
    show: "ディスコグラフィで見る ↓", reset: "地図を元に戻す", open: "研究ページを開く →",
    record: "レコード", touches: "このレコードが触れる問い",
    linkedC: (n, x) => `地図から：「${x}」に触れるレコード ${n}枚`, linkedP: (c, x) => `地図から：${c} ${x}`,
    q: (x) => x, nowPlaying: "再生中：",
  } : {
    copied: "Copied", manual: "Select & copy", pause: "❚❚ Pause",
    core: "Core concept", concept: "Concept", connected: "Connected ideas", related: "Related research",
    show: "Show in discography ↓", reset: "Reset map", open: "Open project page →",
    record: "Record", touches: "Touches these ideas",
    linkedC: (n, x) => `Linked from the map: ${n} record${n === 1 ? "" : "s"} touching ${x}`, linkedP: (c, x) => `Linked from the map: ${c} ${x}`,
    q: (x) => `“${x}”`, nowPlaying: "Now playing:",
  };

  const $$ = (s, el = document) => Array.from(el.querySelectorAll(s));
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } },
  };

  /* ---------- masthead ---------- */
  const head = $(".masthead");
  if (head) {
    const onScroll = () => head.classList.toggle("is-scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  /* ---------- email (assembled to keep it away from the simplest scrapers) ---------- */
  $$(".js-email").forEach((a) => {
    const addr = `${a.dataset.u}@${a.dataset.d}`;
    a.href = `mailto:${addr}`;
    a.textContent = addr;
  });

  /* ---------- BibTeX ---------- */
  $$(".bib-toggle").forEach((b) => {
    b.addEventListener("click", () => {
      const box = document.getElementById(b.getAttribute("aria-controls"));
      const open = b.getAttribute("aria-expanded") === "true";
      b.setAttribute("aria-expanded", String(!open));
      box.hidden = open;
    });
  });
  $$(".copy").forEach((b) => {
    b.addEventListener("click", async () => {
      const src = $(b.dataset.copy);
      if (!src) return;
      const text = src.textContent;
      let ok = false;
      try { await navigator.clipboard.writeText(text); ok = true; } catch (e) {
        const r = document.createRange(); r.selectNodeContents(src);
        const s = getSelection(); s.removeAllRanges(); s.addRange(r);
        try { ok = document.execCommand("copy"); } catch (e2) { ok = false; }
        s.removeAllRanges();
      }
      const old = b.textContent;
      b.textContent = ok ? T.copied : T.manual;
      setTimeout(() => { b.textContent = old; }, 1600);
    });
  });

  /* ---------- chart tooltips ---------- */
  const tip = $(".tooltip");
  if (tip) {
    const show = (el) => {
      tip.textContent = el.dataset.tip;
      tip.hidden = false;
      const r = el.getBoundingClientRect();
      const tw = tip.offsetWidth, th = tip.offsetHeight;
      let x = r.left + r.width / 2 - tw / 2;
      x = Math.max(8, Math.min(window.innerWidth - tw - 8, x));
      let y = r.top - th - 8;
      if (y < 8) y = r.bottom + 8;
      tip.style.left = `${x}px`;
      tip.style.top = `${y}px`;
    };
    const hide = () => { tip.hidden = true; };
    $$(".tip[data-tip]").forEach((el) => {
      el.addEventListener("pointerenter", () => show(el));
      el.addEventListener("pointerleave", hide);
      el.addEventListener("focus", () => show(el));
      el.addEventListener("blur", hide);
    });
    window.addEventListener("scroll", hide, { passive: true });
  }

  /* ---------- audio demos (rendered only when a project lists real audio) ---------- */
  let player = null, playing = null;
  $$(".record__play").forEach((b) => {
    const label = b.textContent;
    b.addEventListener("click", () => {
      if (playing === b) { player.pause(); return; }
      if (player) player.pause();
      player = new Audio(b.dataset.src);
      playing = b;
      b.textContent = T.pause;
      player.addEventListener("pause", () => { b.textContent = label; if (playing === b) playing = null; });
      player.addEventListener("ended", () => { b.textContent = label; playing = null; });
      player.play().catch(() => { b.textContent = label; playing = null; });
    });
  });

  /* ---------- language switch keeps your place on the map ---------- */
  $$(".lang-switch").forEach((a) => {
    a.addEventListener("click", () => {
      const u = new URL(a.href, location.href);
      u.search = location.search; u.hash = location.hash;
      a.href = u.toString();
    });
  });

  /* ---------- small screens: the nav scrolls sideways; fade its edge while more is hidden ---------- */
  const navEl = $(".nav");
  if (navEl) {
    const edge = () => navEl.classList.toggle("has-more", navEl.scrollWidth - navEl.clientWidth - navEl.scrollLeft > 4);
    edge();
    navEl.addEventListener("scroll", edge, { passive: true });
    window.addEventListener("resize", edge);
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(edge);
  }

  /* ---------- touch screens: the record nearest the middle of the screen plays ---------- */
  const reduceMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
  if ("IntersectionObserver" in window && matchMedia("(hover: none)").matches) {
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => e.target.closest(".record").classList.toggle("in-view", e.isIntersecting));
    }, { rootMargin: "-30% 0px -30% 0px" });
    $$(".record__art").forEach((a) => io.observe(a));
  }

  /* ---------- deep links: re-align once web fonts have changed the layout ---------- */
  if (location.hash.length > 1 && document.fonts && document.fonts.ready) {
    const target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const startY = window.scrollY;
    if (target) document.fonts.ready.then(() => {
      if (Math.abs(window.scrollY - startY) < 4 || window.scrollY === 0) target.scrollIntoView({ block: "start" });
    });
  }

  /* ---------- data ---------- */
  const dataEl = $("#site-data");
  if (!dataEl) return; // project & publication pages stop here
  const D = JSON.parse(dataEl.textContent);
  const C = new Map(D.concepts.map((c) => [c.id, c]));
  const PR = new Map(D.projects.map((p) => [p.slug, p]));
  const adj = new Map(D.concepts.map((c) => [c.id, new Set()]));
  D.edges.forEach(([a, b]) => { adj.get(a).add(b); adj.get(b).add(a); });

  /* ---------- discography ---------- */
  const crate = $(".crate");
  const records = $$(".crate .record");
  const linked = $(".linked");
  const linkedText = $(".linked__text");
  const empty = $(".crate__empty");
  const filters = { theme: null, year: null };

  function applyFilters() {
    let shown = 0;
    records.forEach((r) => {
      const okT = !filters.theme || r.dataset.themes.split(" ").includes(filters.theme);
      const okY = !filters.year || r.dataset.year === filters.year;
      r.hidden = !(okT && okY);
      if (!r.hidden) shown += 1;
    });
    if (empty) empty.hidden = shown > 0;
  }
  $$(".chip[data-filter]").forEach((b) => {
    b.addEventListener("click", () => {
      const key = b.dataset.filter;
      const val = b.dataset.value;
      filters[key] = filters[key] === val ? null : val;
      $$(`.chip[data-filter="${key}"]`).forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.value === filters[key])));
      applyFilters();
    });
  });
  function resetFilters() {
    filters.theme = null; filters.year = null;
    $$(".chip[data-filter]").forEach((x) => x.setAttribute("aria-pressed", "false"));
    applyFilters();
  }
  const setView = (v) => {
    if (!crate) return;
    crate.dataset.view = v;
    $$(".chip[data-view]").forEach((x) => x.setAttribute("aria-pressed", String(x.dataset.view === v)));
    store.set("kf-view", v);
  };
  $$(".chip[data-view]").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
  const savedView = store.get("kf-view");
  if (savedView === "list" || savedView === "sleeves") setView(savedView);

  function linkRecords(slugs, text) {
    if (!crate) return;
    if (!slugs) {
      crate.classList.remove("is-linking");
      records.forEach((r) => r.classList.remove("is-linked"));
      if (linked) linked.hidden = true;
      return;
    }
    crate.classList.add("is-linking");
    records.forEach((r) => r.classList.toggle("is-linked", slugs.includes(r.dataset.slug)));
    if (linked) { linked.hidden = false; linkedText.textContent = text; }
  }

  /* ---------- curiosity map ---------- */
  const svg = $(".map__svg");
  const panel = $(".map__panel");
  const panelDefault = panel && $(".panel__default", panel);
  const panelContent = panel && $(".panel__content", panel);
  const nodes = svg ? $$(".node", svg) : [];
  const nodeById = new Map(nodes.map((n) => [n.dataset.id, n]));
  const edges = svg ? $$(".edge", svg) : [];
  let selected = null;

  function related(id) {
    const on = new Set([id]);
    const onEdges = new Set();
    if (C.has(id)) {
      adj.get(id).forEach((n) => on.add(n));
      D.projects.forEach((p) => { if (p.concepts.includes(id)) on.add(p.slug); });
      edges.forEach((e) => { if (e.dataset.a === id || e.dataset.b === id) onEdges.add(e); });
    } else if (PR.has(id)) {
      const p = PR.get(id);
      p.concepts.forEach((c) => on.add(c));
      edges.forEach((e) => {
        const a = e.dataset.a, b = e.dataset.b;
        if (a === id) onEdges.add(e);
        else if (C.has(a) && p.concepts.includes(a) && p.concepts.includes(b)) onEdges.add(e);
      });
    }
    return { on, onEdges };
  }

  function trace(id) {
    if (!svg) return;
    if (!id) {
      svg.classList.remove("is-tracing");
      nodes.forEach((n) => n.classList.remove("is-on"));
      edges.forEach((e) => e.classList.remove("is-on"));
      return;
    }
    const { on, onEdges } = related(id);
    svg.classList.add("is-tracing");
    nodes.forEach((n) => n.classList.toggle("is-on", on.has(n.dataset.id)));
    edges.forEach((e) => e.classList.toggle("is-on", onEdges.has(e)));
  }

  const el = (tag, cls, text) => {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  };
  function recordItem(p) {
    const li = el("li");
    const a = el("a");
    a.href = `projects/${p.slug}/`;
    const art = nodeById.get(p.slug) && $("svg", nodeById.get(p.slug));
    if (art) {
      const clone = art.cloneNode(true);
      ["x", "y", "class"].forEach((k) => clone.removeAttribute(k));
      clone.setAttribute("width", "44"); clone.setAttribute("height", "44");
      a.append(clone);
    } else a.append(el("span"));
    const txt = el("span");
    txt.append(el("span", "t", p.title), el("span", "m", `${p.cat} · ${p.year} · ${p.venue}`));
    a.append(txt);
    li.append(a);
    return li;
  }
  function chips(ids) {
    const ul = el("ul", "panel__chips");
    ids.forEach((cid) => {
      const c = C.get(cid);
      const li = el("li");
      const b = el("button", null, c.full || c.label);
      b.type = "button";
      b.addEventListener("click", () => select(cid, { focus: true }));
      li.append(b);
      ul.append(li);
    });
    return ul;
  }
  function actions(extra) {
    const box = el("div", "panel__actions");
    if (extra) box.append(extra);
    const show = el("button", null, T.show);
    show.type = "button";
    show.addEventListener("click", () => document.getElementById("discography").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }));
    const reset = el("button", null, T.reset);
    reset.type = "button";
    reset.addEventListener("click", () => select(null));
    box.append(show, reset);
    const tpl = $(".shuffle--map");
    if (tpl) {
      const again = tpl.cloneNode(true);
      again.addEventListener("click", () => shuffleMap(again));
      box.append(again);
    }
    return box;
  }

  function renderPanel(id) {
    if (!panel) return;
    if (!id) { panelContent.hidden = true; panelDefault.hidden = false; return; }
    panelContent.replaceChildren();
    if (C.has(id)) {
      const c = C.get(id);
      const projs = D.projects.filter((p) => p.concepts.includes(id));
      panelContent.append(
        el("p", "panel__kicker", c.kind === "core" ? T.core : T.concept),
        el("h3", "panel__title", c.full || c.label),
        el("p", "panel__q", T.q(c.question)),
        el("p", "panel__lead", c.lead),
        el("p", "panel__sub", T.connected),
        chips(Array.from(adj.get(id))),
      );
      if (projs.length) {
        const ul = el("ul", "panel__records");
        projs.forEach((p) => ul.append(recordItem(p)));
        panelContent.append(el("p", "panel__sub", `${T.related} · ${projs.length}`), ul);
      }
      panelContent.append(actions());
    } else {
      const p = PR.get(id);
      const open = el("a", null, T.open);
      open.href = `projects/${p.slug}/`;
      panelContent.append(
        el("p", "panel__kicker", `${T.record} ${p.cat} · ${p.year} · ${p.venue}`),
        el("h3", "panel__title", p.title),
        el("p", "panel__q", T.q(p.question)),
        el("p", "panel__lead", p.oneliner),
        el("p", "panel__sub", T.touches),
        chips(p.concepts),
        actions(open),
      );
    }
    panelDefault.hidden = true;
    panelContent.hidden = false;
  }

  function select(id, opts = {}) {
    if (id && !C.has(id) && !PR.has(id)) id = null;
    selected = id;
    nodes.forEach((n) => {
      const on = n.dataset.id === id;
      n.classList.toggle("is-selected", on);
      n.setAttribute("aria-pressed", String(on));
    });
    trace(id);
    renderPanel(id);
    if (!id) linkRecords(null);
    else if (C.has(id)) {
      const c = C.get(id);
      const slugs = D.projects.filter((p) => p.concepts.includes(id)).map((p) => p.slug);
      linkRecords(slugs, T.linkedC(slugs.length, c.full || c.label));
    } else {
      linkRecords([id], T.linkedP(PR.get(id).cat, PR.get(id).title));
    }
    if (opts.focus && id && nodeById.get(id)) nodeById.get(id).focus({ preventScroll: true });
    if (!opts.silent) {
      const url = new URL(location.href);
      url.searchParams.delete("node"); url.searchParams.delete("project");
      if (id) url.searchParams.set(C.has(id) ? "node" : "project", id);
      history.replaceState(null, "", url.pathname + url.search + url.hash);
    }
  }

  if (svg) {
    nodes.forEach((n) => {
      const id = n.dataset.id;
      n.addEventListener("pointerenter", () => trace(id));
      n.addEventListener("pointerleave", () => trace(selected));
      n.addEventListener("focus", () => trace(id));
      n.addEventListener("blur", () => trace(selected));
      n.addEventListener("click", () => select(selected === id ? null : id));
      n.addEventListener("keydown", (ev) => {
        if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); select(selected === id ? null : id); }
        else if (ev.key === "Escape") { select(null); }
        else if (ev.key.startsWith("Arrow")) { ev.preventDefault(); move(id, ev.key); }
      });
    });
    svg.addEventListener("click", (ev) => { if (!ev.target.closest(".node")) select(null); });
    document.addEventListener("keydown", (ev) => { if (ev.key === "Escape" && selected) select(null); });
  }

  const posOf = (id) => {
    if (C.has(id)) { const c = C.get(id); return [c.x, c.y]; }
    return D.shelf[id];
  };
  function move(from, key) {
    const [x0, y0] = posOf(from);
    const dir = { ArrowRight: [1, 0], ArrowLeft: [-1, 0], ArrowDown: [0, 1], ArrowUp: [0, -1] }[key];
    let best = null, bestScore = Infinity;
    nodes.forEach((n) => {
      const id = n.dataset.id;
      if (id === from) return;
      const [x, y] = posOf(id);
      const dx = x - x0, dy = y - y0;
      const along = dx * dir[0] + dy * dir[1];
      if (along <= 4) return;
      const perp = Math.abs(dx * dir[1] - dy * dir[0]);
      const score = along + perp * 2.2;
      if (score < bestScore) { bestScore = score; best = n; }
    });
    if (best) best.focus();
  }

  $$(".linked__clear").forEach((b) => b.addEventListener("click", () => select(null)));
  $$(".linked__clear-all").forEach((b) => b.addEventListener("click", () => { resetFilters(); select(null); }));

  // triad links in the hero: select in place instead of reloading
  $$(".triad__link").forEach((a) => {
    a.addEventListener("click", (ev) => {
      if (!svg || getComputedStyle($(".map")).display === "none") return; // small screens: follow the link to the list
      ev.preventDefault();
      select(a.dataset.node);
      document.getElementById("curiosity").scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
    });
  });

  /* ---------- shuffle ---------- */
  const pick = (list, not) => {
    const pool = list.length > 1 ? list.filter((x) => x !== not) : list;
    return pool[Math.floor(Math.random() * pool.length)];
  };
  const turn = (b) => { b.classList.toggle("is-turning"); };

  // discography: pull a record at random from the ones the filters leave visible
  const nowPlaying = $("[data-now-playing]");
  let playingRec = null;
  $$(".shuffle--crate").forEach((b) => b.addEventListener("click", () => {
    const visible = records.filter((r) => !r.hidden);
    if (!visible.length) return;
    turn(b);
    const r = pick(visible, playingRec);
    records.forEach((x) => x.classList.toggle("is-playing", x === r));
    playingRec = r;
    const p = PR.get(r.dataset.slug);
    if (nowPlaying) nowPlaying.textContent = `${T.nowPlaying} ${p.cat} — ${p.title}`;
    r.scrollIntoView({ block: "center", behavior: reduceMotion() ? "auto" : "smooth" });
  }));

  // map: jump to a question at random
  function shuffleMap(b) {
    turn(b);
    select(pick(D.concepts.map((c) => c.id), selected), { focus: true });
  }
  $$(".shuffle--map").forEach((b) => b.addEventListener("click", () => shuffleMap(b)));

  // arriving from a project page: ?node=… or ?project=…
  const params = new URLSearchParams(location.search);
  const want = params.get("node") || params.get("project");
  if (want) select(want, { silent: true });
})();

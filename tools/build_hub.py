"""Build the site's hub pages from the concept sources.

Run after build_pages.py:   python tools/build_hub.py
Writes:
  quantum-foundations/assets/revise-data.js   all key points, formulas, flashcards and quiz items
  quantum-foundations/revise.html             spaced-repetition flashcards, mixed quiz, formula sheet
  quantum-foundations/exercises.html          every quiz question, page by page
  quantum-foundations/course-map.html         what each page builds on and leads to
  index.html                                  home page
"""
import html, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_pages as B  # noqa: E402

REPO, QF = B.REPO, B.QF
NPAGES = {30: "Thirty", 31: "Thirty-one", 32: "Thirty-two"}.get(len(B.ORDER), str(len(B.ORDER)))


def plain(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def first_sentence(s):
    s = plain(s)
    m = re.match(r"(.+?[.!?])(\s|$)", s)
    return m.group(1) if m else s


def collect():
    pages = []
    for n, slug, part, _ in B.ORDER:
        r = B.read_src(n)
        if not r:
            continue
        meta, body = r
        quiz = []
        m = re.search(r'<script type="application/json" class="quizdata">(.*?)</script>', body, re.S)
        if m:
            quiz = json.loads(m.group(1))
        rv = meta.get("revise", {})
        pages.append({
            "n": n, "folder": f"{n}-{slug}", "part": part, "title": plain(meta["title"]), "th": meta["title"],
            "lede": plain(meta.get("lede", "")), "short": first_sentence(meta.get("lede", "")),
            "points": rv.get("points", []), "formulas": rv.get("formulas", []),
            "cards": meta.get("cards", []), "quiz": quiz,
            "next": [k for k, _ in meta.get("next", [])],
        })
    return pages


FAV = ('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Ccircle cx=%228%22 cy=%228%22 r=%227%22 '
       'fill=%22none%22 stroke=%22%233346c8%22 stroke-width=%222%22/%3E%3Cpath d=%22M8 8L12 3%22 stroke=%22%233346c8%22 stroke-width=%222%22/%3E%3C/svg%3E')


def shell(title, where, assets, root, body, extra_head="", scripts=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="Interactive pages on the maths and ideas of quantum computing, from the unit circle to Shor's algorithm, with built-in revision.">
<link rel="icon" href="{FAV}">
<link rel="stylesheet" href="{assets}ql.css">
<script src="{assets}ql.js"></script>
{extra_head}
</head>
<body data-page="hub">
<div class="bar">
<a class="home" href="{root}">QLL</a>
<span class="where">{where}</span>
<a class="iconbtn" href="{root}search.html" aria-label="Search" style="display:grid;place-items:center;text-decoration:none">⌕</a>
<button class="iconbtn" data-theme-toggle aria-label="Colour theme"></button>
</div>
<main>
{body}
</main>
{scripts}
</body>
</html>
"""


HUB_CSS = """<style>
.hub-list{list-style:none;margin:0;padding:0;background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);overflow:hidden}
.hub-list li+li{border-top:1px solid var(--rule)}
.hub-list a{display:grid;grid-template-columns:2.4rem 1fr;gap:2px 10px;padding:12px 14px;text-decoration:none;color:var(--ink)}
.hub-list a:hover,.hub-list a:focus-visible{background:var(--sunk)}
.hub-list .num{font-family:var(--f-mono);color:var(--muted);font-size:.9rem;padding-top:2px}
.hub-list .t{font-weight:700}
.hub-list .s{grid-column:2;color:var(--muted);font-size:.9rem}
.hub-list .meter{grid-column:2;height:4px;border-radius:2px;background:var(--sunk);overflow:hidden;margin-top:6px}
.hub-list .meter i{display:block;height:100%;background:var(--prob);width:0}
.part-h{display:flex;align-items:baseline;gap:10px;margin-top:8px}
.part-h .letter{font-family:var(--f-head);font-size:1.9rem;line-height:1;color:var(--touch)}
.tools{display:grid;grid-template-columns:repeat(auto-fit,minmax(14rem,1fr));gap:10px}
.tools a{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:12px 14px;text-decoration:none;color:var(--ink)}
.tools a b{display:block}
.tools a span{color:var(--muted);font-size:.9rem}
.tools a:hover{border-color:var(--touch)}
.chips{display:flex;flex-wrap:wrap;gap:6px}
.tabs{display:flex;gap:6px;flex-wrap:wrap;position:sticky;top:52px;z-index:5;background:var(--bg);padding:6px 0}
.panel[hidden]{display:none}
.srs{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:16px;display:flex;flex-direction:column;gap:12px}
.srs .face{min-height:9rem;display:flex;flex-direction:column;justify-content:center;gap:10px;font-size:1.15rem;text-align:center}
.srs .face .a{color:var(--touch);font-weight:700}
.srs .src{font-size:.85rem;color:var(--muted);text-align:center}
.srs .rate{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.srs .rate .btn{border-radius:var(--r);padding:10px 6px}
.stat{display:grid;grid-template-columns:repeat(auto-fit,minmax(9rem,1fr));gap:8px}
.stat div{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:10px 12px}
.stat b{display:block;font-size:1.4rem;font-family:var(--f-head)}
.stat span{color:var(--muted);font-size:.85rem}
.fsheet{display:grid;gap:10px}
.fsheet .fp{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:12px 14px}
.fsheet .fp h3{font-size:1rem;margin:0 0 6px}
.fsheet .fp h3 a{color:var(--ink)}
.fsheet .f{display:flex;flex-direction:column;padding:6px 0;border-top:1px dashed var(--rule)}
.fsheet .f small{color:var(--muted)}
details.sum{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:10px 14px}
details.sum summary{cursor:pointer;font-weight:700}
details.sum ul{margin:8px 0 4px;padding-left:1.2rem}
.mapnode{background:var(--paper);border:1px solid var(--rule);border-radius:var(--r);padding:10px 14px;display:flex;flex-direction:column;gap:4px;scroll-margin-top:70px}
.mapnode.sel{border:2px solid var(--touch)}
.mapnode.pre{border-color:var(--minus);background:color-mix(in srgb,var(--minus) 8%,var(--paper))}
.mapnode.post{border-color:var(--plus);background:color-mix(in srgb,var(--plus) 8%,var(--paper))}
.mapnode .rel{font-size:.88rem;color:var(--muted)}
.mapnode .rel a{margin-right:6px}
.mapgrid{display:grid;gap:8px}
.legend{display:flex;gap:14px;flex-wrap:wrap;font-size:.88rem;color:var(--muted)}
.legend i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px;vertical-align:-1px}
</style>"""


def page_list(pages, part, root):
    rows = "".join(
        f'<li><a href="{root}quantum-foundations/concepts/{p["folder"]}/" data-n="{p["n"]}"><span class="num">{p["n"]}</span>'
        f'<span class="t">{p["th"]}</span><span class="s">{html.escape(p["short"])}</span><span class="meter" aria-hidden="true"><i></i></span></a></li>'
        for p in pages if p["part"] == part)
    return f'<ul class="hub-list">{rows}</ul>'


def build_home(pages):
    parts = "".join(
        f'<section><div class="part-h"><span class="letter">{k}</span><h2 id="part-{k.lower()}">{v}</h2></div>{page_list(pages, k, "")}</section>'
        for k, v in B.PARTS.items())
    nq = sum(len(p["quiz"]) for p in pages)
    nc = sum(len(p["cards"]) for p in pages)
    body = f"""<header class="page">
<h1>Quantum Learning Lab</h1>
<p class="lede">{NPAGES} interactive pages that take you from the unit circle to Shor's algorithm. Learn a topic with animations and worked examples, then come back and revise it in five minutes.</p>
<div class="row" style="display:flex;flex-wrap:wrap;gap:8px;margin-top:6px" id="cta">
<a class="btn primary" href="quantum-foundations/concepts/01-trigonometry/">Start at page 1</a>
<a class="btn" href="quantum-foundations/revise.html" id="due">Revise</a>
</div>
<p id="cont" class="cap" hidden></p>
</header>
<section class="card">
<h2 id="how" style="font-size:1.15rem">How the pages work</h2>
<p><b>Learn</b> mode shows everything: a question to hook you, numbered steps with something to drag or play, a worked example, real uses, common traps and a short quiz. <b>Revise</b> mode (toggle at the top of any page) folds it down to the key ideas, formulas and quiz. The <a href="quantum-foundations/revise.html">revision hub</a> mixes all {nc} flashcards and {nq} questions and schedules what you need to see again.</p>
</section>
{parts}
<section>
<h2 id="tools">Tools</h2>
<div class="tools">
<a href="quantum-foundations/revise.html"><b>Revision hub</b><span>Flashcards that come back when you are about to forget, mixed quizzes, formula sheet.</span></a>
<a href="quantum-foundations/exercises.html"><b>Question bank</b><span>All {nq} questions, page by page.</span></a>
<a href="quantum-foundations/course-map.html"><b>Mind map</b><span>Every page and idea as a tree you can unfold, with threads that join ideas across parts.</span></a>
<a href="search.html"><b>Search</b><span>Find any idea across every page.</span></a>
<a href="quantum-foundations/reference/glossary.html"><b>Glossary</b><span>Every term in plain words.</span></a>
<a href="quantum-foundations/reference/reading-maths-symbols.html"><b>Reading maths symbols</b><span>How to say and read each symbol.</span></a>
<a href="quantum-foundations/reference/qiskit-gates.html"><b>Qiskit gate reference</b><span>Gates, matrices and code side by side.</span></a>
<a href="quantum-foundations/practice/gates-and-algorithms.html"><b>Python practice</b><span>Build gates and algorithms yourself in NumPy (<span style="white-space:nowrap">.ipynb</span> to download).</span></a>
</div>
</section>
<footer class="cap" style="text-align:center">Built as a personal study site. Source on <a href="https://github.com/Sathisha/quantum-learning-lab">GitHub</a>.</footer>"""
    script = """<script>
(() => { const S = QL.store; const last = S.get("last", null); const c = document.getElementById("cont");
  if (last && last.u) { c.hidden = false; c.innerHTML = 'Continue where you left off: <a href="' + last.u + '">page ' + last.n + ' · ' + last.t + '</a>'; }
  const srs = S.get("srs", {}); const now = Date.now(); let due = 0; Object.values(srs).forEach((v) => { if (v.due <= now) due++; });
  document.getElementById("due").textContent = due ? "Revise (" + due + " due)" : "Revise";
  document.querySelectorAll(".hub-list a[data-n]").forEach((a) => { const n = a.dataset.n; let seen = 0, tot = 0; Object.keys(srs).forEach((k) => { if (k.startsWith(n + ":")) { tot++; if (srs[k].box >= 2) seen++; } });
    const qs = Object.keys(localStorage || {}).filter((k) => k.startsWith("ql:q:" + n + ":")); let ok = 0; qs.forEach((k) => { try { if (JSON.parse(localStorage.getItem(k)).last) ok++; } catch (e) {} });
    const frac = Math.min(1, (ok / 6) * 0.5 + (tot ? (seen / tot) * 0.5 : 0)); a.querySelector(".meter i").style.width = (frac * 100) + "%"; if (!frac) a.querySelector(".meter").style.visibility = "hidden"; });
})();
</script>"""
    out = shell("Quantum Learning Lab", "Home", "quantum-foundations/assets/", "./", body, HUB_CSS, script)
    open(os.path.join(REPO, "index.html"), "w", encoding="utf-8").write(out)


def build_data(pages):
    data = {"parts": B.PARTS, "pages": pages}
    open(os.path.join(QF, "assets", "revise-data.js"), "w", encoding="utf-8").write(
        "window.QL_DATA=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")


def build_revise(pages):
    sheet = "".join(
        f'<div class="fp" data-part="{p["part"]}"><h3><a href="concepts/{p["folder"]}/">{p["n"]} · {p["th"]}</a></h3>'
        + "".join(f'<div class="f"><span>{f}</span><small>{s}</small></div>' for f, s in p["formulas"]) + "</div>"
        for p in pages if p["formulas"])
    sums = "".join(
        f'<details class="sum" data-part="{p["part"]}"><summary>{p["n"]} · {p["th"]}</summary><ul>'
        + "".join(f"<li>{pt}</li>" for pt in p["points"]) + f'</ul><a href="concepts/{p["folder"]}/">Open the page</a></details>'
        for p in pages)
    chips = "".join(f'<button class="btn on" data-part="{k}" aria-pressed="true">{k} · {v}</button>' for k, v in B.PARTS.items())
    body = f"""<header class="page">
<h1>Revision hub</h1>
<p class="lede">Ten minutes a day keeps all {NPAGES.lower()} pages fresh. Cards you know come back less often; cards you miss come back soon.</p>
</header>
<div class="chips" id="parts" aria-label="Parts to include">{chips}</div>
<div class="tabs" role="tablist">
<button class="btn on" data-tab="cards">Flashcards</button><button class="btn" data-tab="quiz">Mixed quiz</button><button class="btn" data-tab="sheet">Formula sheet</button><button class="btn" data-tab="sums">Key ideas</button>
</div>
<section class="panel" id="p-cards">
<div class="stat" id="stats"></div>
<div class="srs" id="srs"></div>
<p class="cap">How it works: "Again" brings a card back in this session, "Hard" tomorrow, "Got it" in 1, 3, 7, 16 and then 35 days as you keep getting it. Progress is kept in this browser only.</p>
</section>
<section class="panel" id="p-quiz" hidden>
<div class="row" style="display:flex;flex-wrap:wrap;gap:8px"><button class="btn primary" id="newq">New set of 8</button><button class="btn" id="missq">Only ones I missed</button></div>
<p class="cap" id="qinfo"></p>
<div id="qbox"></div>
</section>
<section class="panel" id="p-sheet" hidden><div class="fsheet">{sheet}</div></section>
<section class="panel" id="p-sums" hidden><div class="fsheet">{sums}</div></section>"""
    script = """<script src="assets/revise-data.js"></script>
<script>
(() => { const S = QL.store, D = window.QL_DATA, el = QL.el || ((t, a = {}, ...k) => { const e = document.createElement(t); Object.entries(a).forEach(([x, v]) => (x === "html" ? (e.innerHTML = v) : e.setAttribute(x, v))); k.flat().forEach((c) => c != null && e.append(c)); return e; });
  const DAY = 864e5, IV = [0, 1, 3, 7, 16, 35];
  let parts = new Set(S.get("rv-parts", Object.keys(D.parts)));
  const chipBox = document.getElementById("parts");
  const syncChips = () => chipBox.querySelectorAll("button").forEach((b) => { const on = parts.has(b.dataset.part); b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); });
  chipBox.addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; const k = b.dataset.part; parts.has(k) ? parts.delete(k) : parts.add(k); if (!parts.size) parts.add(k); S.set("rv-parts", [...parts]); syncChips(); refresh(); });
  document.querySelector(".tabs").addEventListener("click", (e) => { const b = e.target.closest("button"); if (!b) return; document.querySelectorAll(".tabs .btn").forEach((x) => x.classList.toggle("on", x === b)); document.querySelectorAll(".panel").forEach((p) => (p.hidden = p.id !== "p-" + b.dataset.tab)); });
  const allCards = () => D.pages.filter((p) => parts.has(p.part)).flatMap((p) => p.cards.map((c, i) => ({k: p.n + ":" + i, q: c[0], a: c[1], p})));
  let queue = [], cur = null, shown = false, done = 0;
  const srs = () => S.get("srs", {});
  const build = () => { const st = srs(), now = Date.now(), cs = allCards(); const due = cs.filter((c) => st[c.k] && st[c.k].due <= now); const fresh = cs.filter((c) => !st[c.k]);
    queue = due.sort(() => Math.random() - 0.5).concat(fresh.slice(0, Math.max(0, 15 - Math.min(due.length, 15)))); };
  const stats = () => { const st = srs(), cs = allCards(), now = Date.now(); const seen = cs.filter((c) => st[c.k]).length, strong = cs.filter((c) => st[c.k] && st[c.k].box >= 3).length, due = cs.filter((c) => st[c.k] && st[c.k].due <= now).length;
    document.getElementById("stats").innerHTML = `<div><b>${queue.length}</b><span>in today's session</span></div><div><b>${due}</b><span>due for review</span></div><div><b>${seen} / ${cs.length}</b><span>cards started</span></div><div><b>${strong}</b><span>known well (a week or more)</span></div>`; };
  const box = document.getElementById("srs");
  const show = () => { box.innerHTML = ""; stats(); if (!queue.length) { box.append(el("div", {class: "face"}, el("div", {}, done ? `Session done: ${done} cards reviewed.` : "Nothing due right now."), el("div", {class: "src"}, "Come back tomorrow, or switch on more parts above."))); return; }
    cur = queue[0]; shown = false; const face = el("div", {class: "face"}, el("div", {html: cur.q}));
    const src = el("div", {class: "src", html: `<a href="concepts/${cur.p.folder}/">${cur.p.n} · ${cur.p.title}</a>`});
    const flip = el("button", {class: "btn primary", style: "align-self:center"}, "Show answer");
    flip.onclick = () => { face.append(el("div", {class: "a", html: cur.a})); flip.replaceWith(rate); shown = true; };
    const rate = el("div", {class: "rate"}); [["Again", 0], ["Hard", 1], ["Got it", 2]].forEach(([t, g]) => { const b = el("button", {class: "btn" + (g === 2 ? " primary" : "")}, t); b.onclick = () => grade(g); rate.append(b); });
    box.append(face, flip, src); };
  const grade = (g) => { const st = srs(), s = st[cur.k] || {box: 0}; const now = Date.now();
    if (g === 0) { s.box = 0; s.due = now; queue.push(queue.shift()); } else if (g === 1) { s.due = now + DAY; queue.shift(); } else { s.box = Math.min(IV.length - 1, (s.box || 0) + 1); s.due = now + IV[s.box] * DAY; queue.shift(); }
    st[cur.k] = s; S.set("srs", st); done++; show(); };
  document.addEventListener("keydown", (e) => { if (document.getElementById("p-cards").hidden || e.target.tagName === "INPUT") return; if (e.key === " " && !shown) { e.preventDefault(); box.querySelector(".btn.primary")?.click(); } else if (shown && "123".includes(e.key)) grade(+e.key - 1); });
  const qbox = document.getElementById("qbox"), qinfo = document.getElementById("qinfo");
  const pool = (missed) => D.pages.filter((p) => parts.has(p.part)).flatMap((p) => p.quiz.map((q, i) => Object.assign({}, q, {_p: p.n, _i: i, _t: p.n + " " + p.title}))).filter((q) => !missed || (S.get(`q:${q._p}:${q._i}`, {}).last === false));
  const quiz = (missed) => { const P = pool(missed).sort(() => Math.random() - 0.5).slice(0, 8); qbox.innerHTML = "";
    if (!P.length) { qinfo.textContent = missed ? "Nothing missed yet in these parts. Well done, or try a new set." : "No questions in these parts."; return; }
    qinfo.textContent = missed ? `${P.length} question(s) you got wrong last time.` : `${P.length} random questions from the parts you picked.`;
    const b = el("div", {class: "quiz"}); const s = document.createElement("script"); s.type = "application/json"; s.className = "quizdata"; s.textContent = JSON.stringify(P); b.append(s); qbox.append(b); QL.quiz(b); };
  document.getElementById("newq").onclick = () => quiz(false); document.getElementById("missq").onclick = () => quiz(true);
  const filterLists = () => document.querySelectorAll("[data-part].fp, details.sum").forEach((x) => (x.hidden = !parts.has(x.dataset.part)));
  const refresh = () => { build(); done = 0; show(); filterLists(); quiz(false); };
  syncChips(); refresh();
})();
</script>"""
    out = shell("Revision hub · Quantum Learning Lab", "Revision hub", "assets/", "../", body, HUB_CSS, script)
    open(os.path.join(QF, "revise.html"), "w", encoding="utf-8").write(out)


def build_exercises(pages):
    secs = ""
    for k, v in B.PARTS.items():
        secs += f'<div class="part-h"><span class="letter">{k}</span><h2 id="part-{k.lower()}">{v}</h2></div>'
        for p in pages:
            if p["part"] != k or not p["quiz"]:
                continue
            secs += (f'<details class="sum"><summary>{p["n"]} · {p["th"]} <span class="muted">({len(p["quiz"])})</span></summary>'
                     f'<p class="cap"><a href="concepts/{p["folder"]}/">Open the page</a></p>'
                     f'<div class="quiz" data-pid="{p["n"]}"><script type="application/json" class="quizdata">{json.dumps(p["quiz"], ensure_ascii=False)}</script></div></details>')
    nq = sum(len(p["quiz"]) for p in pages)
    body = f"""<header class="page"><h1>Question bank</h1>
<p class="lede">All {nq} questions from the {NPAGES.lower()} pages, from warm-up to stretch. Type a number or pick an answer; the reasoning opens when you get it right. Your answers are shared with the pages and the revision hub, so missed questions show up again there.</p></header>
<div class="fsheet">{secs}</div>"""
    out = shell("Question bank · Quantum Learning Lab", "Question bank", "assets/", "../", body, HUB_CSS)
    open(os.path.join(QF, "exercises.html"), "w", encoding="utf-8").write(out)


def build_map(pages):
    by = {p["n"]: p for p in pages}
    pre = {p["n"]: [] for p in pages}
    for p in pages:
        for k in p["next"]:
            if k in pre and int(k) > int(p["n"]):
                pre[k].append(p["n"])
    secs = ""
    for k, v in B.PARTS.items():
        nodes = ""
        for p in pages:
            if p["part"] != k:
                continue
            fw = [x for x in p["next"] if int(x) > int(p["n"])]
            link = lambda xs: " ".join(f'<a href="#m{x}" data-go="{x}">{x}</a>' for x in xs) or "—"
            nodes += (f'<div class="mapnode" id="m{p["n"]}" data-n="{p["n"]}" data-pre="{" ".join(pre[p["n"]])}" data-post="{" ".join(fw)}">'
                      f'<a href="concepts/{p["folder"]}/"><b>{p["n"]} · {p["th"]}</b></a>'
                      f'<span class="rel">Builds on: {link(pre[p["n"]])}</span><span class="rel">Leads to: {link(fw)}</span>'
                      f'<button class="btn" style="align-self:flex-start" data-sel="{p["n"]}">Show connections</button></div>')
        secs += f'<div class="part-h"><span class="letter">{k}</span><h2 id="part-{k.lower()}">{v}</h2></div><div class="mapgrid">{nodes}</div>'
    body = f"""<header class="page"><h1>Topic map</h1>
<p class="lede">How the {NPAGES.lower()} pages depend on each other. Pick a page to light up what it builds on and what it leads to.</p>
<div class="legend"><span><i style="background:var(--minus)"></i>builds on</span><span><i style="background:var(--touch)"></i>selected</span><span><i style="background:var(--plus)"></i>leads to</span></div></header>
{secs}"""
    script = """<script>
document.addEventListener("click", (e) => { const b = e.target.closest("[data-sel]"); if (!b) return; const n = b.dataset.sel; const node = document.getElementById("m" + n);
  const pre = new Set(node.dataset.pre.split(" ").filter(Boolean)), post = new Set(node.dataset.post.split(" ").filter(Boolean));
  document.querySelectorAll(".mapnode").forEach((x) => { x.classList.toggle("sel", x.dataset.n === n); x.classList.toggle("pre", pre.has(x.dataset.n)); x.classList.toggle("post", post.has(x.dataset.n)); }); });
</script>"""
    out = shell("Topic map · Quantum Learning Lab", "Topic map", "assets/", "../", body, HUB_CSS, script)
    open(os.path.join(QF, "course-map.html"), "w", encoding="utf-8").write(out)


def main():
    pages = collect()
    build_data(pages)
    build_home(pages)
    build_revise(pages)
    build_exercises(pages)
    print(f"hub: {len(pages)} pages, {sum(len(p['quiz']) for p in pages)} questions, {sum(len(p['cards']) for p in pages)} cards")


if __name__ == "__main__":
    main()

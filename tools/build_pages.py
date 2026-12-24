"""Build the concept pages from their sources.

    python tools/build_pages.py            # build every page
    python tools/build_pages.py 09 25      # build only these numbers

Each source lives in quantum-foundations/src/NN-slug.html and starts with a JSON
front-matter comment:

<!--meta
{"title": "...", "lede": "...", "revise": {"points": [...], "formulas": [["html", "say it"]]},
 "cards": [["front", "back"], ...], "next": [["NN", "why it matters next"]]}
-->

The rest is the page body (sections). The builder wraps it with the top bar,
the revise card, a contents list made from the <h2 id=...> headings, prev/next
links, and the shared assets. It also writes redirect pages for the old folder
names and quantum-foundations/assets/pages.json (used by the home page and the
revision hub).
"""
import html, json, os, re, sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QF = os.path.join(REPO, "quantum-foundations")

PARTS = {
    "A": "Maths toolkit",
    "B": "Linear algebra",
    "C": "One qubit",
    "D": "Many qubits",
    "E": "Building circuits",
    "F": "Algorithms",
    "G": "Real hardware and applications",
}
# number, slug, part, old folder name (None if new)
ORDER = [
    ("01", "trigonometry", "A", "01-trigonometry"),
    ("02", "complex-numbers", "A", "02-complex-numbers"),
    ("03", "euler-and-phase", "A", "03-euler-and-phase"),
    ("04", "real-to-complex", "A", "04-real-to-complex"),
    ("05", "probability", "A", "09-probability"),
    ("06", "vector-spaces", "B", "05-vector-spaces"),
    ("07", "inner-products-and-bases", "B", "06-inner-products-and-bases"),
    ("08", "matrices-and-linear-maps", "B", "07-matrices-and-linear-maps"),
    ("09", "eigenvalues", "B", "08-eigenvalues"),
    ("10", "qubits-and-measurement", "C", "10-qubits-and-dirac-notation"),
    ("11", "bloch-sphere", "C", "11-bloch-sphere"),
    ("12", "gates", "C", "12-gates"),
    ("13", "one-qubit-big-picture", "C", "13-one-qubit-big-picture"),
    ("14", "tensor-products", "D", "14-tensor-products"),
    ("15", "entanglement", "D", "15-entanglement-and-qiskit"),
    ("16", "multi-qubit-gates", "D", "18-multi-qubit-gates"),
    ("17", "teleportation-and-superdense-coding", "D", "23-teleportation-and-superdense-coding"),
    ("18", "reversible-logic-and-oracles", "E", "19-reversible-logic-and-oracles"),
    ("19", "universal-gates-and-costs", "E", "21-universal-gates-and-costs"),
    ("20", "deutsch-jozsa", "F", "16-deutsch-algorithm"),
    ("21", "bernstein-vazirani-and-simon", "F", "20-bernstein-vazirani-and-simon"),
    ("22", "quantum-fourier-transform", "F", "22-quantum-fourier-transform"),
    ("23", "phase-estimation", "F", "24-phase-estimation"),
    ("24", "shors-algorithm", "F", "27-shors-algorithm"),
    ("25", "grover-search", "F", "25-grover-search"),
    ("26", "amplitude-amplification", "F", "30-amplitude-amplification"),
    # 31 was added after the others; it keeps its own number so that links, bookmarks and saved
    # revision progress for 27-30 stay valid. Its place in this list sets the reading order.
    ("31", "amplitude-estimation-and-counting", "F", None),
    ("27", "compiling-for-real-chips", "G", "26-compiling-for-real-chips"),
    ("28", "noise-and-errors", "G", "28-noise-and-errors"),
    ("29", "simulating-a-quantum-magnet", "G", "29-simulating-a-quantum-magnet"),
    ("30", "ml-maths-bridge", "G", "17-ml-maths-bridge"),
]
BY_NUM = {n: (n, s, p, o) for n, s, p, o in ORDER}
OLD_TO_NEW = {o: f"{n}-{s}" for n, s, p, o in ORDER if o}


def folder(num):
    n, s, p, o = BY_NUM[num]
    return f"{n}-{s}"


def read_src(num):
    path = os.path.join(QF, "src", folder(num) + ".html")
    if not os.path.exists(path):
        return None
    raw = open(path, encoding="utf-8").read()
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*", raw, re.S)
    if not m:
        raise SystemExit(f"{path}: missing <!--meta {{...}} --> block")
    meta = json.loads(m.group(1))
    return meta, raw[m.end():]


def strip_tags(s):
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


KET = re.compile(r"(⟨[^⟨⟩|<>\n]{1,14}\|[^⟨⟩|<>\n]{1,14}⟩|⟨[^⟨⟩|<>\n]{1,14}\||\|[^⟨⟩|<>\n ]{1,14}⟩)")


def nowrap_kets(body):
    """Keep |0⟩, ⟨+i| and ⟨φ|ψ⟩ on one line (outside scripts and tags)."""
    parts = re.split(r"(<script.*?</script>)", body, flags=re.S)
    for k in range(0, len(parts), 2):
        parts[k] = re.sub(r">([^<]+)<", lambda m: ">" + KET.sub(r'<span class="ket">\1</span>', m.group(1)) + "<", parts[k])
    return "".join(parts)


def build(num, metas):
    meta, body = read_src(num)
    n, slug, part, _ = BY_NUM[num]
    idx = [o[0] for o in ORDER].index(num)
    prev_ = ORDER[idx - 1] if idx else None
    next_ = ORDER[idx + 1] if idx + 1 < len(ORDER) else None
    title = meta["title"]
    body = nowrap_kets(body)
    for h2 in re.findall(r"<h2[^>]*>.*?</h2>", body, re.S):
        if h2.count("<span") != h2.count("</span>"):
            raise SystemExit(f"{num}: unbalanced span in heading: {h2[:90]}")
    body = re.sub(r'(<span class="step-h"><span class="n">[^<]*</span>)(.*?)(</span></h2>)', r'\1<span>\2</span>\3', body)
    # contents from h2 with ids
    heads = re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', body, re.S)
    heads = [(i, re.sub(r'<span class="n">.*?</span>', '', t)) for i, t in heads]
    toc = "".join(f'<li><a href="#{i}">{strip_tags(t)}</a></li>' for i, t in heads)
    rv = meta.get("revise", {})
    points = "".join(f"<li>{p}</li>" for p in rv.get("points", []))
    fx = "".join(f'<div>{f}<small>{s}</small></div>' for f, s in rv.get("formulas", []))
    cards = meta.get("cards", [])
    nexts = "".join(
        f'<a href="../{folder(k)}/"><b>{k} · {metas[k]["title"] if k in metas else folder(k)}</b><br>{why}</a>'
        for k, why in meta.get("next", [])
    )
    nb_dir = os.path.join(QF, "concepts", f"{n}-{slug}")
    nb = ('<p class="cap">Hands-on tutorial for this topic: <a href="notebook.html">read it as a web page</a> or '
          '<a href="notebook.ipynb" download>download the notebook</a> to run it yourself.</p>') if os.path.exists(os.path.join(nb_dir, "notebook.ipynb")) else ""
    def pn(o, label):
        if not o:
            return "<span></span>"
        t = metas.get(o[0], {}).get("title", o[1].replace("-", " "))
        return f'<a href="../{o[0]}-{o[1]}/"{" style=\"text-align:right\"" if label=="Next" else ""}><small>{label}</small>{o[0]} {t}</a>'
    out = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{n} {strip_tags(title)} · Quantum Learning Lab</title>
<meta name="description" content="{html.escape(strip_tags(meta.get('lede','')))}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Ccircle cx=%228%22 cy=%228%22 r=%227%22 fill=%22none%22 stroke=%22%233346c8%22 stroke-width=%222%22/%3E%3Cpath d=%22M8 8L12 3%22 stroke=%22%233346c8%22 stroke-width=%222%22/%3E%3C/svg%3E">
<link rel="stylesheet" href="../../assets/ql.css">
<script src="../../assets/ql.js"></script>
</head>
<body data-page="{n}">
<div class="bar">
<a class="home" href="../../../">QLL</a>
<span class="where">{n} · {title}</span>
<a class="iconbtn" href="../../../search.html" aria-label="Search" style="display:grid;place-items:center;text-decoration:none">⌕</a>
<div class="mode" role="group" aria-label="Reading mode"><button data-mode="learn">Learn</button><button data-mode="revise">Revise</button></div>
<button class="iconbtn" data-theme-toggle aria-label="Colour theme"></button>
</div>
<main>
<header class="page">
<span class="part">Part {part}: {PARTS[part]} · page {n} · {len(ORDER)} pages in all</span>
<h1>{title}</h1>
<p class="lede">{meta.get('lede','')}</p>
</header>
<aside class="revise" aria-label="Revise in five minutes">
<h2>Revise in 5 minutes</h2>
<div class="rv-body"><ul>{points}</ul>
<div class="fx">{fx}</div></div>
<div class="go"><button class="rv-open" onclick="this.closest('.revise').classList.toggle('open')">Key ideas</button><a href="#check">Quiz me</a><button onclick="document.getElementById('flashbox').hidden=!document.getElementById('flashbox').hidden">Flashcards ({len(cards)})</button><a href="../../revise.html">All topics</a></div>
<div id="flashbox" hidden data-flash style="color:var(--ink)"></div>
</aside>
<nav class="toc learn" aria-label="On this page"><ol>{toc}</ol></nav>
{body.strip()}
<section class="learn"><h2 id="unlocks">What this unlocks</h2><div class="next">{nexts}</div>{nb}</section>
<nav class="pn" aria-label="Previous and next page">{pn(prev_, "Previous")}{pn(next_, "Next")}</nav>
</main>
<script type="application/json" id="cards">{json.dumps(cards, ensure_ascii=False)}</script>
</body>
</html>
"""
    dst = os.path.join(QF, "concepts", f"{n}-{slug}")
    os.makedirs(dst, exist_ok=True)
    open(os.path.join(dst, "index.html"), "w", encoding="utf-8").write(out)
    return dst


def redirects():
    for old, new in OLD_TO_NEW.items():
        if old == new:
            continue
        d = os.path.join(QF, "concepts", old)
        if os.path.exists(os.path.join(REPO, "quantum-foundations", "concepts", new)) and old != new:
            os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(
                f"""<!doctype html><meta charset="utf-8"><title>Moved</title>
<meta http-equiv="refresh" content="0; url=../{new}/">
<script>location.replace("../{new}/"+location.hash)</script>
<p>This page moved to <a href="../{new}/">{new}</a>.</p>
""")


def main():
    want = set(sys.argv[1:])
    metas = {}
    for n, *_ in ORDER:
        r = read_src(n)
        if r:
            metas[n] = r[0]
    built = []
    for n, *_ in ORDER:
        if n in metas and (not want or n in want):
            build(n, metas)
            built.append(n)
    pages = [
        {"n": n, "slug": s, "part": p, "folder": f"{n}-{s}",
         "title": strip_tags(metas[n]["title"]) if n in metas else s.replace("-", " "),
         "lede": strip_tags(metas[n].get("lede", "")) if n in metas else "",
         "cards": metas[n].get("cards", []) if n in metas else []}
        for n, s, p, o in ORDER
    ]
    json.dump({"parts": PARTS, "pages": pages}, open(os.path.join(QF, "assets", "pages.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    print("built", " ".join(built))


if __name__ == "__main__":
    main()

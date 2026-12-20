"""Build the site search index, and make every page searchable.

Run after adding or editing any page:   python tools/build_search_index.py
Needs: nothing beyond the Python standard library.

What it does, for index.html and every page under quantum-foundations/:
  1. Gives each <h1>/<h2>/<h3> an id if it has none, and each glossary term an id,
     so search results can link straight to the right section.
  2. Adds a "Search" link next to "Home" in each page's navigation bar.
  3. Splits each page into sections (one per heading, one per glossary term) and
     writes the text to search-index.js, which search.html loads.
Running it twice changes nothing the second time.
"""
import glob, html, json, os, re, sys, time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_TEXT = 1800          # characters of text kept per section
SKIP = {"search.html"}

def pages():
    out = ["index.html"]
    out += sorted(glob.glob("quantum-foundations/**/*.html", recursive=True))
    return [p.replace(os.sep, "/") for p in out if os.path.basename(p) not in SKIP]

def slug(text, used):
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "section"
    base, n = s, 2
    while s in used:
        s, n = f"{base}-{n}", n + 1
    used.add(s)
    return s

def strip(fragment):
    fragment = re.sub(r"(?is)<(script|style|svg|nav|button|figcaption)\b.*?</\1>", " ", fragment)
    fragment = re.sub(r"(?s)<!--.*?-->", " ", fragment)
    fragment = re.sub(r"(?i)<br\s*/?>|</(p|li|dd|dt|tr|div|h[1-6]|pre|td|th)>", " ", fragment)
    text = html.unescape(re.sub(r"<[^>]+>", "", fragment)).replace("¶", " ")
    return re.sub(r"\s+", " ", text).strip()

def add_ids(src):
    used = set(re.findall(r'\bid="([^"]+)"', src))
    def fix(m):
        tag, attrs, inner = m.group(1), m.group(2) or "", m.group(3)
        if re.search(r'\bid=', attrs):
            return m.group(0)
        return f'<{tag}{attrs} id="{slug(strip(inner), used)}">{inner}</{tag}>'
    src = re.sub(r"(?is)<(h[123])(\s[^>]*)?>(.*?)</\1>", fix, src)
    # glossary terms: <div class="t" data-s="..."><dt>Term</dt>
    def gfix(m):
        if re.search(r'\bid=', m.group(1)):
            return m.group(0)
        return f'<div class="t"{m.group(1)} id="g-{slug(strip(m.group(2)), used)}"><dt>{m.group(2)}</dt>'
    src = re.sub(r'(?s)<div class="t"([^>]*)><dt>(.*?)</dt>', gfix, src)
    return src

def add_search_link(src, rel):
    def fix(m):
        block = m.group(0)
        if "search.html" in block:
            return block
        return re.sub(r'(<a href="[^"]*"( style="[^"]*")?>Home</a>)',
                      lambda a: f'{a.group(1)} · <a href="{rel}search.html"{a.group(2) or ""}>Search</a>', block, count=1)
    return re.sub(r"(?is)<nav\b.*?</nav>", fix, src)

def label_for(path, title):
    m = re.match(r"quantum-foundations/concepts/(\d+)-[^/]+/(index|notebook)\.html", path)
    if m:
        n = int(m.group(1))
        title = re.sub(r"^\d+\s+|\s*·\s*Quantum Learning Lab$", "", title)
        return (f"Page {n:02d} · {title}", "concept") if m.group(2) == "index" else (f"Page {n:02d} tutorial · {title.replace(': tutorial', '')}", "tutorial")
    title = re.sub(r"\s*·\s*Quantum Learning Lab$", "", title)
    if path.endswith("glossary.html"): return ("Glossary", "glossary")
    if path.endswith("exercises.html"): return ("Question bank", "exercises")
    if path.endswith("revise.html"): return ("Revision hub", "reference")
    if path.endswith("course-map.html"): return ("Topic map", "reference")
    if "/practice/" in path: return ("Practice notebook · " + re.sub(r"^Practice:\s*|:\s*tutorial$", "", title), "practice")
    if "/reference/" in path: return (f"Reference · {title}", "reference")
    if path == "index.html": return ("Home", "home")
    return (title, "reference")

def sections(src, path):
    body = src[src.find("<body"):] if "<body" in src else src
    out = []
    if path.endswith("glossary.html"):
        for m in re.finditer(r'(?s)<div class="t"[^>]*\bid="([^"]+)"[^>]*><dt>(.*?)</dt>(.*?)</dd>', body):
            out.append((m.group(1), strip(m.group(2)), strip(m.group(3))))
        body = re.sub(r"(?s)<dl>.*?</dl>", " ", body)
    heads = list(re.finditer(r'(?is)<(h[123])\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</\1>', body))
    first = strip(body[:heads[0].start()]) if heads else strip(body)
    if first:
        out.append(("", "", first))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(body)
        text = strip(body[h.end():end])
        head = strip(h.group(3))
        if head or text:
            out.append((h.group(2), head, text))
    return out

def main():
    os.chdir(REPO)
    index_pages, docs, changed = [], [], []
    for p in pages():
        src = open(p, encoding="utf-8").read()
        if "<title>Moved</title>" in src or "/src/" in p or "/checks/" in p:
            continue
        new = add_ids(src)
        rel = "../" * p.count("/")
        new = add_search_link(new, rel)
        if new != src:
            open(p, "w", encoding="utf-8", newline="").write(new)
            changed.append(p)
        t = re.search(r"(?is)<title>(.*?)</title>", new)
        title = strip(t.group(1)) if t else os.path.basename(p)
        label, kind = label_for(p, title)
        pi = len(index_pages)
        index_pages.append([p, label, kind])
        for anchor, head, text in sections(new, p):
            docs.append([pi, anchor, head, text[:MAX_TEXT]])
    data = {"built": time.strftime("%Y-%m-%d"), "pages": index_pages, "docs": docs}
    js = "window.QLL_INDEX=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open("search-index.js", "w", encoding="utf-8", newline="").write(js)
    print(f"{len(index_pages)} pages, {len(docs)} sections, search-index.js {len(js)//1024} KB")
    for p in changed:
        print("  updated", p)

if __name__ == "__main__":
    sys.exit(main())

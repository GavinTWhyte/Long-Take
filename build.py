"""Build index.html from src/. Run: python3 build.py   Stops with a message if the data is wrong."""
import base64, json, sys
import rating
S = "src/"
F = json.load(open(S + "titles.json")); L = json.load(open(S + "links.json")); G = json.load(open(S + "glyphs.json")); C = json.load(open(S + "scores.json")); B = json.load(open(S + "books.json")); K = json.load(open(S + "critics.json"))
err = []
GENRES = {"Documentary","Thriller","Musical","Western","Animation","Action","Romance","Mystery","Comedy","Fantasy","Science fiction","Adventure","Horror","Crime","Drama","Experimental","War"}
THEMES = {"wo","fo","dr","ap","lo","fa","em","me","ch","mo"}
BLANK = dict(m=0, a=[], w=[], h=[], x="", r=0, mu=0, tv=0, ny=0, yr=[], gt=[], free=None, trial=False)
top = {}
for f in F:
    if "n" in f: top[f["o"]] = max(top.get(f["o"], -1), f["n"])
old = {f["t"] for f in F if "n" in f}
for f in F:
    t = f.get("t", "?")
    miss = [k for k in ("t", "y", "d", "c", "g", "k", "st", "v", "o") if not f.get(k)]
    if miss: err.append(f"{t}: missing {miss}"); continue
    for k, v in BLANK.items(): f.setdefault(k, v)
    if f["g"] not in GENRES: err.append(f"{t}: unknown genre {f['g']}")
    if f["k"] not in ("Film", "Series"): err.append(f"{t}: k must be Film or Series")
    if set(f["h"]) - THEMES: err.append(f"{t}: unknown theme {set(f['h']) - THEMES}")
    if f["st"] not in (1, 2, 3, 4, 5): err.append(f"{t}: st must be 1 to 5")
    if f["o"] not in G: err.append(f"{t}: no drawing called {f['o']}")
    if "n" not in f: f["n"] = top[f["o"]] = top.get(f["o"], -1) + 1
T = [f["t"] for f in F]
err += [f"duplicate title: {t}" for t in set(T) if T.count(t) > 1]
Y = {f["t"]: f.get("y", 0) for f in F}; seen = set()
for a, b, why in L:
    if a not in Y or b not in Y: err.append(f"link to a missing title: {a} > {b}"); continue
    if frozenset((a, b)) in seen: err.append(f"duplicate link: {a} > {b}")
    seen.add(frozenset((a, b)))
for t, s in C.items():
    if t not in Y: err.append(f"score for a missing title: {t}")
    for k, lo, hi in (("mc", 0, 100), ("im", 1, 10)):
        if k in s and not lo <= s[k] <= hi: err.append(f"{t}: {k} is {s[k]}")
    if ({"mc", "im"} & set(s)) and not s.get("d"): err.append(f"{t}: score has no date")
for t in [t for l in K["lists"] for _, t in l["r"]] + list(K["reviews"]):
    if t not in Y: err.append(f"critics.json names a missing title: {t}")
for t, rs in K["reviews"].items():
    for r in rs:
        if not r["u"].startswith("https://") or not r["say"] or (r["of"] and not 0 <= r["s"] <= r["of"]): err.append(f"{t}: check the review from {r['in']}")
for b in B:
    for k in ("t", "y", "d", "c", "k", "h", "st", "o", "v"):
        if not b.get(k): err.append(f"book {b.get('t')}: missing {k}")
    if b["o"] not in G: err.append(f"book {b['t']}: no drawing called {b['o']}")
    if set(b["h"]) - set("fu cr lo fa po sf gh la ir sh tr me wo ch".split()): err.append(f"book {b['t']}: unknown mood")
    err += [f"book {b['t']}: bad rank {k}" for k in ("gu", "nt", "ba", "it", "ga", "se", "lm") if not 0 <= b.get(k, 0) <= 100]
    err += [f"book {b['t']}: no film called {f}" for f in b["fm"] if f not in Y]
for k in ("gu", "nt", "ba", "it", "ga", "se", "lm"):
    r = [b[k] for b in B if b.get(k)]
    if len(set(r)) < len(r): err.append(f"two books share a {k} rank")
if len({b["t"] for b in B}) < len(B): err.append("duplicate book")
linked = {t for a, b, _ in L for t in (a, b)}
if err: sys.exit("\n".join(err))
json_rows = lambda x: "[\n" + ",\n".join(json.dumps(i, ensure_ascii=False) for i in x) + "\n]\n"
open(S + "titles.json", "w").write(json_rows(F))
safe = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
h = open(S + "template.html").read()
for k, v in {"__COUNT__": str(len(F)), "__FIRST__": str(min(Y.values())), "__LAST__": str(max(Y.values())),
             "__FONT__": base64.b64encode(open(S + "archivo.woff2", "rb").read()).decode(),
             "__DATA__": safe(F), "__GLY__": safe(G), "__LINKS__": safe(L), "__SCORES__": safe(C), "__BOOKS__": safe(B), "__RATING__": safe(rating.films(F, C, K)), "__TAKES__": safe(rating.takes(F, K)), "__BRATING__": safe(rating.books(B))}.items(): h = h.replace(k, v)
open("index.html", "w").write(h)
r = open("README.md").read().split("\n")
r = [f"{len(F)} films and series on one timeline that re-ranks to your taste." if "films and series on one timeline" in x else x for x in r]
open("README.md", "w").write("\n".join(r))
print(f"{len(F)} titles, {len(L)} links, {sum('wa' in f for f in F)} with where to watch, {len(C)} with scores, {len(B)} books")
print("not linked:", [f["t"] for f in F if f["t"] not in linked and "n" in f and f["t"] not in old])

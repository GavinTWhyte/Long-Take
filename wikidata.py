"""Critics' scores and IMDb ids from Wikidata (CC0, no key). Used by scores.py.

One request for every 40 titles, two seconds apart, with a name and a contact page in the user agent as Wikimedia asks."""
import json, re, time, urllib.error, urllib.parse, urllib.request
UA = "LongTakeScores/1.0 (https://github.com/GavinTWhyte/Long-Take; fortnightly score refresh) python-urllib"
Q = """SELECT ?l ?f ?y ?who ?id ?s ?by ?when WHERE {
  VALUES ?l { %s }
  ?f rdfs:label|skos:altLabel ?l .
  { ?f wdt:P577 ?date } UNION { ?f wdt:P580 ?date }
  BIND(YEAR(?date) AS ?y)
  ?f p:P444 ?x . ?x ps:P444 ?s ; pq:P447 ?r .
  VALUES (?r ?by) { (wd:Q105584 "rt") (wd:Q150248 "mc") }
  OPTIONAL { ?x pq:P585 ?when }
  OPTIONAL { ?f wdt:P345 ?id }
  OPTIONAL { ?f wdt:P57|wdt:P170|wdt:P58 ?p . ?p rdfs:label ?who . FILTER(LANG(?who) IN ("en","mul")) }
}"""
SHAPE = {"mc": re.compile(r"^(\d{1,3})\s*/\s*100$"), "rt": re.compile(r"^(\d{1,3})\s*%$")}

def ask(titles):
    lit = lambda t: json.dumps(t, ensure_ascii=False)
    q = Q % " ".join(f"{lit(t)}@{g}" for t in titles for g in ("en", "mul"))
    req = urllib.request.Request("https://query.wikidata.org/sparql", urllib.parse.urlencode({"query": q}).encode(),
                                 {"User-Agent": UA, "Accept": "application/sparql-results+json"})
    with urllib.request.urlopen(req, timeout=90) as r: return [{k: v["value"] for k, v in b.items()} for b in json.load(r)["results"]["bindings"]]

def pick(f, rows, plain):
    """Keep rows for this very title: same name, a year within one (two for films), and for films a shared maker."""
    near = 2 if f["k"] == "Film" else 1; mine = [plain(d.split()[-1]) for d in f["d"]]; ok = {}
    for r in rows:
        if r["l"] != f["t"] or abs(int(r["y"]) - f["y"]) > near: continue
        ok.setdefault(r["f"], []).append(r)
    ok = {k: v for k, v in ok.items() if any(m in plain(r.get("who", "")) for r in v for m in mine)}
    if len(ok) != 1: return {}      # nothing safe, or two candidates we cannot tell apart
    out, when = {}, {}
    for r in next(iter(ok.values())):
        m = SHAPE[r["by"]].match(r["s"].strip())
        if m and int(m[1]) <= 100 and (r["by"] not in out or r.get("when", "") > when[r["by"]]): out[r["by"]], when[r["by"]] = int(m[1]), r.get("when", "")
        if r.get("id", "").startswith("tt"): out["id"] = r["id"]
    return out

def fetch(F, plain):
    got = {}
    for i in range(0, len(F), 40):
        part = F[i:i + 40]
        try: rows = ask([f["t"] for f in part])
        except (urllib.error.URLError, OSError, ValueError) as e: print("Wikidata stopped:", getattr(e, "code", type(e).__name__)); break
        for f in part:
            if p := pick(f, rows, plain): got[f["t"]] = p
        time.sleep(2)
    return got

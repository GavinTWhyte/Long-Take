"""The Long Take score: one number out of 100 from every piece of evidence held on a title. Run it alone to see the league table.

Each piece of evidence becomes points out of 100 and carries a weight. A rank turns into points on a curve, so 1st and 10th
differ more than 91st and 100th. Named critics and their lists lead. Rotten Tomatoes is
left out on purpose: a percentage of mildly pleased reviewers says nothing about how good a film is, or why. Everything starts from a neutral 72 that counts as two votes, so a title with one good
notice cannot beat one that critics, polls and audiences all back. Too little evidence gives no score at all, never a guess.
The order is the meaning: about 60 to 75 is a decent title with thin or mixed backing, 80s are strong, 90 and up is rare."""
import json, math
PRIOR, PRIOR_W, LEAST = 72, 2, 1.5
rank = lambda top, fall: lambda r: top - fall * math.log(r)
stars = lambda rs: [30 + 65 * r["s"] / r["of"] for r in rs if r.get("of")]
RULES = [  # label, how to read it from a title, points, weight. Named critics lead; crowds and aggregators follow.
    ("Critics' all-time poll, Sight and Sound", lambda f, s, k: f["r"], rank(99, 2), 3),
    ("Critics' films of the year, Sight and Sound", lambda f, s, k: min((z[1] for z in f["yr"]), default=0), rank(93, 3.2), 2),
    ("Best of the century, New York Times", lambda f, s, k: f["ny"], rank(97, 2.2), 2),
    ("Series of the century, BBC", lambda f, s, k: f["tv"], rank(97, 2.5), 3),
    ("Best series of the year, The Guardian", lambda f, s, k: min((z[1] for z in f["gt"]), default=0), rank(93, 3.2), 2),
    ("Reviews we have read", lambda f, s, k: (v := stars(k["reviews"])) and len(v) > 1 and sum(v) / len(v), float, 2),
    ("Selected reviews, Metacritic", lambda f, s, k: s.get("mc"), float, 2),
    ("Members' all-time list, MUBI", lambda f, s, k: f["mu"], rank(96, 1.6), 1.5),
    ("Audience, IMDb", lambda f, s, k: s.get("im"), lambda v: 40 + (v - 5) / 4.2 * 60, 1),
    ("Major award", lambda f, s, k: len(f["w"]), lambda n: 88 + min(n - 1, 2) * 2, 1)]
OUTLET = (rank(94, 3), 2)   # each outlet that puts it on a list of its own: Cahiers, Film Comment, The Irish Times
BOOKS = [
    ("Best of all time, Guardian", lambda b, s, k: b["gu"], rank(99, 2.2), 4),
    ("Best of the century, New York Times", lambda b, s, k: b["nt"], rank(97, 2.2), 3),
    ("Best of the century so far, El País", lambda b, s, k: b.get("ba"), rank(97, 2.4), 3),
    ("Best Irish fiction since 2000, The Irish Times", lambda b, s, k: b.get("it"), rank(95, 2.6), 3),
    ("Best novels in Spanish 1982 to 2007, Semana", lambda b, s, k: b.get("se"), rank(95, 2.6), 3),
    ("Best books in Irish since 2000, The Irish Times", lambda b, s, k: b.get("ga"), rank(95, 2.6), 3),
    ("Peruvian writers' poll", lambda b, s, k: b.get("pe") and b["pe"][1], rank(94, 2.6), 2.5),
    ("Readers' books of the century, Le Monde", lambda b, s, k: b.get("lm"), rank(94, 2.4), 1.5),
    ("Reviews, Book Marks", lambda b, s, k: b.get("bm"), lambda m: 100 * (m[0] + .75 * m[1] + .4 * m[2]) / sum(m), 2),
    ("Major prize", lambda b, s, k: len(b["w"]), lambda n: 88 + min(n - 1, 2) * 2, 1.5)]

def critics(K):
    """For each title: the lists it is on, the full lists from its years that left it out, and the reviews."""
    out = {}
    for l in K["lists"]:
        for r, t in l["r"]: out.setdefault(t, {"on": [], "off": [], "reviews": []})["on"].append([l["by"], l["y"], r, l["of"]])
    for t, rs in K["reviews"].items(): out.setdefault(t, {"on": [], "off": [], "reviews": []})["reviews"] = rs
    return out

def left_out(f, k, K):
    """Only complete lists count, and only for a film that another critic in the same group did choose."""
    if not k["on"] or f["k"] != "Film": return []
    here = {by for by, *_ in k["on"]}; off = {}
    for l in K["lists"]:
        if l["full"] and l["by"] not in here and l["y"] in (f["y"], f["y"] + 1): off.setdefault(l["by"], []).append(l["y"])
    return [[by, sorted(ys)] for by, ys in off.items()]

CROWD = {"Selected reviews, Metacritic", "Audience, IMDb", "Readers' books of the century, Le Monde"}
NONE = {"on": [], "off": [], "reviews": []}
def rate(x, s, rules, k=NONE):
    ev = [(label, max(0, min(100, pts(v))), w) for label, get, pts, w in rules for v in [get(x, s, k)] if v]
    best = {}
    for by, y, r, of in k["on"]: best[by] = min(r, best.get(by, 999))
    ev += [(by, OUTLET[0](r), OUTLET[1]) for by, r in best.items()]
    W = sum(w for *_, w in ev)
    if W < LEAST or {label for label, *_ in ev} <= CROWD: return None      # averages alone never make a score
    # only good titles get onto this site, so the last step spreads them out
    raw = (PRIOR * PRIOR_W + sum(p * w for _, p, w in ev)) / (PRIOR_W + W)
    return {"s": round(max(1, min(99, 72 + (raw - 76) * 1.55))), "c": 3 if W >= 6 else 2 if W >= 3 else 1,
            "e": [[label, round(p), w] for label, p, w in ev]}

def films(F, S, K):
    C = critics(K)
    return {f["t"]: r for f in F if (r := rate(f, S.get(f["t"], {}), RULES, C.get(f["t"], NONE)))}
def takes(F, K):
    """What the page shows about named critics. split: one outlet's top ten, missing from two others' full lists."""
    C = critics(K); out = {}
    for f in F:
        if f["t"] in C:
            k = C[f["t"]]; k["off"] = left_out(f, k, K); k["split"] = len(k["off"]) > 1 and any(r <= 10 for _, y, r, _ in k["on"] if y)
            out[f["t"]] = k
    return out
def books(B): return {b["t"]: r for b in B if (r := rate(b, {}, BOOKS))}

if __name__ == "__main__":
    F, S, B, K = (json.load(open(f"src/{n}.json")) for n in ("titles", "scores", "books", "critics")); k = {f["t"]: f for f in F}
    for name, R, n in (("Films and series", films(F, S, K), len(F)), ("Books", books(B), len(B))):
        o = sorted(R.items(), key=lambda z: -z[1]["s"]); v = [r["s"] for _, r in o]
        print(f"{name}: {len(R)} of {n} scored, {v[-1]} to {v[0]}, middle {v[len(v)//2]}. Evidence solid {sum(r['c']==3 for r in R.values())}, fair {sum(r['c']==2 for r in R.values())}, thin {sum(r['c']==1 for r in R.values())}")
        print("  top:", ", ".join(f"{t} {r['s']}" for t, r in o[:22])); print("  bottom:", ", ".join(f"{t} {r['s']}" for t, r in o[-10:]))

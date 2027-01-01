"""The Long Take score: one number out of 100 from every piece of evidence held on a title. Run it alone to see the league table.

Each piece of evidence becomes points out of 100 and carries a weight. A rank turns into points on a curve, so 1st and 10th
differ more than 91st and 100th. Rotten Tomatoes counts little, because it says how many liked a film and not how much. Everything starts from a neutral 72 that counts as two votes, so a title with one good
notice cannot beat one that critics, polls and audiences all back. Too little evidence gives no score at all, never a guess.
The order is the meaning: about 60 to 75 is a decent title with thin or mixed backing, 80s are strong, 90 and up is rare."""
import json, math
PRIOR, PRIOR_W, LEAST = 72, 2, 1.5
rank = lambda top, fall: lambda r: top - fall * math.log(r)
RULES = [  # label, how to read it from a title, points, weight
    ("Critics, Metacritic", lambda f, s: s.get("mc"), float, 3),
    ("Share of good reviews, Rotten Tomatoes", lambda f, s: s.get("rt"), lambda v: 50 + .42 * v, 1),
    ("Audience, IMDb", lambda f, s: s.get("im"), lambda v: 40 + (v - 5) / 4.2 * 60, 1.5),
    ("Critics' all-time poll, Sight and Sound", lambda f, s: f["r"], rank(99, 2), 3),
    ("Best of the century, New York Times", lambda f, s: f["ny"], rank(97, 2.2), 2),
    ("Series of the century, BBC", lambda f, s: f["tv"], rank(97, 2.5), 3),
    ("Members' all-time list, MUBI", lambda f, s: f["mu"], rank(96, 1.6), 1.5),
    ("British critics, best of its year", lambda f, s: min((z[1] for z in f["yr"]), default=0), rank(93, 3.2), 1.5),
    ("Guardian, best series of its year", lambda f, s: min((z[1] for z in f["gt"]), default=0), rank(93, 3.2), 1.5),
    ("Major award", lambda f, s: len(f["w"]), lambda n: 88 + min(n - 1, 2) * 2, 1)]
BOOKS = [
    ("Best of all time, Guardian", lambda b, s: b["gu"], rank(99, 2.2), 4),
    ("Best of the century, New York Times", lambda b, s: b["nt"], rank(97, 2.2), 3),
    ("Reviews, Book Marks", lambda b, s: b.get("bm"), lambda m: 100 * (m[0] + .75 * m[1] + .4 * m[2]) / sum(m), 2),
    ("Major prize", lambda b, s: len(b["w"]), lambda n: 88 + min(n - 1, 2) * 2, 1.5)]

def rate(x, s, rules):
    ev = [(label, max(0, min(100, pts(v))), w) for label, get, pts, w in rules for v in [get(x, s)] if v]
    W = sum(w for *_, w in ev)
    if W < LEAST: return None
    # only good titles get onto this site, so the last step spreads them out
    raw = (PRIOR * PRIOR_W + sum(p * w for _, p, w in ev)) / (PRIOR_W + W)
    return {"s": round(max(1, min(99, 72 + (raw - 76) * 1.55))), "c": 3 if W >= 6 else 2 if W >= 3 else 1,
            "e": [[label, round(p), w] for label, p, w in ev]}

def films(F, S): return {f["t"]: r for f in F if (r := rate(f, S.get(f["t"], {}), RULES))}
def books(B): return {b["t"]: r for b in B if (r := rate(b, {}, BOOKS))}

if __name__ == "__main__":
    F, S, B = (json.load(open(f"src/{n}.json")) for n in ("titles", "scores", "books")); k = {f["t"]: f for f in F}
    for name, R, n in (("Films and series", films(F, S), len(F)), ("Books", books(B), len(B))):
        o = sorted(R.items(), key=lambda z: -z[1]["s"]); v = [r["s"] for _, r in o]
        print(f"{name}: {len(R)} of {n} scored, {v[-1]} to {v[0]}, middle {v[len(v)//2]}. Evidence solid {sum(r['c']==3 for r in R.values())}, fair {sum(r['c']==2 for r in R.values())}, thin {sum(r['c']==1 for r in R.values())}")
        print("  top:", ", ".join(f"{t} {r['s']}" for t, r in o[:22])); print("  bottom:", ", ".join(f"{t} {r['s']}" for t, r in o[-10:]))

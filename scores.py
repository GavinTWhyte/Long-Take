"""Fill src/scores.json from OMDb. Run: OMDB_KEY=... python3 scores.py [limit]   Then build.py and check.py.
The key is read from the environment and is never printed or saved. This repo is public: do not write the key in it."""
import datetime, json, os, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
P = "src/scores.json"
plain = lambda s: "".join(c for c in unicodedata.normalize("NFD", s.replace("ł", "l").replace("ø", "o")) if c.isalnum() and not unicodedata.combining(c)).lower()

class Stop(Exception): pass

def ask(**q):
    url = "https://www.omdbapi.com/?" + urllib.parse.urlencode({**q, "apikey": os.environ["OMDB_KEY"]})
    try:
        with urllib.request.urlopen(url, timeout=20) as r: d = json.load(r)
    except urllib.error.HTTPError as e:
        raise Stop("OMDb refused the key, or the daily limit is used up" if e.code == 401 else f"OMDb answered {e.code}") from None
    except (OSError, ValueError) as e: raise Stop(f"could not reach OMDb ({type(e).__name__})") from None
    if "limit" in d.get("Error", "").lower(): raise Stop("the daily limit is used up")
    return d if d.get("Response") == "True" else None

def same(f, d):
    """A film must share a director and nearly the year. A series must share its title and nearly the year."""
    if not d or d.get("Type") != ("movie" if f["k"] == "Film" else "series"): return False
    y = re.match(r"\d{4}", d.get("Year", ""))
    if not y or abs(int(y[0]) - f["y"]) > (2 if f["k"] == "Film" else 1): return False
    if f["k"] == "Series": return plain(d["Title"]) == plain(f["t"])
    theirs = plain(d.get("Director", ""))
    return any(plain(n.split()[-1]) in theirs or plain(n.split()[0]) in theirs for n in f["d"])

def find(f, old, ask=ask):
    if old.get("id"): return ask(i=old["id"])            # an id typed in by hand, or found before, is trusted
    kind = "movie" if f["k"] == "Film" else "series"
    for q in ({"y": f["y"]}, {}):
        d = ask(t=f["t"], type=kind, **q)
        if same(f, d): return d
    for hit in ((ask(s=f["t"], type=kind) or {}).get("Search") or [])[:3]:
        d = ask(i=hit["imdbID"])
        if same(f, d): return d

def read(d, today):
    num = lambda v, kind: kind(re.sub(r"[^\d.]", "", v)) if v and re.search(r"\d", v) else None
    rt = next((r["Value"] for r in d.get("Ratings", []) if r["Source"] == "Rotten Tomatoes"), None)
    s = {"mc": num(d.get("Metascore"), int), "rt": num(rt, int), "im": num(d.get("imdbRating"), float), "iv": num(d.get("imdbVotes"), int), "id": d["imdbID"], "src": "OMDb", "d": today}
    return {k: v for k, v in s.items() if v is not None}

def main():
    if not os.environ.get("OMDB_KEY"): sys.exit("No OMDB_KEY set. Scores left as they are.")
    F = json.load(open("src/titles.json")); S = json.load(open(P)); t = datetime.date.today(); today = f"{t.day} {t:%b %Y}"
    def day(f):
        try: return datetime.datetime.strptime(S[f["t"]]["d"], "%d %b %Y")
        except (KeyError, ValueError): return datetime.datetime.min    # no score yet, or only a rough date
    F.sort(key=lambda f: ("im" in S.get(f["t"], {}), day(f), -f["y"])); done, lost, why = 0, [], ""
    for f in F[:int(sys.argv[1]) if len(sys.argv) > 1 else 300]:
        try: d = find(f, S.get(f["t"], {}))
        except Stop as e: why = str(e); break
        if d: S[f["t"]] = {**S.get(f["t"], {}), **read(d, today)}; done += 1
        else: lost.append(f"{f['t']} ({f['y']})")
        time.sleep(.1)
    open(P, "w").write("{\n" + ",\n".join(f"{json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in S.items()) + "\n}\n")
    print(f"{done} scored, {sum('im' in v for v in S.values())} of {len(F)} now have an audience score")
    if lost: print("No safe match, add an IMDb id by hand as {\"id\": \"tt...\"}:", "; ".join(lost))
    if why: sys.exit("Stopped early: " + why)
if __name__ == "__main__": main()

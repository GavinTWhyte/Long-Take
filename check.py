"""Test the built page on phone and desktop. Run: python3 check.py   Needs playwright and chromium."""
import functools, http.server, json, subprocess, sys, threading
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
F = json.load(open("src/titles.json")); bad = []
def ok(c, m):
    if not c: bad.append(m)
try:
    was = {f["t"] for f in json.loads(subprocess.run(["git", "show", "HEAD:src/titles.json"], capture_output=True, text=True, check=True).stdout)}
    ok(not was - {f["t"] for f in F}, f"titles lost: {was - {f['t'] for f in F}}")
except subprocess.CalledProcessError: pass
with sync_playwright() as p:
    b = p.chromium.launch()
    for w, h in ((390, 844), (1200, 850)):
        g = b.new_context(viewport={"width": w, "height": h}).new_page(); g.on("pageerror", lambda e: bad.append(f"script error: {e}"))
        g.goto(f"http://127.0.0.1:{srv.server_port}/index.html"); g.wait_for_timeout(900)
        ok(str(len(F)) in g.get_attribute("#g", "placeholder"), "title count")
        ok(g.evaluate("[...document.fonts].some(f=>f.status=='loaded')"), "font did not load")
        ok("${" not in g.inner_text("body"), "raw code on the page")
        for s, n in (("#ess li", 8), ("#trails .card", 10), ("#twelve li", 12), ("#newf .tile", 4)): ok(g.locator(s).count() >= n, f"{s} has {g.locator(s).count()}, wanted {n}")
        g.screenshot(path=f"/tmp/long-take-{w}.png")
        for k in ("Series", "Film", ""):
            g.click(f'#ks [data-kind="{k}"]'); g.wait_for_timeout(200); ok(g.locator("#ess li").count() >= 8, f"few essentials for {k}")
        for v in ("list", "map", "browse", "trial", "you"):
            g.click(f"nav [data-v={v}]"); g.wait_for_timeout(300)
            ok(g.evaluate("document.documentElement.scrollWidth") <= w, f"{v} is wider than a {w}px screen")
        for f in [f for f in F if f["y"] == max(x["y"] for x in F)][-15:]:
            g.fill("#g", f["t"]); g.press("#g", "Enter"); g.wait_for_timeout(120)
            ok(f["t"] == g.inner_text("#sheet h2"), f"search does not open {f['t']}")
            if g.is_visible("#x"): g.click("#x")
        t, s = next((t, s) for t, s in json.load(open("src/scores.json")).items() if "mc" in s)
        g.fill("#g", t); g.press("#g", "Enter"); g.wait_for_timeout(150); ok(f"{s['mc']} out of 100" in g.inner_text("#sheet"), f"no score shown for {t}"); g.click("#x")
    b.close()
print("\n".join(bad) or "All checks passed"); sys.exit(bool(bad))

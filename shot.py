"""Full-page screenshots of pages served at http://127.0.0.1:8765 (the "signalitic-site" preview server).
Run:  python shot.py OUTNAME URLPATH [OUTNAME URLPATH ...]    -> _preview/redesign/OUTNAME-1280.png and -390.png
Also prints JS errors and any element wider than the 390 px phone screen."""
import os, shutil, sys, tempfile
import build, check_sites as C

here = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(here, "_preview", "redesign")
os.makedirs(OUT, exist_ok=True)
args = sys.argv[1:]
pairs = list(zip(args[0::2], args[1::2]))
browser = build.find_browser()
profile = tempfile.mkdtemp(prefix="signalitic-shot-")
page = C.Page(browser, profile, C.free_port())
try:
    for name, path in pairs:
        for w, mob in ((1280, False), (390, True)):
            page.viewport(w, 900, mob)
            page.go("http://127.0.0.1:8765/" + path.lstrip("/"), wait=2.5)
            errs = [e for e in page.errors() if "fonts.g" not in e]
            if errs: print(name, w, "JS errors:", errs[:3])
            if w == 390:
                sw = page.js("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)")
                bad = page.js("Array.from(document.querySelectorAll('body *')).filter(function(e){var r=e.getBoundingClientRect();return r.width>0 && r.right>392 && getComputedStyle(e).position!=='fixed'}).slice(0,5).map(function(e){return e.tagName+'.'+e.className}).join(' | ')")
                print(name, "@390 scrollWidth", sw, bad)
            h = page.js("document.documentElement.scrollHeight")
            p = os.path.join(OUT, "%s-%d.png" % (name, w))
            page.shot(p, w, mob)
            print(name, w, "height", h, "->", os.path.relpath(p, here))
finally:
    page.close()
    shutil.rmtree(profile, ignore_errors=True)

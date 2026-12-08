"""Builds the hosted site into docs/.
Run:  python build.py

1. Inlines styles.css, config.js and app.js into each page (self-contained files).
2. If Chrome or Edge is installed: saves each page with its lists already filled in,
   so the content is there even for a reader whose browser blocks JavaScript,
   and saves the capability statement as a real PDF.
Step 2 is skipped with a warning when no browser is found; the pages still work.
"""
import io, os, pathlib, re, shutil, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
docs = os.path.join(here, "docs")
PAGES = ("index.html", "capability-statement.html")
PDF = "Signalitic-Capability-Statement.pdf"
rd = lambda n: io.open(os.path.join(here, n), encoding="utf-8").read()


def inline():
    css, cfg, app = rd("styles.css"), rd("config.js"), rd("app.js")
    os.makedirs(docs, exist_ok=True)
    for page in PAGES:
        h = rd(page)
        h = h.replace('<link rel="stylesheet" href="styles.css">', "<style>\n" + css + "\n</style>")
        h = h.replace('<script src="config.js"></script>', "<script>\n" + cfg + "\n</script>")
        h = h.replace('<script src="app.js"></script>', "<script>\n" + app + "\n</script>")
        assert "styles.css" not in h and 'src="config.js"' not in h and 'src="app.js"' not in h, page
        io.open(os.path.join(docs, page), "w", encoding="utf-8", newline="\n").write(h)
        print("inlined   ", page, len(h), "bytes")
    io.open(os.path.join(docs, ".nojekyll"), "w").write("")


def find_browser():
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p):
            return p
    return shutil.which("chrome") or shutil.which("chromium") or shutil.which("msedge")


def headless(browser, profile, *args):
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
           "--user-data-dir=" + profile, "--virtual-time-budget=6000"] + list(args)
    return subprocess.run(cmd, capture_output=True, timeout=120)


def prerender(browser, profile):
    for page in PAGES:
        path = os.path.join(docs, page)
        before = io.open(path, encoding="utf-8").read()
        r = headless(browser, profile, "--dump-dom", pathlib.Path(path).as_uri())
        dom = r.stdout.decode("utf-8", "replace").strip()
        # sanity: must be the whole page with the script-built lists in it
        ok = dom.lower().startswith("<!doctype html") and dom.rstrip().endswith("</html>") and "SIGNALITIC INC" in dom
        if page == "index.html":
            ok = ok and "<tr><td" in dom and dom.count("<li") > 20
        if not ok or len(dom) < len(before):
            print("WARNING: could not prerender", page, "- keeping the plain inlined page")
            continue
        # the 'js' class is set again by the page's own script when JavaScript runs
        dom = re.sub(r'<html lang="en" class="js">', '<html lang="en">', dom, count=1)
        io.open(path, "w", encoding="utf-8", newline="\n").write(dom + "\n")
        print("prerendered", page, len(dom), "bytes")


def make_pdf(browser, profile):
    src = os.path.join(docs, "capability-statement.html")
    out = os.path.join(docs, PDF)
    if os.path.exists(out):
        os.remove(out)
    headless(browser, profile, "--no-pdf-header-footer", "--print-to-pdf=" + out, pathlib.Path(src).as_uri())
    if os.path.exists(out) and os.path.getsize(out) > 10000:
        print("pdf       ", PDF, os.path.getsize(out), "bytes")
    else:
        print("WARNING: capability statement PDF was not created")


if __name__ == "__main__":
    inline()
    browser = find_browser()
    if not browser:
        print("WARNING: no Chrome or Edge found - skipped prerender and PDF")
        sys.exit(0)
    profile = tempfile.mkdtemp(prefix="signalitic-build-")
    try:
        prerender(browser, profile)
        make_pdf(browser, profile)
    finally:
        shutil.rmtree(profile, ignore_errors=True)

"""Builds the hosted site into docs/.
Run:  python build.py            (everything, about 15 minutes)
      python build.py shop/catalog.html [more pages]   (just those pages, no PDF)
      python build.py sites            (the sector sites: sites/<slug>/ -> sites-dist/<slug>/)
      python build.py sites/restroom-supply            (one sector site)
      add --fast to a sites build to inline only (no prerender; seconds instead of minutes)

1. Inlines styles.css, config.js and app.js into each page (self-contained files).
2. If Chrome or Edge is installed: saves each page with its lists already filled in,
   so the content is there even for a reader whose browser blocks JavaScript,
   and saves the capability statement as a real PDF.
Step 2 is skipped with a warning when no browser is found; the pages still work.

Every headless browser started here uses its own temporary --user-data-dir. It is never killed by name:
if one hangs, only processes whose command line contains that temporary folder are stopped, so a Chrome
you are using yourself (and its extensions) is never touched.
"""
import io, os, pathlib, re, shutil, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
docs = os.path.join(here, "docs")
SITES_SRC = os.path.join(here, "sites")
SITES_DIST = os.path.join(here, "sites-dist")
PAGES = ALL_PAGES = ("index.html", "capability-statement.html", "sample-quote.html", "shop/index.html", "shop/paper-products.html", "shop/catalog.html",
         "shop/janitorial.html", "shop/hygiene.html", "shop/office.html", "shop/packaging.html", "shop/safety-ppe.html",
         "shop/medical.html", "shop/batteries-lighting.html", "shop/tools-hardware.html", "shop/food-service.html",
         "shop/animal-care.html", "facilities/index.html", "primes/index.html")
PDF = "Signalitic-Capability-Statement.pdf"
rd = lambda n: io.open(os.path.join(here, n), encoding="utf-8").read()


SITE = "https://signalitic.net/"
FAVICON_SVG = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'><rect width='40' height='40' rx='9' fill='#061B33'/>"
               "<g transform='scale(.4)'><path d='M50 40 L80 52 L50 64 L20 52Z' fill='#F07A3C'/><path d='M20 52 L50 64 L50 90 L20 78Z' fill='#D9531B'/><path d='M50 64 L80 52 L80 78 L50 90Z' fill='#A83C0E'/><g transform='matrix(1,0.4,0,1,20,52)'><rect x='4' y='3' width='22' height='20' rx='2' fill='#FFFFFF'/><g transform='translate(3,1) scale(.24)'><path d='M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5' fill='none' stroke='#0A1F3C' stroke-width='14'/></g></g><path d='M42.2 29.5 A9 9 0 0 1 57.8 29.5' fill='none' stroke='#FFC21A' stroke-width='6'/><path d='M33.5 24.5 A19 19 0 0 1 66.5 24.5' fill='none' stroke='#FFC21A' stroke-width='6'/></g></svg>")


def write_seo_files():
    """robots.txt, sitemap.xml (every built page plus the capability PDF) and favicon.svg (N12, 2026-12-10)."""
    import datetime
    today = datetime.date.today().isoformat()
    urls = []
    for page in list(ALL_PAGES):   # every page, not just the ones a partial build touched (fix 12-12: a one-page build shrank the sitemap to 2 URLs)
        if not os.path.exists(os.path.join(docs, page)) or page == "sample-quote.html":   # robots.txt disallows it
            continue
        u = SITE + (page[:-len("index.html")] if page.endswith("index.html") else page)
        if u not in urls:
            urls.append(u)
    if os.path.exists(os.path.join(docs, "Signalitic-Capability-Statement.pdf")):
        urls.append(SITE + "Signalitic-Capability-Statement.pdf")
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    xml += ["  <url><loc>%s</loc><lastmod>%s</lastmod></url>" % (u, today) for u in urls]
    xml.append("</urlset>")
    io.open(os.path.join(docs, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write("\n".join(xml) + "\n")
    io.open(os.path.join(docs, "robots.txt"), "w", encoding="utf-8", newline="\n").write(
        "User-agent: *\nAllow: /\nDisallow: /sample-quote.html\n\nSitemap: %ssitemap.xml\n" % SITE)
    io.open(os.path.join(docs, "favicon.svg"), "w", encoding="utf-8", newline="\n").write(FAVICON_SVG + "\n")
    print("seo        sitemap.xml (%d urls), robots.txt, favicon.svg" % len(urls))


def inline():
    css, cfg, app = rd("styles.css"), rd("config.js"), rd("app.js")
    os.makedirs(docs, exist_ok=True)
    for page in PAGES:
        h = rd(page)
        pre = "../" if "/" in page else ""
        fac = os.path.join(here, "facilities", "facilities.css")
        for ref, text in ((pre + "styles.css", css), ("fed.css", rd("fed.css")), ("../shop/shop.css", rd("shop/shop.css")), ("shop.css", rd("shop/shop.css")),
                          ("facilities.css", io.open(fac, encoding="utf-8").read() if os.path.exists(fac) else ""), ("catalog.css", rd("shop/catalog.css"))):
            h = h.replace('<link rel="stylesheet" href="%s">' % ref, "<style>\n" + text + "\n</style>")
        h = h.replace('<script src="%sconfig.js"></script>' % pre, "<script>\n" + cfg + "\n</script>")
        h = h.replace('<script src="%sapp.js"></script>' % pre, "<script>\n" + app + "\n</script>")
        h = h.replace('<script src="search.js"></script>', "<script>\n" + rd("shop/search.js") + "\n</script>")
        assert 'src="search.js"' not in h, page
        if page == "shop/catalog.html":
            h = h.replace('<script src="catalog.js"></script>', "<script>\n" + rd("shop/catalog.js") + "\n</script>")
            assert 'src="catalog.js"' not in h, page
        if 'rel="canonical"' not in h:   # P17 12-13: Search Console "Duplicate without user-selected canonical" (/ and /index.html both 200)
            canon = SITE + (page[:-len("index.html")] if page.endswith("index.html") else page)
            h = h.replace("</head>", '<link rel="canonical" href="%s">\n</head>' % canon, 1)
            assert canon in h, page
        assert 'rel="stylesheet" href="' not in h.replace("fonts.googleapis.com", "") and 'src="%sconfig.js"' % pre not in h and 'src="%sapp.js"' % pre not in h, page
        os.makedirs(os.path.dirname(os.path.join(docs, page)), exist_ok=True)
        io.open(os.path.join(docs, page), "w", encoding="utf-8", newline="\n").write(h)
        print("inlined   ", page, len(h), "bytes")
    rest = os.path.join(here, "shop", "catalog-rest.json")     # the catalog's later product lines, fetched by catalog.js
    if "shop/catalog.html" in PAGES and os.path.exists(rest):
        shutil.copyfile(rest, os.path.join(docs, "shop", "catalog-rest.json"))
    sug = os.path.join(here, "shop", "catalog-suggest.json")   # item names for the header search typeahead (shop/search.js)
    if os.path.exists(sug) and any(p.startswith("shop/") for p in PAGES):
        shutil.copyfile(sug, os.path.join(docs, "shop", "catalog-suggest.json"))
    io.open(os.path.join(docs, ".nojekyll"), "w").write("")
    write_seo_files()


def site_slugs(only=None):
    if not os.path.isdir(SITES_SRC):
        return []
    found = sorted(d for d in os.listdir(SITES_SRC) if os.path.isfile(os.path.join(SITES_SRC, d, "index.html")))
    return [d for d in found if not only or d in only]


def inline_sites(slugs):
    """sites/<slug>/ (sources) -> sites-dist/<slug>/ : one standalone folder per site, all CSS, JS and catalog data inlined."""
    built = []
    for slug in slugs:
        src, dst = os.path.join(SITES_SRC, slug), os.path.join(SITES_DIST, slug)
        if os.path.isdir(dst):
            shutil.rmtree(dst)
        os.makedirs(dst)
        css = io.open(os.path.join(src, "site.css"), encoding="utf-8").read()
        js = {n: io.open(os.path.join(src, n), encoding="utf-8").read() for n in ("config.js", "app.js", "catalog.js", "fam.js") if os.path.exists(os.path.join(src, n))}
        for name in sorted(os.listdir(src)):
            if not name.endswith(".html"):
                continue
            h = io.open(os.path.join(src, name), encoding="utf-8").read()
            h = h.replace('<link rel="stylesheet" href="site.css">', "<style>\n" + css + "\n</style>")
            for n, text in js.items():
                h = h.replace('<script src="%s"></script>' % n, "<script>\n" + text + "\n</script>")
            assert 'href="site.css"' not in h and not re.search(r'<script src="(config|app|catalog|fam)\.js">', h), name
            out = os.path.join(dst, name)
            io.open(out, "w", encoding="utf-8", newline="\n").write(h)
            built.append(out)
            print("inlined   ", "sites-dist/%s/%s" % (slug, name), len(h), "bytes")
        import domains as DOM      # a domain we do not own is named nowhere in the built output; CNAME.example ships only once owned=True
        if DOM.DOMAINS.get(slug, {}).get("owned"):
            shutil.copyfile(os.path.join(src, "CNAME.example"), os.path.join(dst, "CNAME.example"))
        io.open(os.path.join(dst, ".nojekyll"), "w").write("")
    return built


def find_browser():
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p):
            return p
    return shutil.which("chrome") or shutil.which("chromium") or shutil.which("msedge")


def kill_profile(profile):
    """Stop only the browser processes that were started with this temporary profile folder."""
    if os.name != "nt" or not profile or "signalitic-build-" not in profile:
        return
    ps = ("Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -and $_.CommandLine.Contains('%s') -and $_.Name -match 'chrome|msedge' } "
          "| ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }") % profile.replace("'", "''")
    try:
        subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", ps], capture_output=True, timeout=60)
    except Exception:
        pass


def headless(browser, profile, *args):
    cmd = [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
           "--user-data-dir=" + profile, "--virtual-time-budget=6000"] + list(args)
    for attempt in (1, 2):   # a headless Chrome start now and then hangs; one retry is enough
        try:
            return subprocess.run(cmd, capture_output=True, timeout=120)
        except subprocess.TimeoutExpired:
            print("WARNING: headless browser timed out (attempt %d)" % attempt)
            kill_profile(profile)   # subprocess.run only stops the main process; this stops its helpers too, and nothing else
    return subprocess.CompletedProcess(cmd, 1, b"", b"")


def prerender(browser, profile, paths=None):
    """Save each built page with its script-built lists already in it. paths = absolute files (default: the docs/ pages)."""
    for path in (paths or [os.path.join(docs, p) for p in PAGES]):
        page = os.path.relpath(path, here).replace("\\", "/")
        before = io.open(path, encoding="utf-8").read()
        r = headless(browser, profile, "--dump-dom", pathlib.Path(path).as_uri())
        dom = r.stdout.decode("utf-8", "replace").strip()
        # sanity: must be the whole page with the script-built lists in it
        ok = dom.lower().startswith("<!doctype html") and dom.rstrip().endswith("</html>") and "SIGNALITIC INC" in dom
        if page == "docs/index.html":
            ok = ok and "<tr><td" in dom and dom.count("<li") > 20
        if "/" in page[5:] or page.startswith("sites-dist/"):
            ok = dom.lower().startswith("<!doctype html") and dom.rstrip().endswith("</html>")
        if page.endswith("/catalog.html"):
            ok = ok and 'class="ccard"' in dom
        if not ok or len(dom) < len(before):
            print("WARNING: could not prerender", page, "- keeping the plain inlined page")
            continue
        # the 'js' class is set again by the page's own script when JavaScript runs
        dom = re.sub(r'<html lang="en" class="js">', '<html lang="en">', dom, count=1)
        io.open(path, "w", encoding="utf-8", newline="\n").write(dom + "\n")
        print("prerendered", page, len(dom), "bytes")


GA_ID = "G-9C38MGE7NH"   # Google Analytics 4, account "Signalitic Inc" under carl@signalitic.net (Carl approved 2026-12-10)
GA_TAG = """<!-- Google Analytics: visits, plus the conversions: quote form sent and email link clicked -->
<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>
<script>
window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}
gtag('js',new Date());gtag('config','%s');
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="mailto:"]');if(a)gtag('event','email_click',{link_url:a.href});var t=e.target.closest&&e.target.closest('a[href^="tel:"]');if(t)gtag('event','phone_click',{link_url:t.href});},true);
document.addEventListener('submit',function(e){if(e.target&&e.target.id==='rfqForm')gtag('event','generate_lead',{form_id:'rfqForm'});},true);
</script>
""" % (GA_ID, GA_ID)


def add_analytics(paths):
    """Put the Google Analytics tag in each page's head. Runs after prerender, so the saved pages never hold a second copy."""
    for path in paths:
        if not os.path.exists(path):
            continue
        h = io.open(path, encoding="utf-8").read()
        if GA_ID in h or "</head>" not in h:
            continue
        h = h.replace("</head>", GA_TAG + "</head>", 1)
        io.open(path, "w", encoding="utf-8", newline="\n").write(h)
        print("analytics ", os.path.relpath(path, here).replace("\\", "/"))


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
    args = sys.argv[1:]
    site_args = [a for a in args if a == "sites" or a.startswith("sites/")]
    only = [a for a in args if a in PAGES]
    if site_args:
        wanted = [a.split("/", 1)[1].strip("/") for a in site_args if "/" in a]
        slugs = site_slugs(wanted or None)
        if not slugs:
            sys.exit("no sector sites found in sites/ (run python sites.py first)")
        built = inline_sites(slugs)
        if "--fast" in args:
            sys.exit(0)
        browser = find_browser()
        if not browser:
            print("WARNING: no Chrome or Edge found - skipped prerender")
            sys.exit(0)
        profile = tempfile.mkdtemp(prefix="signalitic-build-")
        try:
            prerender(browser, profile, built)
        finally:
            kill_profile(profile)
            shutil.rmtree(profile, ignore_errors=True)
        sys.exit(0)
    if only:
        PAGES = tuple(only)
    inline()
    browser = find_browser()
    if not browser:
        print("WARNING: no Chrome or Edge found - skipped prerender and PDF")
        add_analytics([os.path.join(docs, p) for p in PAGES])
        sys.exit(0)
    profile = tempfile.mkdtemp(prefix="signalitic-build-")
    try:
        prerender(browser, profile)
        if not only:
            make_pdf(browser, profile)
    finally:
        kill_profile(profile)
        shutil.rmtree(profile, ignore_errors=True)
        add_analytics([os.path.join(docs, p) for p in PAGES])

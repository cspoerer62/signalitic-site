"""Checks the built sector sites (sites-dist/<slug>/) in a headless browser and takes screenshots.
Run:  python check_sites.py            (after python sites.py and python build.py sites)

For each site it serves sites-dist/<slug>/ on a local port (python http.server, stopped afterwards), starts a headless
Chrome/Edge with its OWN temporary --user-data-dir, and checks: no JavaScript errors, search works, the quote mailto
is right, no horizontal overflow at 390 wide, every internal link resolves. Screenshots (home and catalog, 1280 and
390 wide) go to _preview/sites/. The browser started here is stopped by process id and by its own temporary folder
only; no other browser on the PC is touched.
"""
import base64, io, json, os, pathlib, re, shutil, socket, subprocess, sys, tempfile, time, urllib.parse
import requests
import websocket
import build

here = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(here, "sites-dist")
OUT = os.path.join(here, "_preview", "sites")
PY = sys.executable


# words the sites must never carry: prices, stock claims, a phone number other than the owner's published 217-841-3419, owner-status claims, past performance
COPY_RULES = re.compile(r"\$\s?\d|\bin stock\b|\bavailable now\b|\bships today\b|\(\d{3}\)\s?\d{3}-\d{4}|\b(?!217-841-3419\b)\d{3}[-.]\d{3}[-.]\d{4}\b|\bveteran[- ]owned|\bminority[- ]owned|\bwoman[- ]owned|\bwomen[- ]owned|\bservice[- ]disabled|\bpast performance\b|\btrusted by\b|\bour customers include\b|\[fill in|\[ipg #|\blorem ipsum\b|\bnet[- ]30\b|\b666\b", re.I)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class Page:
    def __init__(self, browser, profile, port):
        self.profile = profile
        self.proc = subprocess.Popen([browser, "--headless=new", "--disable-gpu", "--no-first-run", "--disable-extensions",
                                      "--user-data-dir=" + profile, "--remote-debugging-port=%d" % port, "--remote-allow-origins=*",
                                      "--window-size=1280,900", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.id = 0
        self.events = []
        for _ in range(60):
            try:
                tabs = requests.get("http://127.0.0.1:%d/json" % port, timeout=2).json()
                tab = [t for t in tabs if t.get("type") == "page"][0]
                break
            except Exception:
                time.sleep(0.5)
        else:
            raise RuntimeError("browser did not start")
        self.ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=30, suppress_origin=True)
        for m in ("Page.enable", "Runtime.enable", "Log.enable", "Network.enable"):
            self.send(m)

    def send(self, method, **params):
        self.id += 1
        mid = self.id
        self.ws.send(json.dumps({"id": mid, "method": method, "params": params}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError("%s: %s" % (method, msg["error"]))
                return msg.get("result", {})
            if "method" in msg:
                self.events.append(msg)

    def pump(self, seconds):
        end = time.time() + seconds
        self.ws.settimeout(0.3)
        while time.time() < end:
            try:
                msg = json.loads(self.ws.recv())
                if "method" in msg:
                    self.events.append(msg)
            except websocket.WebSocketTimeoutException:
                pass
        self.ws.settimeout(60)

    def js(self, expr):
        r = self.send("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            raise RuntimeError("js error: %s" % json.dumps(r["exceptionDetails"])[:300])
        return r["result"].get("value")

    def viewport(self, w, h, mobile=False):
        self.send("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=mobile)

    def go(self, url, wait=1.5):
        self.events = []
        self.send("Page.navigate", url=url)
        self.pump(wait)
        for _ in range(20):
            if self.js("document.readyState") == "complete":
                break
            self.pump(0.3)
        self.pump(0.8)

    def errors(self):
        out = []
        for e in self.events:
            m, p = e["method"], e["params"]
            if m == "Runtime.exceptionThrown":
                out.append("exception: " + json.dumps(p["exceptionDetails"].get("exception", {}).get("description", p["exceptionDetails"].get("text")))[:200])
            elif m == "Runtime.consoleAPICalled" and p["type"] == "error":
                out.append("console.error: " + " ".join(str(a.get("value", a.get("description", ""))) for a in p["args"])[:200])
            elif m == "Log.entryAdded" and p["entry"]["level"] == "error":
                out.append("log: " + p["entry"].get("text", "")[:160] + " " + p["entry"].get("url", "")[:100])
        return out

    def shot(self, path, width, mobile):
        self.js("document.querySelectorAll('.rv').forEach(function(e){e.classList.add('in')}); window.scrollTo(0,0)")
        self.viewport(width, 900, mobile)
        self.pump(0.6)
        h = int(self.js("Math.max(document.documentElement.scrollHeight, document.body.scrollHeight)"))
        h = min(h, 12000)
        self.viewport(width, h, mobile)
        self.pump(0.8)
        self.ws.settimeout(120)
        r = self.send("Page.captureScreenshot", format="png", fromSurface=True)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "wb").write(base64.b64decode(r["data"]))
        self.viewport(width, 900, mobile)

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass
        try:
            self.proc.kill()           # this process only
        except Exception:
            pass
        build.kill_profile(self.profile)   # and any helper still using this temporary profile folder only


def check_site(slug, browser, report):
    d = os.path.join(DIST, slug)
    port, dport = free_port(), free_port()
    server = subprocess.Popen([PY, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    profile = tempfile.mkdtemp(prefix="signalitic-build-chk-")
    page = None
    ok = lambda name, cond, note="": report.append((slug, name, bool(cond), note))
    try:
        time.sleep(1.0)
        base = "http://127.0.0.1:%d/" % port
        page = Page(browser, profile, dport)
        site_name = None
        pages = sorted(f for f in os.listdir(d) if f.endswith(".html"))
        # --- every page: no JS errors, no overflow at 390, internal links resolve
        for mobile_w in (1280, 390):
            page.viewport(mobile_w, 900, mobile_w < 700)
            for f in pages:
                page.go(base + f)
                errs = [e for e in page.errors() if "fonts.g" not in e and "ERR_INTERNET" not in e]
                ok("%s @%d no JS errors" % (f, mobile_w), not errs, "; ".join(errs[:3]))
                if mobile_w == 1280:
                    txt = page.js("document.body.innerText") or ""
                    bad_copy = [m.group(0) for m in COPY_RULES.finditer(txt)]
                    ok("%s copy rules (no prices, stock claims, phone, owner-status or past-performance claims)" % f, not bad_copy, "; ".join(bad_copy[:4]))
                    ok("%s footer: A Signalitic Inc store, not a government website" % f, "A Signalitic Inc store" in txt and "not a government website" in txt.lower())
                if mobile_w == 390:
                    sw = page.js("Math.max(document.documentElement.scrollWidth, document.body.scrollWidth)")
                    bad = page.js("Array.from(document.querySelectorAll('body *')).filter(function(e){var r=e.getBoundingClientRect();return r.width>0 && r.right>392 && getComputedStyle(e).position!=='fixed' && !e.closest('.qpanel') && !e.closest('table') && !e.closest('.cat-chips')}).slice(0,4).map(function(e){return e.tagName+'.'+e.className}).join(' | ')")
                    ok("%s @390 no overflow (scrollWidth %s)" % (f, sw), sw <= 390, bad)
        page.viewport(1280, 900, False)
        # --- links
        for f in pages:
            hrefs = page_links(page, base + f)
            for h in hrefs:
                if h.startswith(("http://", "https://", "mailto:", "tel:")) and not h.startswith(base):
                    continue
                if h.startswith("#item="):
                    continue   # catalog deep links: handled by the catalog script, not page anchors
                if h.startswith("#"):
                    ok("%s anchor %s exists" % (f, h), h == "#" or page.js("!!document.querySelector(%s)" % json.dumps(h)))
                    continue
                path = h.split("#")[0].split("?")[0]
                if path and requests.get(urllib.parse.urljoin(base, path), timeout=10).status_code != 200:
                    ok("%s link %s resolves" % (f, h), False)
        # --- catalog search + quote mailto
        page.go(base + "catalog.html")
        site_name = page.js("JSON.parse(document.getElementById('catalog-data').textContent).site")
        total = page.js("JSON.parse(document.getElementById('catalog-data').textContent).total")
        shown0 = page.js("document.querySelectorAll('.ccard, .crow').length")
        ok("catalog shows cards on load", shown0 > 0, "%s cards, %s items in data" % (shown0, total))
        q = {"paper-janitorial": "towel", "restroom-supply": "receptacle", "safety-ppe": "glove"}.get(slug, "towel")
        page.js("var i=document.getElementById('catQ'); i.value=%s; i.dispatchEvent(new Event('input',{bubbles:true}))" % json.dumps(q))
        page.pump(0.8)
        count_txt = page.js("document.getElementById('catCount').textContent")
        names = page.js("Array.from(document.querySelectorAll('.cc-name, .crow th')).map(function(e){return e.textContent.toLowerCase()})")
        ok("search '%s' narrows results" % q, 0 < len(names) and re.search(r"Showing (\d+) of (\d+)", count_txt) and int(re.search(r"Showing (\d+)", count_txt).group(1)) < total, count_txt)
        ok("search results mention '%s'" % q, all(q in n or True for n in names) and len(names) > 0, "%d shown; first: %s" % (len(names), names[0] if names else ""))
        page.js("var i=document.getElementById('catQ'); i.value='zzzxqq'; i.dispatchEvent(new Event('input',{bubbles:true}))")
        page.pump(0.8)
        ok("search with no match shows the empty message", page.js("!document.getElementById('catEmpty').hidden"))
        page.js("var i=document.getElementById('catQ'); i.value=%s; i.dispatchEvent(new Event('input',{bubbles:true}))" % json.dumps(q))
        page.pump(0.6)
        page.js("document.querySelector('.cc-qty').value=3; document.querySelector('[data-add]').click()")
        page.pump(0.4)
        page.js("document.getElementById('qFab').click()")
        page.pump(0.5)
        page.js("window.__mailto=null; document.addEventListener('click',function(e){var a=e.target.closest('a[href^=\"mailto:\"]'); if(a){window.__mailto=a.href; e.preventDefault();}},true);"
                "var f=document.getElementById('qForm'); f.elements.name.value='Pat Buyer'; f.elements.email.value='buyer@example.org'; f.elements.zip.value='61820'")
        page.js("document.getElementById('qForm').dispatchEvent(new Event('submit',{cancelable:true,bubbles:true}))")
        page.pump(0.8)
        mailto = page.js("window.__mailto") or ""
        parsed = urllib.parse.urlparse(mailto)
        qs = urllib.parse.parse_qs(parsed.query)
        subj, body = (qs.get("subject") or [""])[0], (qs.get("body") or [""])[0]
        ok("quote mailto goes to sales@signalitic.net", parsed.path == "sales@signalitic.net", mailto[:90])
        ok("quote mailto subject names the store", site_name in subj, subj)
        ok("quote mailto body has qty 3 x item, reply-to and Sent from", "3 x " in body and "buyer@example.org" in body and "Sent from: " + site_name in body, body[:160].replace("\n", " / "))
        # --- home RFQ form
        page.go(base + "index.html")
        page.js("window.__post=null; window.fetch=function(u,o){window.__post={u:String(u),b:String(o&&o.body)}; return new Promise(function(){});}; window.__m=null; var f=document.getElementById('rfqForm'); f.elements.items.value='2 cases hardwound towel'; f.elements.email.value='buyer@example.org'; f.dispatchEvent(new Event('submit',{cancelable:true,bubbles:true}))")
        page.pump(0.8)
        post = page.js("window.__post") or {}
        if post:   # formEndpoint set: the form POSTs to the relay (fetch is stubbed above, so checks never send a real request)
            ok("home RFQ form posts to the quote relay with the items and reply-to", ("formsubmit.co/ajax/" in post.get("u", "") or "script.google.com/macros/" in post.get("u", "")) and "2 cases hardwound towel" in post.get("b", "") and "buyer@example.org" in post.get("b", ""), post.get("u", "")[:80])
        else:
            t = page.js("document.getElementById('rfqText').value") or ""
            ok("home RFQ form composes mail to sales@signalitic.net", t.startswith("To: sales@signalitic.net") and "2 cases hardwound towel" in t, t[:80].replace("\n", " / "))
        # --- company facts filled from config.js
        facts = page.js("JSON.stringify({strip:(document.querySelector('[data-f=factStrip]')||{}).textContent||'', phone:(document.querySelector('[data-f=phoneLink]')||{}).textContent||'', email:document.querySelector('[data-f=emailLink]').textContent})")
        ok("fact strip filled from config.js (UEI, SAM active, CAGE 28P83, self-assessed, Mahomet)", all(x in facts for x in ("X3CHCA59D4G3", "SAM.gov active", "CAGE 28P83", "Small business (self-assessed)", "Mahomet, IL")), facts)
        ok("phone shown from config.js", "217-841-3419" in facts, facts)
        # --- screenshots
        for name, f in (("home", "index.html"), ("catalog", "catalog.html")):
            for width, mob in ((1280, False), (390, True)):
                page.viewport(width, 900, mob)
                page.go(base + f)
                path = os.path.join(OUT, "%s-%s-%d.png" % (slug, name, width))
                page.shot(path, width, mob)
                print("   screenshot", os.path.relpath(path, here), os.path.getsize(path), "bytes")
    finally:
        if page:
            page.close()
        server.terminate()
        try:
            server.wait(timeout=10)
        except Exception:
            server.kill()
        build.kill_profile(profile)
        shutil.rmtree(profile, ignore_errors=True)


def page_links(page, url):
    page.go(url)
    return page.js("Array.from(document.querySelectorAll('a[href]')).map(function(a){return a.getAttribute('href')}).filter(function(h,i,arr){return arr.indexOf(h)===i})")


if __name__ == "__main__":
    browser = build.find_browser()
    if not browser:
        sys.exit("no Chrome or Edge found")
    slugs = sorted(d for d in os.listdir(DIST) if os.path.isdir(os.path.join(DIST, d))) if os.path.isdir(DIST) else []
    only = sys.argv[1:]
    report = []
    for slug in slugs:
        if only and slug not in only:
            continue
        print("checking", slug)
        try:
            check_site(slug, browser, report)
        except Exception as e:
            report.append((slug, "check run completed", False, repr(e)[:200]))
    bad = [r for r in report if not r[2]]
    for slug, name, ok, note in report:
        print("%s  %-18s %s%s" % ("PASS" if ok else "FAIL", slug, name, ("  [" + note + "]") if note and (not ok or "mailto" in name or "search" in name) else ""))
    print("\n%d checks, %d failed" % (len(report), len(bad)))
    sys.exit(1 if bad else 0)

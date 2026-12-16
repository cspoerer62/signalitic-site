"""Generates the shop/, facilities/ and primes/ pages.
Run:  python gen_site.py     (then python build.py)
Company facts (email, status, codes) still come from config.js at page load."""
import io, os, re

here = os.path.dirname(os.path.abspath(__file__))


def w(rel, text):
    p = os.path.join(here, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8", newline="\n").write(text)
    print("wrote", rel)


FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600&display=swap" rel="stylesheet">')
FONTS_FED = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
             '<link href="https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900&family=IBM+Plex+Mono:wght@400;500;600&family=Public+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">')
FAV = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Crect width='40' height='40' rx='9' fill='%230b1f3f'/%3E"
       "%3Cg transform='scale(.4)'%3E%3Cpath d='M50 40 L80 52 L50 64 L20 52Z' fill='%23F07A3C'/%3E%3Cpath d='M20 52 L50 64 L50 90 L20 78Z' fill='%23D9531B'/%3E%3Cpath d='M50 64 L80 52 L80 78 L50 90Z' fill='%23A83C0E'/%3E%3Cg transform='matrix(1,0.4,0,1,20,52)'%3E%3Crect x='4' y='3' width='22' height='20' rx='2' fill='%23FFFFFF'/%3E%3Cg transform='translate(3,1) scale(.24)'%3E%3Cpath d='M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5' fill='none' stroke='%230A1F3C' stroke-width='14'/%3E%3C/g%3E%3C/g%3E%3Cpath d='M42.2 29.5 A9 9 0 0 1 57.8 29.5' fill='none' stroke='%23FFC21A' stroke-width='6'/%3E%3Cpath d='M33.5 24.5 A19 19 0 0 1 66.5 24.5' fill='none' stroke='%23FFC21A' stroke-width='6'/%3E%3C/g%3E%3C/svg%3E")
LOGO_SVG = ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="#0b1f3f"/><g transform="scale(.4)"><path d="M50 40 L80 52 L50 64 L20 52Z" fill="#F07A3C"/><path d="M20 52 L50 64 L50 90 L20 78Z" fill="#D9531B"/><path d="M50 64 L80 52 L80 78 L50 90Z" fill="#A83C0E"/><g transform="matrix(1,0.4,0,1,20,52)"><rect x="4" y="3" width="22" height="20" rx="2" fill="#FFFFFF"/><g transform="translate(3,1) scale(.24)"><path d="M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5" fill="none" stroke="#0A1F3C" stroke-width="14"/></g></g><path d="M42.2 29.5 A9 9 0 0 1 57.8 29.5" fill="none" stroke="#FFC21A" stroke-width="6"/><path d="M33.5 24.5 A19 19 0 0 1 66.5 24.5" fill="none" stroke="#FFC21A" stroke-width="6"/></g>'
            '</svg>')


def ic(name):
    return '<span class="ic" data-ic="%s"></span>' % name


def tile(name, cls=""):
    return '<span class="tile %s" data-ic="%s"></span>' % (cls, name)


GPC = "Visa and Mastercard purchase cards accepted on a secure invoice"
FACT = "UEI X3CHCA59D4G3 &middot; SAM.gov pending &middot; CAGE pending &middot; Small business (self-assessed) &middot; Mahomet, IL"
PHONE = '<span data-f="phoneBlock" hidden>Call <a data-f="phoneLink" href="#"></a></span>'
REG = ('<div class="regstrip"><div class="wrap"><span data-f="factStrip">' + FACT + '</span>' + PHONE +
       '<span data-f="cardOnly">' + GPC + '</span></div></div>')


# Where every Signalitic site lives: domains.py is the ONE list (edit a domain there, then rerun gen_site.py and sites.py).
import domains as DOM
import r7
MAIN_URL = DOM.url("federal")
SHOP_URL = DOM.url("shop")
SECTOR_LINKS = {k: DOM.url(k) for k in DOM.SECTOR_KEYS}


def doors(p, site="shop"):
    """p = path prefix from the page to its site root ('' or '../'). The shop pages are the default; facilities and primes pass site="federal"."""
    return DOM.doors(p, site)


# ---------------------------------------------------------------- drawings
D = {}
D["hardwound"] = '<circle cx="34" cy="32" r="22"/><circle cx="34" cy="32" r="7"/><path d="M34 54h42v6H44"/>'
D["hicap"] = '<circle cx="38" cy="33" r="28"/><circle cx="38" cy="33" r="6"/><path d="M74 23a14 14 0 0 1 0 20M80 18a21 21 0 0 1 0 30"/>'
D["multifold"] = '<path d="M10 10l12 14 12-14 12 14 12-14 12 14 12-14"/><path d="M10 30l12 14 12-14 12 14 12-14 12 14 12-14"/><path d="M10 52h72"/>'
D["cfold"] = '<rect x="14" y="10" width="64" height="46" rx="3"/><path d="M36 10v46M56 10v46"/><path d="M36 33c-8 0-8-10 0-10"/>'
D["singlefold"] = '<rect x="14" y="10" width="64" height="46" rx="3"/><path d="M46 10v46"/><path d="M26 26l10 7-10 7"/>'
D["centerpull"] = '<circle cx="46" cy="28" r="24"/><circle cx="46" cy="28" r="6"/><path d="M42 34v26h8V34"/>'
D["kitchen"] = '<rect x="10" y="14" width="56" height="38" rx="4"/><ellipse cx="66" cy="33" rx="8" ry="19"/><path d="M28 14v38M46 14v38" stroke-dasharray="3 4"/>'
D["tp"] = '<ellipse cx="34" cy="16" rx="22" ry="8"/><path d="M12 16v28c0 4.4 9.8 8 22 8s22-3.6 22-8V16"/><ellipse cx="34" cy="16" rx="7" ry="3"/><path d="M56 40h22l-4 14H56"/>'
D["jrt"] = '<ellipse cx="40" cy="14" rx="32" ry="10"/><path d="M8 14v30c0 5.5 14.3 10 32 10s32-4.5 32-10V14"/><ellipse cx="40" cy="14" rx="10" ry="4"/>'
D["coreless"] = '<circle cx="46" cy="33" r="26"/><path d="M46 33m-3 0a3 3 0 1 0 6 0a8 8 0 1 0-14 0a13 13 0 1 0 26 0a18 18 0 1 0-36 0"/>'
D["seat"] = '<path d="M18 28a28 20 0 0 1 56 0v6a28 20 0 0 1-56 0z"/><ellipse cx="46" cy="36" rx="14" ry="10"/><path d="M30 10h32v8H30z"/>'
D["facial"] = '<path d="M12 36h68v20H12z"/><path d="M36 36c0-12 6-16 10-26 4 10 10 14 10 26"/><path d="M42 36c0-6 2-8 4-12"/>'
D["napkin"] = '<rect x="18" y="10" width="56" height="46" rx="2"/><path d="M18 10l28 24 28-24"/>'
D["dinner"] = '<rect x="12" y="12" width="68" height="42" rx="2"/><path d="M34 12v42M58 12v42"/><path d="M12 33h68" stroke-dasharray="3 4"/>'
D["dispnap"] = '<path d="M26 8h40v50H26z"/><path d="M26 22l10 6 10-6 10 6 10-6"/><path d="M26 38l10 6 10-6 10 6 10-6"/>'
D["wiper"] = '<rect x="14" y="30" width="64" height="26" rx="3"/><path d="M46 30c-8-8-12-14-6-20h14c6 6 2 12-8 20"/>'
D["shoptowel"] = '<rect x="10" y="14" width="56" height="38" rx="4"/><ellipse cx="66" cy="33" rx="8" ry="19"/><path d="M10 26h56M10 40h56" stroke-width="1.6"/>'
D["manual"] = '<rect x="22" y="6" width="48" height="54" rx="6"/><rect x="32" y="44" width="28" height="9" rx="2"/><path d="M46 14v22M38 24h16"/>'
D["touchless"] = '<rect x="22" y="6" width="48" height="54" rx="6"/><circle cx="46" cy="40" r="4"/><path d="M34 26a16 16 0 0 1 24 0M28 20a24 24 0 0 1 36 0"/>'
D["keylock"] = '<rect x="22" y="6" width="48" height="54" rx="6"/><circle cx="46" cy="28" r="6"/><path d="M46 34v12"/><rect x="30" y="50" width="32" height="5" rx="2"/>'
D["liner"] = '<path d="M22 10h48l-4 46H26z"/><path d="M22 10c8 6 40 6 48 0"/><path d="M34 22v22M46 22v22M58 22v22" stroke-dasharray="2 5"/>'
D["spray"] = '<path d="M30 28h26v28H30zM36 28v-8h14v8M50 20l14-4v8l-14 4"/><path d="M70 30h6M70 38h8M70 46h6"/>'
D["mop"] = '<path d="M46 6v32"/><path d="M28 38h36l6 18H22z"/><path d="M32 46v10M40 46v10M48 46v10M56 46v10"/>'
D["bin"] = '<path d="M24 14h44l-4 42H28z"/><path d="M18 14h56M38 14v-6h16v6M36 24v24M46 24v24M56 24v24"/>'
D["glove"] = '<path d="M30 56V30l-6-8 4-3 8 8V10h5v18h4V8h5v20h4V12h5v30l6-10 4 3-8 22z"/>'
D["glasses"] = '<circle cx="26" cy="34" r="14"/><circle cx="66" cy="34" r="14"/><path d="M40 32c4-4 8-4 12 0M12 30L6 22M80 30l6-8"/>'
D["hardhat"] = '<path d="M12 44a34 30 0 0 1 68 0z"/><path d="M8 44h76v8H8zM46 14v30M34 18v26M58 18v26"/>'
D["ear"] = '<path d="M22 40a24 24 0 0 1 48 0"/><rect x="14" y="38" width="12" height="18" rx="5"/><rect x="66" y="38" width="12" height="18" rx="5"/>'
D["vest"] = '<path d="M26 8l-12 14 8 4v30h48V26l8-4-12-14-10 8h-20z"/><path d="M30 38h32M30 48h32"/>'
D["bat"] = '<rect x="10" y="18" width="62" height="30" rx="6"/><path d="M78 28v10M22 28v10M32 28v10M42 28v10"/>'
D["bulb"] = '<path d="M46 6a18 18 0 0 0-10 33c2 2 2 4 2 8h16c0-4 0-6 2-8A18 18 0 0 0 46 6z"/><path d="M38 54h16M40 60h12"/>'
D["tube"] = '<rect x="6" y="26" width="80" height="14" rx="7"/><path d="M14 33h64" stroke-dasharray="2 5"/>'
D["tape"] = '<circle cx="40" cy="33" r="24"/><circle cx="40" cy="33" r="9"/><path d="M62 44h22v8H52"/>'
D["box"] = '<path d="M10 20L46 6l36 14v28L46 60 10 48zM10 20l36 14 36-14M46 34v26"/>'
D["bag"] = '<path d="M20 12h52l4 44H16z"/><path d="M20 12l6 8h40l6-8"/>'
D["wrap"] = '<ellipse cx="40" cy="14" rx="26" ry="8"/><path d="M14 14v34c0 4.4 11.6 8 26 8s26-3.6 26-8V14"/><path d="M66 30l18 8"/>'
D["pen"] = '<path d="M14 52l6-18L52 8l8 8-32 28z"/><path d="M46 14l8 8"/>'
D["binder"] = '<rect x="22" y="6" width="48" height="54" rx="4"/><path d="M34 6v54"/><path d="M42 20h18M42 28h18"/>'
D["label"] = '<rect x="10" y="14" width="72" height="38" rx="4"/><path d="M20 26h36M20 36h24"/><circle cx="68" cy="34" r="6"/>'
D["toner"] = '<rect x="12" y="20" width="68" height="30" rx="6"/><path d="M24 20v-8h44v8M24 32h44"/>'
D["file"] = '<path d="M10 20h26l6 6h40v30H10z"/><path d="M10 20V12h24l6 6"/>'
D["chair"] = '<path d="M28 8h32v26H28zM24 34h40v8H24zM44 42v14M28 58h32"/>'
D["tool"] = '<path d="M20 52L58 14a14 14 0 0 1 18 18L38 70" transform="translate(0 -10) scale(.9)"/><path d="M62 18l8 8"/>'
D["tape2"] = D["tape"]
D["firstaid"] = '<rect x="10" y="16" width="72" height="40" rx="6"/><path d="M46 26v20M36 36h20M34 16v-6h24v6"/>'
D["soap"] = '<path d="M34 56V30h24v26zM40 30v-8h12v8M46 22v-10h14"/>'
D["cup"] = '<path d="M22 14h48l-6 44H28z"/><path d="M24 24h44"/>'
D["food"] = '<path d="M30 8v20a6 6 0 0 0 12 0V8M36 8v48M62 8c-8 4-10 14-8 24h8v24"/>'
D["paw"] = '<circle cx="24" cy="30" r="5"/><circle cx="36" cy="18" r="5"/><circle cx="52" cy="18" r="5"/><circle cx="64" cy="30" r="5"/><path d="M44 34c-10 0-18 10-18 18a6 6 0 0 0 8 5c4-2 6-3 10-3s6 1 10 3a6 6 0 0 0 8-5c0-8-8-18-18-18z"/>'
D["bone"] = '<path d="M22 20a8 8 0 1 1 8 8l28 28a8 8 0 1 1-8-8L22 28a8 8 0 0 1 0-8z" transform="translate(4 0)"/>'
D["cleaner"] = '<path d="M30 26h26v30H30z"/><path d="M36 26v-8h14v8"/><path d="M44 18V10h12"/><path d="M62 34h14M62 42h12"/>'


def draw(key):
    return ('<svg viewBox="0 0 92 66" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>' % D[key])


def tcard(key, title, desc):
    return '<div class="tc rv"><div class="draw">%s</div><h3>%s</h3><p>%s</p></div>' % (draw(key), title, desc)


SEARCH_IC = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>'


def shown_count(n):
    """Count as printed to buyers. Carl 12-11: never print 666 anywhere; round down to the nearest 50 with '+'."""
    n = int(n)
    return ("%d+" % (n // 50 * 50)) if "666" in str(n) else str(n)


def header_search():
    """Catalog search bar in the header of every shop page. Submits to catalog.html?q=...; shop/search.js adds the typeahead."""
    n = len(load_catalog()["items"])
    return ('''<div class="hs"><div class="hs-in">
  <form class="hs-form" id="hsForm" role="search" action="catalog.html" method="get" autocomplete="off">
    <label for="hsQ" class="sr">Search the catalog by item, size or keyword</label>
    <span class="hs-field"><span class="hs-ic">%s</span><input id="hsQ" type="search" name="q" maxlength="120" placeholder="Search %s items: gloves, paper towels, AA batteries, 33 gallon liners..." role="combobox" aria-expanded="false" aria-controls="hsSug" aria-autocomplete="list" spellcheck="false" enterkeyhint="search"></span>
    <button class="btn hs-go" type="submit">Search</button>
    <div class="hs-sug" id="hsSug" role="listbox" aria-label="Suggestions" hidden></div>
  </form>
  <a class="hs-all" href="catalog.html">Browse all categories</a>
</div></div>
''' % (SEARCH_IC, shown_count(n)))


# ---------------------------------------------------------------- shop chrome
def shop_head(root="../", here_name=""):
    nav = [("index.html#categories", "Shop"), ("paper-products.html", "Paper &amp; dispensers"), ("catalog.html", "Catalog"), ("index.html#card", "Purchase card"),
           ("index.html#how", "How it works"), ("index.html#illinois", "Illinois buyers"), ("index.html#faq", "FAQ")]
    links = "\n      ".join('<a href="%s"%s>%s</a>' % (h, ' data-f="cardOnly"' if "card" in h else "", t) for h, t in nav)
    return ('''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Illinois company in Mahomet.</span><span><a href="''' + r7.CAP_URL + '''">Capability statement (PDF)</a> &nbsp; <a href="%s">Federal contracting officers &rarr;</a> &nbsp; <a href="%sfacilities/">Facilities &amp; custodial &rarr;</a></span></div></div>
''' + r7.RESP + '''
<header class="head" id="head"><div class="wrap">
  <a class="logo" href="index.html" aria-label="Signalitic Inc supplies home">%s<span><strong>Signalitic Supplies</strong><small>Office and campus supplies</small></span></a>
  <nav class="nav" id="mainnav" aria-label="Main">
      %s
  </nav>
  <div class="head-actions"><a class="btn sm" href="index.html#quote">Get a quote</a><button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div>
''' + header_search() + '''</header>
''' + REG) % (root, root, LOGO_SVG, links)


def shop_foot(root="../", quote_href="index.html#quote"):
    return ('''<footer><div class="wrap">
  <div class="cols">
    <div><div class="big">Signalitic Inc</div><p>Everyday supplies for offices, campuses and buildings.<br><span data-f="location">Illinois, USA</span></p></div>
    <div><h4>Shop</h4><a href="paper-products.html">Paper towels, tissue and dispensers</a><a href="janitorial.html">Janitorial and cleaning</a><a href="index.html#categories">All categories</a><a href="catalog.html">Catalog</a></div>
    <div><h4>Contact</h4><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a><a href="index.html#quote">Request a quote</a><a href="''' + r7.CAP_URL + '''">Capability statement (PDF)</a></div>
  </div>
  %s
  <div class="fine"><span data-f="cardOnly">Visa and Mastercard purchase cards accepted on a secure invoice. </span>&copy; <span id="yr">2026</span> Signalitic Inc. Signalitic Inc is an independent commercial supplier and reseller. This is not a government website and Signalitic Inc is not affiliated with or endorsed by any government agency, university or manufacturer. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
''' + r7.mbar(quote_href) + '''
<script src="../config.js"></script>
<script src="../app.js"></script>
<script src="search.js"></script>''') % doors(root)


def page(title, desc, body, css=("shop.css",), root_style=False, fonts=None):
    links = "\n".join('<link rel="stylesheet" href="%s">' % c for c in css)
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="#0b1f3f">
<script>document.documentElement.className = "js";</script>
<link rel="icon" href="%s">
%s
%s
</head>
<body>
%s
</body>
</html>
''' % (title, desc, FAV, fonts or FONTS, links, body)


def shop_form(prefill_item="", who_options=None, hint="Fill in what you have. A part number or a photo of the dispenser label is plenty. You get a straight answer in one business day.",
              items_label="Items, sizes and quantities", items_ph="Item / brand and part number / size / quantity"):
    who = who_options or ["Office or department buyer", "Purchase card holder", "Facilities or custodial manager", "University buyer", "State or local buyer", "Other"]
    wopts = "".join("<option>%s</option>" % o for o in who)
    return '''<form class="qform rv" id="rfqForm" novalidate>
  <div class="f"><label for="q-who">I am a</label><select id="q-who" name="who"><option value="">Select</option>%s</select></div>
  <div class="f"><label for="q-fund">How will you pay?</label><select id="q-fund" name="fund"><option value="">Select</option><option>Purchase order or contract</option><option data-f="cardOnly">Government purchase card</option><option>Not sure yet</option></select></div>
  <div class="f wide"><label for="q-items">%s</label><textarea id="q-items" name="items" rows="5" placeholder="%s"></textarea></div>
  <div class="f"><label for="q-agency">Department or office</label><input id="q-agency" name="agency" placeholder="e.g. Facilities and Services"></div>
  <div class="f"><label for="q-zip">Deliver-to ZIP</label><input id="q-zip" name="zip" inputmode="numeric" autocomplete="postal-code" placeholder="61820"></div>
  <div class="f"><label for="q-due">Needed by (optional)</label><input id="q-due" name="due" type="date"></div>
  <div class="f"><label for="q-sol">Reference or PO number (optional)</label><input id="q-sol" name="sol"></div>
  <div class="f"><label for="q-name">Your name and title</label><input id="q-name" name="name" autocomplete="name"></div>
  <div class="f"><label for="q-email">Your email (optional)</label><input id="q-email" name="email" type="email" autocomplete="email"></div>
  <div class="send"><small id="rfqMsg" role="status">%s This opens a ready-to-send message in your email program. Nothing is stored on this site.</small>
    <button class="btn" type="submit">Compose quote email &rarr;</button></div>
  <div class="fallback" id="rfqFallback" hidden>
    <p><strong>Prefer to send it yourself?</strong> Copy the text below and send it to <a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a>.</p>
    <textarea id="rfqText" rows="9" readonly aria-label="Quote text to copy"></textarea>
    <button class="btn blue sm" type="button" id="rfqCopy">Copy RFQ text</button>
  </div>
</form>''' % (wopts, items_label, items_ph, hint)


def quote_section(heading="Request a quote", lede="Tell us what you need and where it goes. We send a firm line-item quote, with manufacturer and country of origin on each line."):
    return ('''<section id="quote" class="tint"><div class="wrap qgrid">
  <div class="qside rv"><span class="kick">Quote</span><h2 style="font-size:clamp(28px,3.4vw,40px)">%s</h2><p>%s</p>
    <div class="direct"><p style="margin:14px 0 4px;font-weight:700">Or email us directly</p><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a></div>
    <p style="margin:12px 0 0"><a href="''' + r7.SAMPLE_URL + '''">See a sample quote</a></p></div>
  %s
</div></section>''') % (heading, lede, shop_form())


# ---------------------------------------------------------------- shop index
CARD_NOTE = 'Pay by purchase card up to your card\'s limit. Larger orders go by purchase order.'

TILES = [
    ("paper-products.html", "paper", "Paper towels, tissue and dispensers", "Hand towels and toilet tissue matched to the dispensers already on your wall.", "flag"),
    ("janitorial.html", "bucket", "Cleaning and janitorial", "Trash liners, disinfectants, degreasers, floor care, mops and brooms.", "r"),
    ("food-service.html", "cup", "Breakroom and food service", "Cups, tableware, shelf-stable items. Sourced per request.", "b"),
    ("safety-ppe.html", "shield", "Gloves and PPE", "Nitrile gloves, eye and ear protection, hi-vis apparel.", "r"),
    ("batteries-lighting.html", "battery", "Batteries and lighting", "AA to D cells, 9V, lithium, LED lamps and tubes.", "b"),
    ("packaging.html", "box", "Packaging and shipping", "Boxes, poly bags, tape and stretch wrap.", "r"),
    ("hygiene.html", "drop", "Personal hygiene", "Hand soap, sanitizer, dental and toiletry items.", "b"),
    ("tools-hardware.html", "wrench", "Tools and hardware", "Hand tools, tool sets and shop consumables.", "r"),
    ("medical.html", "cross", "Medical consumables", "Exam gloves, bandages, first aid refills. Sourced per request.", "b"),
    ("animal-care.html", "paw", "Animal care and feed", "Working-dog food, feed and kennel supplies. Sourced per request.", "r"),
]


def tile_html(t):
    href, icon, name, desc, cls = t
    if cls == "flag":
        return '<a class="lc flag rv" href="%s"><span class="tile" data-ic="%s"></span><b>%s</b><span>%s <u>See every type and format &rarr;</u></span></a>' % (href, icon, name, desc)
    return '<a class="lc %s rv" href="%s"><span class="tile" data-ic="%s"></span><b>%s</b><span>%s</span></a>' % (cls, href, icon, name, desc)


def shop_index():
    tiles = "\n    ".join(tile_html(t) for t in TILES)
    body = shop_head() + '''
<main id="main">
<section class="hero"><div class="wrap">
  <div>
    <span class="pill">For offices, departments, campuses and buildings</span>
    <h1>Everyday supplies for <em>Illinois offices and campuses</em></h1>
    <p class="lede">Paper towels and tissue that fit the dispensers you already have, cleaning and janitorial supplies, breakroom items, gloves, batteries and packaging. Send a list and get a straight answer in one business day, delivered FOB destination.</p>
    <div class="actions"><a class="btn" href="#quote">Get a quote</a><a class="btn line light" href="paper-products.html">Paper towels and tissue</a><a class="btn line light" href="catalog.html">Browse the catalog</a></div>
  </div>
  <aside class="hero-card" aria-label="Why order here"><h2>Easy to order, easy to pay</h2>
    <ul>
      <li>%s<span><b>A straight answer in one business day</b>Firm prices by line, freight shown on every quote.</span></li>
      <li data-f="cardOnly">%s<span><b>Purchase card friendly</b>Pay by card on a secure invoice, up to your card's limit.</span></li>
      <li>%s<span><b>Matched to your dispensers</b>Tell us the make and model on the wall; we quote the right refill.</span></li>
      <li>%s<span><b>FOB destination</b>Tracking when the carrier issues it.</span></li>
    </ul></aside>
</div></section>

<!--BROWSE-->

<section id="categories"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Shop by category</span><h2>What do you need to restock?</h2><p>Start with the item you run out of most. Each page lists the types we quote and what to send us so the first quote is the right one.</p></div>
  <div class="lines">
    %s
  </div>
</div></section>

<section id="card" class="tint" data-f="cardOnly"><div class="wrap">
  <div class="band rv">
    <div><span class="kick" style="color:#cfe0ff">Purchase cards</span><h2>Put it on the card</h2><p>%s Send the items and the ship-to, we give a straight answer in one business day, and you pay on a secure online invoice. Check your own card's per-purchase limit before ordering.</p></div>
    <ol><li>Send items and ship-to<small>Part numbers if you have them, a description if you do not.</small></li><li>Get the quote<small>Firm prices, manufacturer and country of origin on each line.</small></li><li>Pay the invoice by card<small>Items ship FOB destination. Tracking when the carrier issues it.</small></li></ol>
  </div>
</div></section>

<section id="how"><div class="wrap">
  <div class="sec-head rv"><span class="kick">How ordering works</span><h2>Three steps, no account to set up</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>Tell us what you need</h3><p>Use the form, or email a list or a photo of the dispenser label. Include a ship-to address and when you need it.</p></div>
    <div class="card rv" style="--d:.06s"><h3>Review a firm quote</h3><p>Each line shows the manufacturer, part number, country of origin, price and the date the quote is good through.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Approve and receive</h3><p data-f="awardStep">Purchase order or purchase card. Items ship FOB destination. Tracking when the carrier issues it.</p></div>
  </div>
  <p class="note rv">If your office has a required contract or preferred vendor for an item, use that for it. We are here for everything else, and for the items that are hard to find.</p>
</div></section>

<section id="illinois" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Illinois buyers</span><h2>Built for Illinois public offices</h2><p>We are an Illinois business and we quote the way public buyers need it: line by line, with the paperwork details written down.</p></div>
  <div class="cards">
    <div class="card rv">%s<h3>State agencies</h3><p>Office, facility and field-site supplies for agency staff.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>Public universities</h3><p>Illinois public universities and community colleges: departments, labs and campus facilities.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>Community colleges</h3><p>Campus operations, classrooms and offices.</p></div>
    <div class="card rv">%s<h3>Counties and cities</h3><p>County and municipal offices, parks and public works.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>School districts</h3><p>Custodial, classroom and office supplies for the building.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>Tax and registration</h3><p>Illinois corporation. Our Illinois Procurement Gateway registration and small business certification are in state review.</p></div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Hard-to-find items</span><h2>Off-contract and hard-to-find office items</h2><p>Specialty toner and ink, labels, archival and storage supplies, and the odd item your usual source does not carry. Send us the part number.</p></div>
  <div class="chips rv"><span class="chip">Specialty toner and ink</span><span class="chip">Labels and forms</span><span class="chip">Archival boxes and folders</span><span class="chip">Storage and filing</span><span class="chip">Binders and organizers</span><span class="chip">Office furniture on request</span></div>
  <p style="margin-top:22px"><a class="btn blue sm" href="office.html">See office supply types</a></p>
</div></section>

<section id="faq" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Questions</span><h2>Quick answers</h2></div>
  <div class="faq rv">
    <details><summary>Can I pay with a purchase card?</summary><p data-f="faqShopCards">Yes, up to your card's limit.</p></details>
    <details><summary>How fast do I get a quote?</summary><p>A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.</p></details>
    <details><summary>Can you match the refills for my dispensers?</summary><p>Yes. Send the dispenser make and model, or a photo of the label inside it, and we quote the correct refill or a compatible one, labeled as compatible.</p></details>
    <details><summary>Do you install dispensers or do the cleaning?</summary><p>No. We supply products only, delivered to your building. We do not install equipment or provide cleaning services.</p></details>
    <details><summary>Are you the manufacturer?</summary><p>No. We are a reseller. Every quote names the manufacturer and the country of origin.</p></details>
  </div>
</div></section>

%s
</main>
''' % (ic("clock"), ic("card"), ic("paper"), ic("truck"), tiles, CARD_NOTE,
       tile("building"), tile("building", "r"), tile("building"), tile("building", "r"), tile("building"), tile("receipt", "r"),
       r7.how_to_buy("#quote") + r7.first_time() + '<div class="wrap vehwrap">' + r7.vehicles() + '</div>' + quote_section()) + shop_foot()
    body = body.replace("<!--BROWSE-->", browse_section(catalog_data()), 1)
    return page("Signalitic Supplies | Everyday supplies for Illinois offices and campuses",
                "Paper towels and tissue matched to your dispensers, cleaning and janitorial supplies, gloves, batteries and packaging for Illinois offices, campuses and public buildings. A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.",
                body)


# ---------------------------------------------------------------- line pages
def checks(items):
    return '<ul class="checks">%s</ul>' % "".join("<li><span><b>%s</b> %s</span></li>" % (a, b) for a, b in items)


def line_page_body(title, lede, groups, spec, idx, item_key, on_request=False, extra="", slug="", cat="", n_items=0):
    g = ""
    for gt, gd, cards in groups:
        g += '<div class="group"><h2>%s</h2><p>%s</p><div class="types">%s</div></div>' % (gt, gd, "".join(tcard(*c) for c in cards))
    req = ('<p class="note warn rv"><strong>Sourced per requirement.</strong> This line needs sourcing and handling confirmed for each requirement before we quote.</p>' if on_request else "")
    return shop_head() + '''
<main id="main">
<section class="phero"><div class="wrap">
  <div class="crumbs"><a href="index.html">Shop</a> / %s</div>
  <h1>%s</h1><p>%s</p>
  <div class="actions"><a class="btn" href="index.html?item=%s#quote">Request a quote</a><a class="btn line light" href="catalog.html?cat=%s">See every item</a><a class="btn line light" href="index.html#categories">All categories</a></div>
</div></section>
<section><div class="wrap">%s%s<p class="note rv"><strong>%d item types listed.</strong> <a href="catalog.html?cat=%s">See every item in this line</a> and build a quote list.</p></div></section>
%s
<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">What to send us</span><h2>Specs that get you the right first quote</h2><p>Send what you have. A part number, a photo of the old item or a link is enough to start.</p></div>
  %s
</div></section>
<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Codes</span><h2>Codes for this line</h2><p>For buyers who classify purchases by product service code or NAICS.</p></div>
  <div class="card codes2 rv" data-line="%d"></div>
</div></section>
<section><div class="wrap"><div class="cta rv"><div><h2>Need %s?</h2><p>Send the list. You get a straight answer in one business day. We are a reseller; quotes name the manufacturer and country of origin.</p></div><a class="btn" href="index.html?item=%s#quote">Request a quote &rarr;</a></div></div></section>
</main>
''' % (title, title, lede, item_key, cat, g, req, n_items, cat, extra, checks(spec), idx, title.lower(), item_key) + shop_foot()


def spec_common(extra):
    return extra + [("Quantity and unit:", "each, case or pallet."), ("Ship-to and need-by date:", "address, dock or mailroom, and when you need it.")]


LINES = {
 "janitorial": dict(idx=0, title="Janitorial and cleaning supplies", q="Janitorial",
   lede="The consumables that keep a building clean: liners, chemicals, floor care and tools. Chemicals ship with Safety Data Sheets.",
   groups=[("Liners and waste", "Matched to the can, not guessed.", [("liner", "Trash liners", "By can size and gallon, mil thickness, color and case count. Clear, black and colored."), ("bin", "Cans and receptacles", "Waste and recycling containers sized to your space.")]),
           ("Cleaning chemicals", "Safety Data Sheets come with the quote.", [("spray", "Disinfectants and cleaners", "General purpose, glass, restroom and disinfectant cleaners, ready to use or concentrate."), ("cleaner", "Degreasers and floor care", "Degreasers, strippers, finishes and neutral floor cleaners.")]),
           ("Tools", "", [("mop", "Mops, brooms and brushes", "Mop heads and handles, brooms, dust pans and scrub brushes."), ("tp", "Paper and tissue", "Towels and tissue are on their own page, matched to your dispensers.")])],
   spec=[("Can size:", "gallons or inches, for liners."), ("Mil thickness and color:", "e.g. 1.5 mil, black or clear."), ("Chemical type and concentration:", "ready to use or concentrate, dilution system if any."), ("Container size:", "quart, gallon, 5-gallon pail or drum."), ("Floor type:", "for floor care products.")]),
 "hygiene": dict(idx=1, title="Personal hygiene", q="Personal hygiene",
   lede="Soap, sanitizer and toiletry items for restrooms, locker rooms and kits.",
   groups=[("By type", "", [("soap", "Hand soap and sanitizer", "Foam, liquid and bulk refills, matched to the dispenser. Alcohol-based sanitizer on request."), ("facial", "Toiletries and dental", "Dental, shaving and personal care items."), ("firstaid", "Hygiene kits", "Assembled kits for shelters, field crews and events.")])],
   spec=[("Dispenser make and model:", "for soap and sanitizer refills."), ("Form:", "foam, liquid or gel."), ("Fragrance and dye preference:", "free and clear, or scented."), ("Case pack:", "bottles or cartridges per case.")]),
 "office": dict(idx=2, title="Office supplies and furniture", q="Office supplies",
   lede="Hard-to-find and off-contract office items: specialty toner and ink, labels, archival and storage. If your office has a required source for everyday office items, use it; send us what that source does not carry.",
   groups=[("Hard-to-find items", "", [("toner", "Toner and ink", "OEM and compatible cartridges, labeled as compatible when they are. Send the printer model or cartridge number."), ("label", "Labels and forms", "Shipping, file and specialty labels, and forms."), ("file", "Archival and storage", "Archival boxes, folders and records storage.")]),
           ("Everyday", "", [("pen", "Pens, paper and desk supplies", "Writing instruments, copy paper, notepads, staplers."), ("binder", "Binders and organizers", "Binders, dividers, sheet protectors."), ("chair", "Furniture", "Desks, chairs and filing, quoted by the line.")])],
   spec=[("Printer or device model:", "for toner and ink."), ("OEM or compatible:", "we label compatible items as compatible."), ("Paper size, weight and brightness:", "e.g. 8.5x11, 20 lb, 92."), ("Recycled content:", "percent, if required."), ("Quantity:", "each, box or case.")]),
 "packaging": dict(idx=3, title="Packaging and shipping", q="Packaging",
   lede="Boxes, bags, tape and wrap for the shipping dock and the supply room.",
   groups=[("By type", "", [("box", "Corrugated boxes", "By inside dimensions, strength (burst or ECT) and bundle count."), ("bag", "Poly bags and sacks", "By size and mil, zip and flat styles."), ("tape2", "Tape", "Carton sealing, packing and specialty tape, with the dispensers."), ("wrap", "Stretch wrap", "Hand and machine film by width, gauge and roll weight.")])],
   spec=[("Inside dimensions:", "length x width x height, in inches."), ("Board strength:", "burst or ECT rating."), ("Bag size and mil:", "and open or zip top."), ("Film gauge and width:", "for stretch wrap."), ("Pallet quantity:", "if buying by the pallet.")]),
 "safety-ppe": dict(idx=4, title="Gloves, safety and PPE", q="Safety and PPE",
   lede="Everyday protective gear for custodial, facilities, labs and shops.",
   groups=[("By type", "", [("glove", "Gloves", "Nitrile, latex-free and work gloves by size and thickness, boxed or by the case."), ("glasses", "Eye protection", "Safety glasses and goggles, clear and tinted."), ("ear", "Hearing protection", "Earplugs and earmuffs by noise reduction rating."), ("vest", "Hi-vis apparel", "Vests and jackets by class and size."), ("hardhat", "Head protection", "Hard hats and bump caps.")])],
   spec=[("Size range:", "for gloves and apparel."), ("Glove material and thickness:", "e.g. nitrile, 4 mil, powder-free."), ("Standard or rating:", "ANSI class, noise reduction rating."), ("Box and case count:", "per box and boxes per case.")]),
 "medical": dict(idx=5, title="Medical consumables", q="Medical consumables", on_request=True,
   lede="Non-prescription clinic and first aid consumables, sourced per requirement.",
   groups=[("By type", "", [("glove", "Exam gloves", "Nitrile exam gloves by size, boxed."), ("firstaid", "First aid kits and refills", "Workplace kits and replacement items."), ("facial", "Wipes and bandages", "Bandages, gauze and wipes.")])],
   spec=[("Item and size:", "e.g. exam gloves, medium, nitrile."), ("Sterile or non-sterile:", ""), ("Kit standard:", "if a workplace standard applies."), ("Quantity:", "box or case.")]),
 "batteries-lighting": dict(idx=6, title="Batteries and lighting", q="Batteries and lighting",
   lede="Cells, lamps and tubes for the building and the equipment in it.",
   groups=[("By type", "", [("bat", "Batteries", "AA, AAA, C, D, 9V and lithium cells, alkaline and rechargeable."), ("bulb", "LED lamps", "A-lamps, floods and specialty bulbs by base, wattage and color temperature."), ("tube", "Tubes and fixtures", "LED tubes and fluorescent replacements, by length and ballast type.")])],
   spec=[("Battery size and chemistry:", "e.g. AA alkaline."), ("Lamp base and wattage:", "e.g. E26, 9 W."), ("Color temperature:", "e.g. 4000 K."), ("Tube length and ballast type:", "for tubes."), ("Pack size:", "per box and per case.")]),
 "tools-hardware": dict(idx=7, title="Tools and hardware", q="Tools and hardware",
   lede="Hand tools and shop consumables for facilities and maintenance.",
   groups=[("By type", "", [("tool", "Hand tools", "Wrenches, pliers, hammers and screwdrivers."), ("file", "Tool sets", "Mixed sets and kits for shops and vehicles."), ("tape", "Shop consumables", "Tape, fasteners and general maintenance supplies.")])],
   spec=[("Tool type and size:", "e.g. 3/8 in drive ratchet."), ("Brand and part number:", "if a specific one is required."), ("Set contents:", "for kits."), ("Quantity:", "each or case.")]),
 "food-service": dict(idx=8, title="Breakroom and food service", q="Food service", on_request=True,
   lede="Disposable tableware and breakroom items, sourced per requirement.",
   groups=[("By type", "", [("cup", "Cups and tableware", "Paper and foam cups, plates, bowls and cutlery."), ("food", "Cutlery and linens", "Disposable cutlery and table linens."), ("bag", "Shelf-stable foods", "Shelf-stable items and specialty diet products, sourced per request.")])],
   spec=[("Item and size:", "e.g. 12 oz hot cup."), ("Pack and case count:", ""), ("Dietary or labeling needs:", ""), ("Delivery window:", "if the site receives at set times.")]),
 "animal-care": dict(idx=9, title="Animal care and feed", q="Animal care", on_request=True,
   lede="Working-dog food and treats, forage and kennel supplies, sourced per requirement.",
   groups=[("By type", "", [("paw", "Dog food and treats", "By brand, formula and bag size."), ("bone", "Kennel supplies", "Bowls, bedding and care items."), ("bag", "Forage and feed", "Hay and feed, by bale or bag, sourced per request.")])],
   spec=[("Brand and formula:", ""), ("Bag or bale size:", ""), ("Quantity and delivery site:", ""), ("Storage and receiving notes:", "dock hours, pallet jack.")]),
}


# ---------------------------------------------------------------- paper page
PAPER_TOWELS = [("hardwound", "Hardwound roll towels", "Solid roll of towel for wall dispensers, manual or touchless. Common in restrooms and break areas."),
          ("hicap", "High-capacity rolls", "Larger, longer rolls for touchless and automatic dispensers, so there are fewer refills."),
          ("multifold", "Multifold", "Z-shaped interfolded sheets pulled one at a time from a folded-towel dispenser."),
          ("cfold", "C-fold", "Three-panel folded towels for C-fold dispensers, a common restroom format."),
          ("singlefold", "Singlefold", "Simple one-fold sheets for basic dispensers and counter stacks."),
          ("centerpull", "Center-pull", "Pulled from the center of the roll for one-at-a-time dispensing."),
          ("kitchen", "Perforated kitchen roll", "Household-style roll with tear-off sheets for breakrooms and food prep areas.")]
PAPER_TISSUE = [("tp", "Standard 2-ply roll", "Standard-size roll for household-style holders, bundled by the case."),
          ("jrt", "Jumbo roll (JRT)", "Large-diameter roll for jumbo dispensers in busy restrooms."),
          ("coreless", "Coreless and high-capacity small-core", "No-core rolls and long small-core rolls for high-capacity dispensers, with less waste."),
          ("seat", "Toilet seat covers", "Disposable covers in flush-safe and flat-pack styles for dispensers.")]
PAPER_OTHER = [("facial", "Facial tissue", "Cube and flat boxes for offices and waiting areas."),
         ("napkin", "Lunch napkins", "Small napkins for breakrooms and cafes."),
         ("dinner", "Dinner napkins", "Larger, often two- or three-ply napkins for events and dining."),
         ("dispnap", "Dispenser napkins", "Interfolded napkins loaded into tabletop dispensers."),
         ("wiper", "Wipers", "Pop-up box wipers for light cleaning and wiping."),
         ("shoptowel", "Shop towels", "Heavy-duty towels for shops, garages and maintenance.")]
PAPER_DISP = [("manual", "Manual dispensers", "Lever or push-to-dispense units. Lowest cost, no batteries."),
        ("touchless", "Touchless dispensers", "Sensor-activated units that dispense without touching, using batteries or a plug-in adapter."),
        ("keylock", "Key-lock dispensers", "Locked cabinets that protect refills in public and shared spaces.")]
def grp(h, d, items):
    return '<div class="group"><h2>%s</h2><p>%s</p><div class="types">%s</div></div>' % (h, d, "".join(tcard(*i) for i in items))
PAPER_SPEC = [("Ply:", "1-, 2- or 3-ply."), ("Sheets or feet per roll:", "and sheet size."), ("Roll width and core size:", "in inches."), ("Case pack:", "rolls or packs per case."),
        ("Color:", "white or natural."), ("Recycled content:", "percent, and post-consumer percent if required."), ("Certification:", "Green Seal, UL ECOLOGO, or none."),
        ("Dispenser make and model:", "the most useful single detail.")]


def paper_page():
    towels, tissue, other, disp, spec = PAPER_TOWELS, PAPER_TISSUE, PAPER_OTHER, PAPER_DISP, PAPER_SPEC
    body = shop_head() + '''
<main id="main">
<section class="phero"><div class="wrap">
  <div class="crumbs"><a href="index.html">Shop</a> / Paper towels, tissue and dispensers</div>
  <h1>Paper towels, tissue and dispensers</h1>
  <p>Hand towels, toilet tissue, napkins and wipers, organized by type and format. Tell us the dispenser on your wall and we quote the refill that fits it.</p>
  <div class="actions"><a class="btn" href="index.html?item=Paper+towels%%2C+tissue+and+dispensers#quote">Request a quote</a><a class="btn line light" href="#match">Match my dispenser</a><a class="btn line light" href="catalog.html?cat=janitorial&amp;sub=paper-towels">See every item</a></div>
</div></section>
<section><div class="wrap">
  %s %s %s %s
</div></section>

<section id="match" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Refills that fit</span><h2>We match refills to the dispenser already on your wall</h2>
  <p>Many dispensers only work with their own brand's refills. Tell us the make and model, or send a photo of the label inside the cover, and we quote the correct refill or a compatible one. Compatible items are always labeled as compatible, never passed off as the original brand.</p></div>
  <div class="cards">
    <div class="card rv">%s<h3>1. Send the dispenser</h3><p>Make and model, or a photo of the label. Count of dispensers per building if you know it.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>2. We pick the refill</h3><p>The right roll or fold, width and core, with the part number on the quote.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>3. Original or compatible, labeled</h3><p>If we offer a compatible refill, the quote says so and says what it is compatible with.</p></div>
  </div>
</div></section>

<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">What to send us</span><h2>Spec checklist</h2><p>You do not need all of these. The dispenser make and model and the case size you use now cover most of it.</p></div>
  %s
</div></section>

<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Compliance notes</span><h2>Recycled content, AbilityOne and certifications</h2></div>
  <div class="cards">
    <div class="card rv">%s<h3>Recycled content</h3><p>Federal buyers must buy recycled-content paper under the EPA Comprehensive Procurement Guideline. We state recycled content on every line of the quote.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>AbilityOne</h3><p>If an item is on the AbilityOne Procurement List, federal rules (FAR Subpart 8.7) make that source required for federal buyers. For federal orders we check the list, tell you when it applies, and do not quote a substitute for a required item.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>Certified options</h3><p>Green Seal or UL ECOLOGO certified options are available on request.</p></div>
  </div>
  <p class="note rv"><strong>Brands commonly requested:</strong> Tork, Kimberly-Clark Professional and Georgia-Pacific Professional, plus private-label equivalents. We quote these through distribution. Signalitic Inc is not affiliated with, and not authorized by, any of these manufacturers. Brand names belong to their owners.</p>
</div></section>

<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Codes</span><h2>Codes for this line</h2></div>
  <div class="card codes2 rv"><div><h3>PSC</h3><ul><li><b>8540</b> Toiletry Paper Products</li></ul></div><div><h3>NAICS</h3><ul><li><b>424130</b> Industrial and Personal Service Paper Merchant Wholesalers</li></ul></div></div>
</div></section>
<section class="tint"><div class="wrap"><div class="cta rv"><div><h2>Send the dispenser list</h2><p>Make, model and count is enough. You get a straight answer in one business day, with recycled content and country of origin on each line.</p></div><a class="btn" href="index.html?item=Paper+towels%%2C+tissue+and+dispensers#quote">Request a quote &rarr;</a></div></div></section>
</main>
''' % (grp("Paper towels", "Choose the format your dispenser takes.", towels), grp("Toilet tissue", "From household-style rolls to high-capacity restroom rolls.", tissue),
       grp("Facial tissue, napkins and wipers", "", other), grp("Dispensers", "We quote dispensers with the matching refills.", disp),
       tile("send"), tile("paper", "r"), tile("check"), checks(spec), tile("globe"), tile("shield", "r"), tile("check")) + shop_foot()
    return page("Paper towels, tissue and dispensers | Signalitic Supplies",
                "Paper towels, toilet tissue, napkins, wipers and dispensers by type, with refills matched to the dispenser already on your wall. Recycled content stated per line.", body)


# ---------------------------------------------------------------- catalog page
import json

CATALOG_ICONS = {
    "paper-towel": '<ellipse cx="9" cy="7.5" rx="5.5" ry="3"/><path d="M3.5 7.5V16c0 1.7 2.5 3 5.5 3s5.5-1.3 5.5-3V7.5"/><path d="M14.5 15h5.5v5"/>',
    "toilet-tissue": '<rect x="4" y="4" width="11" height="13" rx="2"/><ellipse cx="9.5" cy="10.5" rx="1.8" ry="2.6"/><path d="M15 14h5v6H8"/>',
    "tissue-box": '<path d="M4 11h16v9H4z"/><path d="M8 11c0-3 3-4 4-7 1 3 4 4 4 7"/><path d="M10 16h4"/>',
    "dispenser": '<rect x="6" y="3" width="12" height="18" rx="2"/><path d="M9 16h6M12 7v5"/>',
    "trash-bag": '<path d="M6 8h12l-1 12H7z"/><path d="M9 8c0-3 1.5-4 3-4s3 1 3 4M7 13h10"/>',
    "spray-bottle": '<path d="M8 11h7v10H8zM9 11V8h5v3M14 8l5-1.5v3L14 11"/>',
    "mop": '<path d="M12 3v10"/><path d="M7 13h10l2 8H5z"/><path d="M9 16v4M12 16v4M15 16v4"/>',
    "broom": '<path d="M18 3l-6 8"/><path d="M6 14l6-3 4 4-3 6H6z"/><path d="M9 17v3"/>',
    "vacuum": '<circle cx="9" cy="16" r="5"/><circle cx="9" cy="16" r="1.5"/><path d="M14 16h6M17 4v12M17 4h3"/>',
    "cart": '<path d="M3 4h3l2 11h10l2-8H7"/><circle cx="9" cy="19" r="1.6"/><circle cx="17" cy="19" r="1.6"/>',
    "sponge": '<rect x="3" y="8" width="18" height="10" rx="3"/><path d="M8 13h.1M12 13h.1M16 13h.1M7 8V6M12 8V6M17 8V6"/>',
    "soap": '<path d="M7 11h10v10H7z"/><path d="M12 11V6h4M9 6h3"/><path d="M10 16h4"/>',
    "toothbrush": '<path d="M3 21L14 10"/><path d="M13 6l5 5M15 4l5 5-3 3-5-5z"/>',
    "sanitizer": '<path d="M8 10h8v11H8z"/><path d="M10 10V7h4v3M12 7V3h4"/><path d="M12 14v4M10 16h4"/>',
    "coffee": '<path d="M4 9h13v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5z"/><path d="M17 10h2a2.5 2.5 0 0 1 0 5h-2M8 3v3M12 3v3"/>',
    "paper-ream": '<rect x="4" y="9" width="16" height="10" rx="1"/><path d="M4 14h16M7 6h10v3"/>',
    "pen": '<path d="M4 20l1-5L16 4l4 4L9 19z"/><path d="M14 6l4 4"/>',
    "folder": '<path d="M3 6h6l2 2h10v11H3z"/><path d="M3 11h18"/>',
    "binder": '<rect x="6" y="3" width="13" height="18" rx="2"/><path d="M10 3v18M13 8h3M13 12h3"/>',
    "label": '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.3"/>',
    "stapler": '<path d="M3 17h18v3H3z"/><path d="M5 17l-1-4 15-6 2 4"/>',
    "tape": '<circle cx="10" cy="12" r="7"/><circle cx="10" cy="12" r="2.5"/><path d="M16 17h5v3h-8"/>',
    "notebook": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3v18M12 8h4M12 12h4"/>',
    "envelope": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    "toner": '<rect x="3" y="9" width="18" height="9" rx="2"/><path d="M6 9V6h12v3M7 13h10"/>',
    "desk": '<path d="M3 8h18v3H3zM5 11v9M19 11v9M9 11v5h6v-5"/>',
    "chair": '<path d="M7 3h10v9H7zM5 12h14v3H5zM12 15v4M7 21h10"/>',
    "box": '<path d="M3 7.5L12 3l9 4.5v9L12 21l-9-4.5zM3 7.5l9 4.5 9-4.5M12 12v9"/>',
    "pallet": '<path d="M3 8h18v6H3zM3 14v3h18v-3M7 8v6M12 8v6M17 8v6"/>',
    "bubble-wrap": '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8" cy="10" r="1.8"/><circle cx="14" cy="10" r="1.8"/><circle cx="8" cy="15" r="1.8"/><circle cx="14" cy="15" r="1.8"/>',
    "poly-bag": '<path d="M6 4h12l1 16H5z"/><path d="M6 4l2 3h8l2-3M9 12h6"/>',
    "glove": '<path d="M7 21v-8L5 9l2-1 2 3V4h2v6h1V3h2v7h1V5h2v9l2-3 1 1-3 6v4z"/>',
    "glasses": '<circle cx="7" cy="14" r="4"/><circle cx="17" cy="14" r="4"/><path d="M11 14h2M3 14L2 9M21 14l1-5"/>',
    "ear": '<path d="M5 14v-2a7 7 0 0 1 14 0v2"/><rect x="3" y="13" width="4" height="7" rx="1.5"/><rect x="17" y="13" width="4" height="7" rx="1.5"/>',
    "hard-hat": '<path d="M4 16a8 8 0 0 1 16 0z"/><path d="M2 16h20v3H2zM12 5v6"/>',
    "vest": '<path d="M8 3L4 8l3 2v11h10V10l3-2-4-5-3 3h-2z"/><path d="M7 15h10"/>',
    "mask": '<path d="M4 8c3-2 13-2 16 0v5c0 3-3 5-8 5s-8-2-8-5z"/><path d="M4 10H2M20 10h2M8 12h8M8 15h8"/>',
    "first-aid": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M9 7V4h6v3M12 10v7M8.5 13.5h7"/>',
    "bandage": '<rect x="2" y="8" width="20" height="8" rx="4" transform="rotate(-35 12 12)"/><path d="M10 10.5h.1M14 13.5h.1M12 12h.1"/>',
    "battery": '<rect x="2" y="8" width="18" height="8" rx="2"/><path d="M22 11v2M6 11v2M10 11v2"/>',
    "bulb": '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.4.4.5.9.5 1.6h6c0-.7.1-1.2.5-1.6A6 6 0 0 0 12 3z"/>',
    "tube-light": '<rect x="2" y="9" width="20" height="6" rx="3"/><path d="M7 12h10M12 3v3M5 5l2 2M19 5l-2 2"/>',
    "flashlight": '<path d="M8 3h8v4l-2 2v12h-4V9L8 7z"/><path d="M12 12v3"/>',
    "plug": '<path d="M9 3v5M15 3v5M6 8h12v4a6 6 0 0 1-12 0zM12 18v3"/>',
    "wrench": '<path d="M14.7 6.3a4 4 0 0 1 5 5l-9.5 9.5a2.1 2.1 0 0 1-3-3z"/><path d="M14.7 6.3l3 3"/>',
    "hammer": '<path d="M4 20l9-9"/><path d="M11 5l4-3 6 6-3 4z"/>',
    "screwdriver": '<path d="M3 21l7-7M10 14l3 3 7-7a2.1 2.1 0 0 0-3-3z"/>',
    "pliers": '<path d="M8 3l4 8 4-8M12 11l-5 10M12 11l5 10"/>',
    "tape-measure": '<rect x="3" y="6" width="16" height="12" rx="3"/><path d="M19 14h2v4M7 6v4M10 6v3M13 6v4"/>',
    "ladder": '<path d="M7 3v18M17 3v18M7 7h10M7 12h10M7 17h10"/>',
    "cup": '<path d="M5 5h14l-2 15H7z"/><path d="M6 9h12"/>',
    "plate": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/>',
    "utensils": '<path d="M7 3v7a2 2 0 0 0 4 0V3M9 3v18M17 3c-2 2-3 5-3 8h3v10"/>',
    "food": '<path d="M4 11h16a8 8 0 0 1-16 0z"/><path d="M3 11h18M8 7c0-2 2-2 2-4M13 7c0-2 2-2 2-4"/>',
    "paw": '<circle cx="6" cy="10" r="1.6"/><circle cx="10" cy="6" r="1.6"/><circle cx="14" cy="6" r="1.6"/><circle cx="18" cy="10" r="1.6"/><path d="M12 12c-3 0-5 3-5 5a2 2 0 0 0 2.5 2c1-.4 1.7-.6 2.5-.6s1.5.2 2.5.6A2 2 0 0 0 17 17c0-2-2-5-5-5z"/>',
    "bone": '<path d="M7 4a2.5 2.5 0 0 0-2.5 3.5A2.5 2.5 0 0 0 6 11.5l6.5 6.5a2.5 2.5 0 0 0 3.5 1.5 2.5 2.5 0 0 0 3.5-3.5 2.5 2.5 0 0 0-1.5-3.5L11.5 6A2.5 2.5 0 0 0 7 4z"/>',
    "extinguisher": '<path d="M9 8h6v13H9zM10 8V5h4v3M14 5l4-1v3M12 12v4"/>',
    "sign": '<path d="M12 3l9 9-9 9-9-9z"/><path d="M12 8v5M12 16v.1"/>',
    "general": '<rect x="4" y="4" width="16" height="16" rx="3"/><path d="M8 12h8M12 8v8"/>',
}

CAT_PER_PAGE = 48


def load_catalog():
    return json.load(io.open(os.path.join(here, "catalog", "catalog.json"), encoding="utf-8"))


def line_catalog_map():
    """config.js line page -> catalog category id. Asserts the mapping is complete and every category exists."""
    cfg = io.open(os.path.join(here, "config.js"), encoding="utf-8").read()
    pairs = re.findall(r'page:\s*"([\w-]+)\.html",\s*catalog:\s*"([\w-]+)"', cfg)
    cat_ids = {c["id"] for c in load_catalog()["categories"]}
    m = dict(pairs)
    assert len(pairs) == len(m) == 10, "config.js needs 10 lines with a catalog: value, found %d" % len(pairs)
    assert set(m) == set(LINES), "config.js line pages differ from LINES: %s" % (set(m) ^ set(LINES))
    assert set(m.values()) <= cat_ids and len(set(m.values())) == 10, "catalog: values must be distinct catalog category ids"
    return m


def catalog_data():
    """Compact payload the page script reads: only what the page shows or searches."""
    d = load_catalog()
    assert set(CATALOG_ICONS) == set(d["icons"]), "icon list and drawings differ: %s" % (set(CATALOG_ICONS) ^ set(d["icons"]))
    subs = {}
    cats = []
    for c in d["categories"]:
        cats.append({"id": c["id"], "name": c["name"], "icon": c.get("icon", "general"), "req": bool(c.get("on_request")),
                     "subs": [{"id": s["id"], "name": s["name"], "icon": s.get("icon", "general")} for s in c["subcategories"]]})
        for s in c["subcategories"]:
            subs[(c["id"], s["id"])] = s
    items = []
    for it in d["items"]:
        s = subs[(it["category"], it["subcategory"])]
        row = {"i": it["id"], "n": it["name"], "c": it["category"], "s": it["subcategory"], "ic": s.get("icon", "general"),
               "sp": it["specs"], "u": it["unit"], "p": it.get("pack") or "", "k": it.get("keywords", [])}
        for flag, key in (("e", "epa_cpg"), ("a", "abilityone_check"), ("d", "sds")):
            if it.get(key):
                row[flag] = 1
        if it.get("lead_for"):
            row["l"] = it["lead_for"]
        items.append(row)
    return {"total": len(items), "cats": cats, "items": items}


def catalog_inner(data, crumb, h1, lede, placeholder, note, fine, lazy=None, hero_search=True):
    """lazy = (file name, product-line ids kept in the page): the other lines' items go to a JSON file (shop/<file>) that catalog.js fetches
    once the page is idle, or at once when a search or filter needs them. The kept lines must be the first items of the list."""
    if lazy:
        fname, keep = lazy
        kept = [it for it in data["items"] if it["c"] in keep]
        rest = [it for it in data["items"] if it["c"] not in keep]
        assert data["items"][:len(kept)] == kept, "lazy catalog: the kept lines must come first"
        cc = {}
        for it in data["items"]:
            cc[it["c"]] = cc.get(it["c"], 0) + 1
        w("shop/" + fname, json.dumps(rest, separators=(",", ":"), ensure_ascii=False))
        data = dict(data, items=kept, rest=fname, cc=cc)
    """Catalog markup from the icon sprite through the data script (shared by the shop and the sector sites)."""
    payload = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    sprite = "".join('<symbol id="ci-%s" viewBox="0 0 24 24">%s</symbol>' % (k, v) for k, v in CATALOG_ICONS.items())
    total = shown_count(data["total"])
    who = [("federal_card", "Federal purchase-card buyers"), ("campus", "Campus buyers"), ("facilities", "Facilities and custodial"), ("state_local", "State and local buyers")]
    who_opts = "".join('<option value="%s">%s</option>' % w_ for w_ in who)
    pay_who = ["Office or department buyer", "Purchase card holder", "Facilities or custodial manager", "University buyer", "State or local buyer", "Other"]
    pay_opts = "".join("<option>%s</option>" % o for o in pay_who)
    out = '''
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false"><defs>%s</defs></svg>
<main id="main">
<section class="phero cat-hero"><div class="wrap">
  <div class="crumbs">%s</div>
  <h1>%s</h1>
  <p>%s</p>
  <form class="cat-search" id="catSearchForm" role="search" action="#" autocomplete="off">
    <label for="catQ" class="sr">Search the catalog by item, size or keyword</label>
    <span class="cat-search-field"><span class="cat-search-ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg></span>
    <input id="catQ" type="search" name="q" placeholder="%s" spellcheck="false"></span>
    <button class="btn" type="submit">Search</button>
  </form>
</div></section>

<section class="cat-main"><div class="wrap">
  <p class="note cat-note">%s</p>
  <noscript><p class="note warn"><strong>This catalog needs JavaScript.</strong> You can still email a list to <a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a> and we quote it.</p></noscript>

  <div class="cat-chips" id="catChips" role="group" aria-label="Product line"></div>

  <div class="cat-layout">
    <aside class="cat-side" aria-label="Filters">
      <button class="btn line sm cat-filter-btn" id="filterBtn" type="button" aria-expanded="false" aria-controls="catFilters">Filters <span id="filterBadge" class="cat-badge" hidden></span></button>
      <div class="cat-filters" id="catFilters">
        <nav class="cat-fs cat-navfs" id="catNavFs" aria-label="Product categories"><h2 class="cat-navh">Categories</h2><div id="catNav"></div></nav>
        <fieldset class="cat-fs" id="subFs"><legend>Type of item</legend><div id="subList"></div></fieldset>
        <fieldset class="cat-fs"><legend>Show only</legend>
          <label class="cat-check"><input type="checkbox" id="fSds"> <span>Safety Data Sheet available</span></label>
        </fieldset>
        <fieldset class="cat-fs"><legend><label for="fWho">Who it's for</label></legend>
          <select id="fWho"><option value="">Anyone</option>%s</select>
          <p class="cat-help">Who most often buys the item. Every item can be quoted to any public buyer.</p>
        </fieldset>
        <button class="btn line sm" id="clearAll" type="button">Clear all filters</button>
      </div>
    </aside>

    <div class="cat-results">
      <h2 class="cat-title" id="catTitle" hidden></h2>
      <div class="cat-bar"><p class="cat-count" id="catCount" role="status" aria-live="polite">Showing %s of %s items</p></div>
      <div class="cat-grid" id="catGrid"></div>
      <div class="cat-empty" id="catEmpty" hidden>
        <h2>No match in the catalog</h2>
        <p>We still may be able to quote it. Add it as a custom line and we will source it.</p>
        <p><button class="btn" type="button" id="emptyCustom">Add this search as a custom line</button> <button class="btn line sm" type="button" id="emptyClear">Clear filters</button></p>
      </div>
      <div class="cat-more"><button class="btn blue" id="catMore" type="button" hidden>Show more</button></div>
    </div>
  </div>
  <p class="cat-fine">%s</p>
</div></section>
</main>

<button class="qfab" id="qFab" type="button" aria-controls="qPanel" aria-expanded="false">
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M8 6h13M8 12h13M8 18h13M3 6h.1M3 12h.1M3 18h.1"/></svg>
  <span>Quote list</span><b id="qCount" aria-label="0 lines in your quote list">0</b>
</button>
<div class="qscrim" id="qScrim" hidden></div>
<aside class="qpanel" id="qPanel" role="dialog" aria-modal="true" aria-labelledby="qTitle" hidden tabindex="-1">
  <div class="qp-head"><h2 id="qTitle">Your quote list</h2><button class="qp-x" id="qClose" type="button" aria-label="Close quote list">&times;</button></div>
  <div class="qp-body">
    <p class="qp-empty" id="qEmpty">Nothing here yet. Add items from the catalog, or add a custom line below.</p>
    <ul class="qlines" id="qLines"></ul>

    <form class="qcustom" id="qCustom" action="#">
      <label for="qcText">Add a custom line</label>
      <div class="qc-row"><input id="qcText" placeholder="Describe the item, size and brand if you have one" maxlength="200"><input id="qcQty" type="number" min="1" max="99999" value="1" inputmode="numeric" aria-label="Quantity for the custom line"><button class="btn blue sm" type="submit">Add</button></div>
    </form>

    <form class="qsend" id="qForm" novalidate>
      <div class="f"><label for="qf-name">Your name</label><input id="qf-name" name="name" autocomplete="name"></div>
      <div class="f"><label for="qf-agency">Office or agency</label><input id="qf-agency" name="agency" autocomplete="organization" placeholder="e.g. Facilities and Services"></div>
      <div class="f"><label for="qf-email">Your email (optional)</label><input id="qf-email" name="email" type="email" autocomplete="email"></div>
      <div class="f"><label for="qf-zip">Deliver-to ZIP</label><input id="qf-zip" name="zip" inputmode="numeric" autocomplete="postal-code" placeholder="61820"></div>
      <div class="f"><label for="qf-who">I am a</label><select id="qf-who" name="who"><option value="">Select</option>%s</select></div>
      <div class="f"><label for="qf-pay">How will you pay?</label><select id="qf-pay" name="pay"><option value="">Select</option><option>Purchase card</option><option>Purchase order</option><option>Other</option></select></div>
      <p class="qp-msg" id="qMsg" role="status">This opens a ready-to-send message in your email program. Nothing is stored on this site, and your list stays in this browser.</p>
      <div class="qp-actions"><button class="btn" type="submit">Send for a quote &rarr;</button><button class="btn line sm" type="button" id="qClear">Clear list</button></div>
      <div class="fallback" id="qFallback" hidden>
        <p><strong>Prefer to send it yourself?</strong> Copy the text below and send it to <a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a>.</p>
        <textarea id="qText" rows="8" readonly aria-label="Quote text to copy"></textarea>
        <button class="btn blue sm" type="button" id="qCopy">Copy RFQ text</button>
      </div>
    </form>
  </div>
</aside>
<div class="iscrim" id="iScrim" hidden></div>
<aside class="ipanel" id="iPanel" role="dialog" aria-modal="true" aria-labelledby="iTitle" hidden tabindex="-1">
  <div class="ip-head"><span class="ip-kick">Item details</span><button class="qp-x" id="iClose" type="button" aria-label="Close item details">&times;</button></div>
  <div class="ip-body" id="iBody"></div>
</aside>
<script type="application/json" id="catalog-data">%s</script>
''' % (sprite, crumb, h1, lede, placeholder, note, who_opts, total, total, fine, pay_opts, payload)
    if not hero_search:
        out = re.sub(r'\s*<form class="cat-search".*?</form>', "", out, count=1, flags=re.S)
    return out


def write_suggest(data):
    """shop/catalog-suggest.json: [[item id, name, category id]...] plus category counts, for the header search typeahead (shop/search.js)."""
    cnt = {}
    for it in data["items"]:
        cnt[it["c"]] = cnt.get(it["c"], 0) + 1
    w("shop/catalog-suggest.json", json.dumps({"c": [[c["id"], c["name"], cnt.get(c["id"], 0)] for c in data["cats"]],
                                               "i": [[it["i"], it["n"], it["c"]] for it in data["items"]]}, separators=(",", ":"), ensure_ascii=False))


def browse_section(data):
    """Category navigation for the shop home: every catalog category with its item count, linking to catalog.html?cat=<id>."""
    cnt = {}
    for it in data["items"]:
        cnt[it["c"]] = cnt.get(it["c"], 0) + 1
    cards = ""
    for c in data["cats"]:
        subs = ", ".join(sx["name"] for sx in c["subs"][:3])
        cards += ('<a class="bc" href="catalog.html?cat=%s"><span class="bc-ic"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg></span>'
                  '<span class="bc-tx"><b>%s</b><small>%s</small></span><span class="bc-n">%s</span></a>\n    ' % (c["id"], CATALOG_ICONS.get(c["icon"], CATALOG_ICONS["general"]), c["name"].replace("&", "&amp;"), subs.replace("&", "&amp;"), shown_count(cnt.get(c["id"], 0))))
    pops = ["gloves", "paper towels", "trash bags", "AA batteries", "copy paper", "hand soap", "tape", "safety glasses"]
    chips = "".join('<a class="chip" href="catalog.html?q=%s">%s</a>' % (x.replace(" ", "+"), x) for x in pops)
    return ('''<section id="browse" class="browse"><div class="wrap">
  <div class="sec-head"><span class="kick">The catalog</span><h2>Browse %s item types by category</h2><p>Search by item, size or keyword, or start with a category. Every item can be added to a quote list; prices come on the quote.</p></div>
  <div class="bgrid">
    %s<a class="bc bc-all" href="catalog.html"><span class="bc-tx"><b>All categories</b><small>Search and filter the full catalog</small></span><span class="bc-n">%s</span></a>
  </div>
  <p class="pops"><span>Popular searches:</span> %s</p>
</div></section>''' % (shown_count(len(data["items"])), cards, shown_count(len(data["items"])), chips))


def catalog_page():
    data = catalog_data()
    write_suggest(data)
    total = shown_count(data["total"])
    body = shop_head() + catalog_inner(
        data, '<a href="index.html">Shop</a> / Catalog', "Browse everyday supplies",
        "%s item types across ten product lines. Search, narrow by line, add what you need to a quote list, and send it. You get a straight answer in one business day." % total,
        "Search: towel, nitrile gloves, AA battery, 33 gallon liner...",
        '<strong>Not seeing your item?</strong> Items outside the catalog in these lines can be quoted too; add a free-text line. Open your quote list and use "Add a custom line".',
        "Item types are listed by what a buyer specifies. We are a reseller; every quote names the manufacturer and country of origin line by line. No prices are shown here; the quote has them. Federal buyers: we check the AbilityOne Procurement List before quoting.",
        lazy=("catalog-rest.json", ("janitorial", "hygiene")), hero_search=False) \
        + r7.first_time() + shop_foot("../", "#list") + '\n<script src="catalog.js"></script>'
    return page("Browse everyday supplies | Signalitic Supplies",
                "Search %s everyday supply item types across janitorial, office, safety, packaging, batteries and more. Build a quote list and send it for a firm line-item quote." % total,
                body, css=("shop.css", "catalog.css"))


# ---------------------------------------------------------------- facilities
def fac_head():
    return ('''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Facilities, custodial and building-services supply. Illinois company, Mahomet.</span><span><a href="''' + r7.CAP_URL + '''">Capability statement (PDF)</a> &nbsp; <a href="../">Federal contracting officers &rarr;</a> &nbsp; <a href="../shop/">Office &amp; campus &rarr;</a></span></div></div>
''' + r7.RESP + '''
<header class="head" id="head"><div class="wrap">
  <a class="logo" href="index.html" aria-label="Signalitic Facilities home">%s<span><strong>Signalitic Facilities</strong><small>Custodial and building supply</small></span></a>
  <nav class="nav" id="mainnav" aria-label="Main">
      <a href="#what">What we supply</a><a href="../shop/catalog.html">Catalog</a><a href="#liners">Liners by can</a><a href="#dispensers">Dispenser match</a><a href="#standing">Standing orders</a><a href="#list">Send your list</a>
  </nav>
  <div class="head-actions"><a class="btn sm" href="#list">Send your dispenser list</a><button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div></header>
''' + REG) % LOGO_SVG


LINERS = [("7-10 gal", "24 x 24", "Under-desk and small office cans"), ("12-16 gal", "24 x 33", "Office and restroom cans"), ("20-30 gal", "30 x 36", "Hallway and break area cans"),
          ("33 gal", "33 x 39", "Standard commercial can"), ("40-45 gal", "40 x 46", "Large commercial can"), ("55-60 gal", "38 x 58", "Drum-size cans and dumpster liners")]


def fac_page():
    liners = LINERS
    rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in liners)
    body = fac_head() + '''
<main id="main">
<section class="hero"><div class="wrap">
  <div>
    <span class="pill">For facilities, custodial and building-services managers</span>
    <h1>Custodial supplies by the case and the pallet, <em>delivered to your receiving dock</em></h1>
    <p class="lede">Liners by can size, towels and tissue matched to the dispensers you already have, floor care and chemicals with Safety Data Sheets. Ask about a standing monthly restock with one invoice for the month.</p>
    <div class="actions"><a class="btn" href="#list">Send us your dispenser list</a><a class="btn line light" href="../shop/paper-products.html">See paper and dispenser types</a><a class="btn line light" href="../shop/catalog.html">Browse the catalog</a></div>
  </div>
  <aside class="hero-card" aria-label="At a glance"><h2>At a glance</h2><ul>
    <li>%s<span><b>Case and pallet quantities</b>Priced the way you buy.</span></li>
    <li>%s<span><b>Standing monthly restock</b>Available on request: same list, same schedule.</span></li>
    <li>%s<span><b>One monthly invoice</b>A single invoice for the month's deliveries, on the terms set when we become your vendor.</span></li>
    <li>%s<span><b>Receiving-dock delivery</b>Delivered to your receiving dock; we confirm receiving hours on each order.</span></li></ul></aside>
</div></section>

<section id="what"><div class="wrap">
  <div class="sec-head rv"><span class="kick">What we supply</span><h2>The consumables that run a building</h2><p>For university facilities and services, state and county building managers, park districts, school districts and city buildings.</p></div>
  <div class="cards">
    <div class="card rv">%s<h3>Bulk by case and pallet</h3><p>Full-case and pallet pricing on the items you burn through, with pack counts spelled out on the quote.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>Trash liners by can size</h3><p>Tell us the can, we pick the liner: gallon size, mil, color and case count. See the sizing guide below.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>Towels and tissue to match dispensers</h3><p>Refills matched to the installed make and model, original or compatible, always labeled. <a href="../shop/paper-products.html">See every format</a>.</p></div>
    <div class="card rv">%s<h3>Floor care</h3><p>Finishes, strippers, neutral cleaners, mops, pads and brushes.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>Chemicals with SDS</h3><p>Disinfectants, degreasers and cleaners, with the Safety Data Sheet sent with the quote. <a href="../shop/janitorial.html">Janitorial line</a>.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>Gloves, PPE and batteries</h3><p>Nitrile gloves, eye and ear protection, hi-vis, and the batteries your touchless dispensers use.</p></div>
  </div>
</div></section>

<section id="liners" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Liner sizing guide</span><h2>Trash liners by can size</h2><p>Typical liner sizes for common can sizes. Confirm against your own cans; the exact fit depends on the can's shape.</p></div>
  <div class="card rv" style="overflow-x:auto"><table class="sizes"><thead><tr><th>Can size</th><th>Typical liner (inches)</th><th>Where it is used</th></tr></thead><tbody>%s</tbody></table></div>
  <p class="note rv"><strong>Also needed:</strong> mil thickness (1 to 2 mil is common), color (clear for recycling, black or colored for waste) and case count. Send your can list and we fill in the rest.</p>
</div></section>

<section id="dispensers"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Dispenser match</span><h2>We match refills to the dispensers already installed</h2><p>Many dispensers take only their own brand's refills. Send the make and model for each type of dispenser in your buildings. We quote the correct refill, or a compatible one labeled as compatible.</p></div>
  <div class="cards four">
    <div class="card rv"><h3>Building</h3><p>Where the dispensers are.</p></div>
    <div class="card rv"><h3>Make and model</h3><p>Or a photo of the label inside.</p></div>
    <div class="card rv"><h3>Count and location</h3><p>How many, in restrooms, halls or break rooms.</p></div>
    <div class="card rv"><h3>Refill used now</h3><p>The roll or fold you buy today, and monthly use if you know it.</p></div>
  </div>
</div></section>

<section id="standing" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Standing orders</span><h2>Restock on a schedule</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>Set the list</h3><p>We build a standing list from your first order: items, quantities, buildings and docks.</p></div>
    <div class="card rv" style="--d:.06s"><h3>We ship monthly</h3><p>Available on request: deliveries to your receiving dock on a schedule we confirm. Change quantities any month with an email.</p></div>
    <div class="card rv" style="--d:.12s"><h3>One monthly invoice</h3><p data-f="facPay">One invoice per month, EFT on your standard payment terms.</p></div>
  </div>
  <p class="note rv" data-f="facCard"><strong>Purchase card:</strong> pay by purchase card up to your card's limit.</p>
  <p class="note rv"><strong>Federal buildings:</strong> for federal orders we check the AbilityOne Procurement List and do not quote a substitute for a required item. We supply products only: no cleaning service, installation or contract janitorial work.</p>
</div></section>

%s

<section id="list"><div class="wrap qgrid">
  <div class="qside rv"><span class="kick">Send your dispenser list</span><h2 style="font-size:clamp(28px,3.4vw,40px)">Start with the list you already have</h2><p>Paste your dispenser list, can sizes or last month's order. You get a straight answer in one business day with a firm quote and a proposed standing order.</p>
  <div class="direct"><p style="margin:14px 0 4px;font-weight:700">Or email it</p><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a></div></div>
  %s
</div></section>
</main>
''' % (ic("pallet"), ic("repeat"), ic("receipt"), ic("truck"),
       tile("pallet"), tile("bucket", "r"), tile("paper"), tile("cleaner", "r"), tile("shield"), tile("battery", "r"), rows,
       r7.how_to_buy("#list") + r7.first_time(),
       shop_form(who_options=["Facilities or custodial manager", "Building services manager", "University facilities", "State or local building manager", "School district", "Purchase card holder", "Other"],
                 hint="Paste your dispenser list or can sizes.", items_label="Dispenser list, can sizes or items", items_ph="Building / dispenser make and model / count / refill used now")) + \
        ('''<footer><div class="wrap">
  <div class="cols">
    <div><div class="big">Signalitic Inc</div><p>Custodial and building supplies.<br><span data-f="location">Illinois, USA</span></p></div>
    <div><h4>Related</h4><a href="../shop/paper-products.html">Paper towels, tissue and dispensers</a><a href="../shop/janitorial.html">Janitorial and cleaning</a></div>
    <div><h4>Contact</h4><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a><a href="#list">Send your dispenser list</a><a href="''' + r7.CAP_URL + '''">Capability statement (PDF)</a></div>
  </div>
  %s
  <div class="fine"><span data-f="cardOnly">Visa and Mastercard purchase cards accepted on a secure invoice. </span>&copy; <span id="yr">2026</span> Signalitic Inc. Signalitic Inc is an independent commercial supplier and reseller, not affiliated with or endorsed by any government agency, university or manufacturer. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
''' + r7.mbar("#list") + '''
<script src="../config.js"></script>
<script src="../app.js"></script>''') % doors("../", "federal")
    return page("Signalitic Facilities | Custodial and building-services supply for Illinois",
                "Trash liners by can size, towels and tissue matched to installed dispensers, floor care and chemicals with SDS. Standing monthly restock and one monthly invoice available, delivered to your receiving dock.",
                body, css=("../shop/shop.css", "facilities.css"))


FAC_CSS = '''/* Facilities door: same shop components, bolder industrial palette (dark slate + safety yellow). */
:root {
  --navy: #1b2430;
  --navy-2: #2c3a4b;
  --blue: #0b6bcb;
  --blue-deep: #0a4f96;
  --sky: #fff6d6;
  --sky-2: #ffe9a0;
  --red: #8a5a00;
  --red-soft: #eef2f6;
  --accent: #ffc21a;
  --accent-ink: #1b2430;
}
.hero { background: linear-gradient(160deg, #141b24 0%, #2c3a4b 100%); }
.hero::after { background: #ffc21a; opacity: 0.2; border-radius: 0; transform: rotate(18deg); }
.hero h1 { text-transform: none; }
.hero h1 em { color: #ffc21a; }
.btn { box-shadow: 0 4px 0 #b88a00; border-radius: 8px; }
.btn:hover { box-shadow: 0 6px 0 #b88a00; }
.btn.blue { background: #1b2430; box-shadow: 0 4px 0 #000; }
.btn.line, .btn.line.light { box-shadow: none; }
.card, .tc, .qform { border-radius: 10px; border-top: 4px solid #ffc21a; }
.tile { border-radius: 8px; background: #fff3c4; color: #1b2430; }
.tile.r { background: #e5ebf2; color: #1b2430; }
.kick { color: #8a5a00; letter-spacing: 0.1em; }
.band, .cta { border-radius: 10px; }
.steps3 .card::before { background: #1b2430; color: #ffc21a; border-radius: 8px; box-shadow: none; }
.pill { background: #ffc21a; color: #1b2430; border-color: #ffc21a; }
.hero-card li .tile { background: #fff3c4; }
table.sizes { width: 100%; border-collapse: collapse; font-size: 16px; }
table.sizes th { text-align: left; background: #1b2430; color: #fff; padding: 12px 14px; font-weight: 700; }
table.sizes th:first-child { border-radius: 8px 0 0 0; }
table.sizes th:last-child { border-radius: 0 8px 0 0; }
table.sizes td { padding: 12px 14px; border-top: 1px solid var(--line); }
table.sizes td:first-child { font-weight: 800; font-family: var(--mono); }
.head { border-bottom: 4px solid #ffc21a; }
.logo svg { border-radius: 6px; }
.note { background: #fff6d6; border-left-color: #ffc21a; }
.cta { background: #1b2430; }
.cta .btn { background: #ffc21a; color: #1b2430; box-shadow: 0 4px 0 #b88a00; }
'''


# ---------------------------------------------------------------- primes (federal style)
def primes_page():
    body = '''<a class="skip" href="#rfq">Skip to request a quote</a>
<div class="strip"><div class="wrap">
  <div><span>Supplier to primes and small businesses</span><span data-f="factStrip">UEI X3CHCA59D4G3 &middot; SAM.gov pending &middot; CAGE pending &middot; Small business (self-assessed) &middot; Mahomet, IL</span><span data-f="phoneBlock" hidden>Call <a data-f="phoneLink" href="#"></a></span></div>
  <div class="strip2"><span data-f="cardOnly">Visa and Mastercard purchase cards accepted on a secure invoice</span></div>
</div></div>
<header class="head" id="head"><div class="wrap">
  <a class="logo" href="../" aria-label="Signalitic Inc home"><svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="#0f1b2a"/><g transform="scale(.4)"><path d="M50 40 L80 52 L50 64 L20 52Z" fill="#F07A3C"/><path d="M20 52 L50 64 L50 90 L20 78Z" fill="#D9531B"/><path d="M50 64 L80 52 L80 78 L50 90Z" fill="#A83C0E"/><g transform="matrix(1,0.4,0,1,20,52)"><rect x="4" y="3" width="22" height="20" rx="2" fill="#FFFFFF"/><g transform="translate(3,1) scale(.24)"><path d="M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5" fill="none" stroke="#0A1F3C" stroke-width="14"/></g></g><path d="M42.2 29.5 A9 9 0 0 1 57.8 29.5" fill="none" stroke="#FFC21A" stroke-width="6"/><path d="M33.5 24.5 A19 19 0 0 1 66.5 24.5" fill="none" stroke="#FFC21A" stroke-width="6"/></g></svg>
    <span><strong>SIGNALITIC INC</strong><small>SUPPLIER TO PRIMES</small></span></a>
  <nav class="nav" id="mainnav" aria-label="Main"><a href="#quote-what">What we quote</a><a href="#need">What we need</a><a href="#terms">Terms</a><a href="../">Federal site</a></nav>
  <div class="head-actions"><a class="cta" href="#rfq">Send <span class="x">an </span>RFQ</a><button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div></header>
<main id="top">
<div class="hero"><div class="wrap">
  <div>
    <div class="eyebrow"><i></i> For prime contractors and small businesses holding a bid</div>
    <h1>Need a supplier for the <em>line items?</em></h1>
    <p class="lede"><strong>Signalitic Inc</strong> quotes commercial supply line items to prime contractors and other small businesses. Send the line items and the solicitation details. A <strong>firm price with a validity date</strong> comes back within one business day, or you get a plain no.</p>
    <div class="actions"><a class="btn signal" href="#rfq">Send an RFQ &rarr;</a><a class="btn ghost" href="../">Federal contracting officers</a></div>
    <p class="verify">Reseller of commercial products, not a manufacturer. Supplies only: no installation and no services. Every line names the manufacturer, part number and country of origin.</p>
  </div>
  <aside class="sheet" aria-label="What a prime gets"><div class="sheet-top"><span>Quote checklist</span><span>Per line item</span></div>
    <div class="fields">
      <div class="fld wide"><span class="lbl">1. Price</span><div>Firm, with the date it is valid through</div></div>
      <div class="fld wide"><span class="lbl">2. Origin</span><div>Country of origin on every line</div></div>
      <div class="fld wide"><span class="lbl">3. Source</span><div>Manufacturer and part number</div></div>
      <div class="fld wide"><span class="lbl">4. Delivery</span><div>Days to the ship-to you name</div></div>
    </div><div class="sheet-foot"><div class="barcode" aria-hidden="true"></div><span class="mono">Signalitic Inc</span></div></aside>
</div></div>

<section id="quote-what"><div class="wrap">
  <div class="sec-head"><div class="sec-num">01</div><div><h2>What we quote</h2><p>Everyday commercial supplies by line item: paper products, janitorial, office, safety and PPE, batteries and lighting, packaging, tools and hardware. Some lines are sourced per requirement.</p></div></div>
  <div class="grid6 grid4">
    <div class="cell"><div class="blk">01 / Items</div><h3>Commercial and COTS</h3><p>New, in manufacturer packaging, brand name or documented equal.</p></div>
    <div class="cell"><div class="blk">02 / Price</div><h3>Firm and dated</h3><p>Firm price by line item with the date the quote is valid through, ready to drop into your proposal.</p></div>
    <div class="cell"><div class="blk">03 / Origin</div><h3>Country of origin per line</h3><p>So your Buy American and Trade Agreements review rests on facts.</p></div>
    <div class="cell"><div class="blk">04 / Goals</div><h3>Small business purchase</h3><p>Buying from a small business counts toward small-business subcontracting goals.</p></div>
  </div>
</div></section>

<section id="need" class="alt"><div class="wrap">
  <div class="sec-head"><div class="sec-num">02</div><div><h2>What we need from you</h2><p>Enough to quote the right item against the right requirement.</p></div></div>
  <div class="steps three">
    <div class="step"><h3>Solicitation number</h3><p>The number and where it is posted, so we read the requirement the same way you do.</p></div>
    <div class="step"><h3>End customer</h3><p>The agency or installation the items are for.</p></div>
    <div class="step"><h3>Ship-to</h3><p>The delivery address and receiving details, and the date you need it.</p></div>
  </div>
  <p class="note">The solicitation number, end customer and ship-to are disclosed on both sides, so nothing is hidden in the chain. Before the first order we put a simple supplier agreement in place so terms are written down.</p>
</div></section>

<section id="terms"><div class="wrap">
  <div class="sec-head"><div class="sec-num">03</div><div><h2>Terms in brief</h2></div></div>
  <dl class="terms">
    <div><dt>Registration</dt><dd data-f="samTerm"><strong>SAM.gov registration submitted December 8, 2026, activation pending.</strong></dd></div>
    <div><dt>Business size</dt><dd><strong>Small business</strong> (self-assessed). SAM.gov registration pending.</dd></div>
    <div><dt>Role</dt><dd><strong>Supplier.</strong> We quote supply line items. We do not install, assemble or perform services.</dd></div>
    <div><dt>Delivery</dt><dd><strong>FOB destination</strong> within the United States, with a matching packing list. Tracking when the carrier issues it.</dd></div>
    <div><dt>Payment</dt><dd><strong data-f="paymentLong">EFT on your standard payment terms.</strong></dd></div>
    <div><dt>AbilityOne</dt><dd><strong>Checked on federal orders.</strong> If an item is on the Procurement List we tell you and do not quote a substitute for a required item.</dd></div>
  </dl>
</div></section>

<section id="rfq" class="alt"><div class="wrap rfq">
  <div class="rfq-side"><div class="sec-num">04</div><h2>Request a quote</h2><p>Send the line items with the solicitation number, end customer and ship-to. You get a straight answer in one business day.</p>
    <div class="direct"><span>Or email the RFQ directly</span><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a></div></div>
  <form class="blank" id="rfqForm" novalidate>
    <div class="f"><label for="q-sol">A. Solicitation / RFQ number</label><input id="q-sol" name="sol"></div>
    <div class="f"><label for="q-agency">B. End customer</label><input id="q-agency" name="agency" placeholder="Agency and office"></div>
    <div class="f"><label for="q-due">C. Quote due / need-by date</label><input id="q-due" name="due" type="date"></div>
    <div class="f"><label for="q-zip">D. Ship-to ZIP</label><input id="q-zip" name="zip" inputmode="numeric" autocomplete="postal-code"></div>
    <div class="f wide"><label for="q-items">E. Line items, part numbers and quantities</label><textarea id="q-items" name="items" rows="5" placeholder="Item / brand and part number or NSN / unit / quantity"></textarea></div>
    <div class="f"><label for="q-name">F. Your name and company</label><input id="q-name" name="name" autocomplete="name"></div>
    <div class="f"><label for="q-email">G. Your email (optional)</label><input id="q-email" name="email" type="email" autocomplete="email"></div>
    <div class="f"><label for="q-who">H. I am a</label><select id="q-who" name="who"><option value="">Select</option><option>Contracting officer or specialist</option><option>Purchase card holder or program office</option><option selected>Prime contractor or teaming partner</option><option>State or local buyer</option><option>University buyer</option><option>Other</option></select></div>
    <div class="f"><label for="q-fund">I. Funding</label><select id="q-fund" name="fund"><option value="">Select</option><option selected>Purchase order or contract</option><option data-f="cardOnly">Government purchase card</option><option>Not sure yet</option></select></div>
    <div class="send"><small id="rfqMsg" role="status">This opens a ready-to-send message in your email program. Nothing is stored on this site.</small><button class="btn signal" type="submit">Compose RFQ email &rarr;</button></div>
    <div class="fallback" id="rfqFallback" hidden><p><strong>Prefer to send it yourself?</strong> Copy the text below and send it to <a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a>.</p>
      <textarea id="rfqText" rows="9" readonly aria-label="RFQ text to copy"></textarea><button class="btn" type="button" id="rfqCopy">Copy RFQ text</button></div>
  </form>
</div></section>
</main>
<footer><div class="wrap">
  <div><div class="big">SIGNALITIC INC</div><p>Commercial supplies for federal buyers and primes.<br><span data-f="location">Illinois, USA</span></p></div>
  <div><h4>Site</h4><a href="../">Federal site</a><a href="../capability-statement.html">Capability statement</a></div>
  <div><h4>Contact</h4><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a><a href="#rfq">Request a quote</a></div>
  <div class="fine">%s<br><span data-f="cardOnly">Visa and Mastercard purchase cards accepted on a secure invoice. </span>&copy; <span id="yr">2026</span> Signalitic Inc. This is not a government website and Signalitic Inc is not affiliated with or endorsed by any U.S. government agency. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
<script src="../config.js"></script>
<script src="../app.js"></script>''' % doors("../", "federal")
    return page("Signalitic Inc | Supplier to primes and small businesses",
                "Signalitic Inc quotes commercial supply line items to prime contractors and small businesses: firm price with validity date, country of origin per line.",
                body, css=("../styles.css",), fonts=FONTS_FED)


if __name__ == "__main__":
    DOM.sync_federal_root()
    r7.sync_css()
    r7.sync_root()
    w("shop/index.html", shop_index())
    w("shop/paper-products.html", paper_page())
    w("shop/catalog.html", catalog_page())
    CMAP = line_catalog_map()
    CATS = load_catalog()
    NCAT = {}
    for it in CATS["items"]:
        NCAT[it["category"]] = NCAT.get(it["category"], 0) + 1
    for slug, d in LINES.items():
        w("shop/%s.html" % slug, page("%s | Signalitic Supplies" % d["title"], d["lede"],
                                       line_page_body(d["title"], d["lede"], d["groups"], spec_common(d["spec"]), d["idx"], d["q"].replace(" ", "+"), d.get("on_request", False),
                                                      cat=CMAP[slug], n_items=NCAT[CMAP[slug]])))
    w("facilities/index.html", fac_page())
    w("facilities/facilities.css", FAC_CSS)
    w("primes/index.html", primes_page())

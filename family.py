"""Signalitic family layer for the sector sites (brief: strategy/design-research/10-design-briefs.md, A + D/E/F).

A site opts in with a "fam" dict in its SITES entry; sites.py then uses fam_head/fam_foot/fam_home instead of the old chrome.
Styles: family.css (shared) + fam_theme_css(site) (five tokens per site). Behaviour: config.js + app.js + fam.js.
"""
import json, re
import gen_site as G
import domains as DOM

E = lambda s: s.replace("&", "&amp;")

SVG = {
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "card": '<rect x="3" y="6" width="18" height="12" rx="2"/><path d="M3 10h18M7 15h4"/>',
    "truck": '<path d="M3 7h11v9H3zM14 10h4l3 3v3h-7"/><circle cx="7" cy="17.5" r="1.6"/><circle cx="17" cy="17.5" r="1.6"/>',
    "leaf": '<path d="M5 19c0-8 5-13 14-14-1 9-6 14-14 14z"/><path d="M5 19l7-7"/>',
    "doc": '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    "check": '<circle cx="12" cy="12" r="9"/><path d="M8 12.5l3 3 5-6"/>',
    "search": '<circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/>',
    "list": '<path d="M9 6h11M9 12h11M9 18h11"/><circle cx="4.5" cy="6" r="1"/><circle cx="4.5" cy="12" r="1"/><circle cx="4.5" cy="18" r="1"/>',
    "camera": '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 7 9-7"/>',
}


def svg(name, cls=""):
    return ('<svg%s viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'
            % (' class="%s"' % cls if cls else "", SVG[name]))


def logo(site):
    f = site["fam"]
    return ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="%s"/><rect x="8" y="24" width="8" height="8" fill="%s"/>'
            '<path d="M8 17a15 15 0 0 1 15 15M8 9a23 23 0 0 1 23 23" fill="none" stroke="#fff" stroke-width="4"/></svg>') % (f["deep"], f["bright"])


# ------------------------------------------------------------------ chrome
def fam_head(site, home=False):
    f = site["fam"]
    pre = "" if home else "index.html"
    nav = f["nav"](pre)
    links = "\n      ".join('<a href="%s"%s>%s</a>' % (h, ' class="tool"' if tool else "", t) for h, t, tool in nav)
    return '''<a class="skip" href="#main">Skip to content</a>
<div class="fstrip"><div class="wrap">
  <div><span><i></i><b>Signalitic Inc</b>, Mahomet, Illinois</span><span class="x">Small business</span><span class="x">Quotes in one business day</span></div>
  <div><span data-f="cardOnly">Government purchase cards accepted</span><a href="%s">Federal contracting officers &rarr;</a></div>
</div></div>
<header class="fhead" id="head"><div class="wrap">
  <a class="flogo" href="index.html" aria-label="%s home">%s<span><strong>%s</strong><small>%s</small></span></a>
  <form class="fsearch" action="catalog.html" method="get" role="search"><label class="sr" for="hq">Search the catalog</label><input id="hq" name="q" type="search" placeholder="%s"><button type="submit">Search</button></form>
  <nav class="fnav" id="mainnav" aria-label="Main">
      %s
  </nav>
  <div class="fhead-act"><a class="qpill" href="catalog.html#list" data-qpill>%s<span>Quote list</span> <b data-qcount>0</b></a><button class="fmenu" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div></header>
''' % (G.MAIN_URL, E(site["name"]), logo(site), E(f["wordmark"]).replace("Signalitic ", '<span class="bw">Signalitic </span>'), E(f["tagline"]), f["search_ph"], links, svg("list"))


def fam_trust(site):
    items = [("clock", "Firm quote in 1 business day"), ("card", "Purchase card or PO, Net 30"), ("truck", "FOB destination, to your door"),
             ("doc", "Maker and origin on every line")]
    return '<div class="ftrust"><div class="wrap"><ul>%s</ul></div></div>' % "".join("<li>%s%s</li>" % (svg(i), t) for i, t in items)


def fam_foot(site, extra_js=""):
    doors = DOM.sector_doors(site["slug"])
    f = site["fam"]
    nav = f["nav"]("index.html")
    shop = "".join('<a href="%s">%s</a>' % (h, t) for h, t, _ in nav)
    return '''<footer class="ffoot"><div class="wrap">
  <div><div class="big">%s</div><p>A Signalitic Inc store. We supply products only, delivered to your building, with a firm line-item quote first.</p>
    <div class="id">Signalitic Inc<br>477 County Road 2500 North<br>Mahomet, Illinois 61853<br>UEI <span data-f="uei">X3CHCA59D4G3</span> &middot; NAICS 424130</div></div>
  <div><h4>Shop</h4>%s</div>
  <div><h4>Contact</h4><a data-f="emailLink" href="mailto:signalitic@gmail.com">signalitic@gmail.com</a><a href="index.html#quote">Request a quote</a><a href="catalog.html#list">Your quote list</a></div>
  %s
  <div class="fine"><span data-f="cardOnly">%s. </span>&copy; <span id="yr">2026</span> Signalitic Inc. %s is operated by Signalitic Inc, an independent commercial supplier and reseller. This is not a government website, and Signalitic Inc is not affiliated with or endorsed by any government agency, university or manufacturer. Brand names belong to their owners. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
<div class="mbar"><a class="btn line" data-f="emailLink" href="mailto:signalitic@gmail.com">Email us</a><a class="btn" href="catalog.html#list">Quote list (<span data-qcount>0</span>)</a></div>
<script src="config.js"></script>
<script src="app.js"></script>
<script src="fam.js"></script>%s''' % (E(site["name"]), shop, doors, G.GPC, E(site["name"]), extra_js)


# ------------------------------------------------------------------ paper: the "Match my dispenser" finder
def _paper_rows(payload):
    rows = []
    for it in payload["items"]:
        sp = it.get("sp") or {}
        if it["s"] not in ("paper-towels", "toilet-tissue", "facial-napkins", "soap-sanitizer"):
            continue
        rows.append({"i": it["i"], "n": it["n"], "p": it.get("p", ""), "s": it["s"], "f": sp.get("format") or "",
                     "w": sp.get("roll_width_in"), "c": sp.get("core_in")})
    return rows


def opt(name, val, label, pic=None, checked=False):
    return ('<div class="opt"><input type="radio" name="%s" id="%s-%s" value="%s"%s><label for="%s-%s">%s%s</label></div>'
            % (name, name, val, val, " checked" if checked else "", name, val, G.draw(pic) if pic else "", label))


PICS = ["hardwound", "touchless", "multifold", "cfold", "singlefold", "centerpull", "tp", "jrt", "coreless", "facial", "soap"]


def paper_finder(payload):
    step1 = "".join(opt("fd", v, l, p) for v, l, p in [("towel", "Paper towels", "hardwound"), ("tissue", "Toilet tissue", "tp"), ("soap", "Hand soap", "soap"), ("seat", "Seat covers", "seat")])
    data = json.dumps(_paper_rows(payload), separators=(",", ":"))
    return '''<div class="tool" id="finder" aria-labelledby="finderH">
  <div class="tool-top"><span id="finderH">Match my dispenser</span><small>3 quick picks</small></div>
  <div class="tool-body">
    <fieldset class="tq"><legend><span>1</span>What does it dispense?</legend><div class="opts">%s</div></fieldset>
    <fieldset class="tq" id="fq2" hidden><legend><span>2</span><b id="fq2t">Which kind?</b></legend><div class="opts" id="fq2o"></div></fieldset>
    <fieldset class="tq" id="fq3" hidden><legend><span>3</span>Roll size (optional, it sharpens the match)</legend>
      <div class="opts row" id="fq3w"></div><div class="opts row" id="fq3c"></div></fieldset>
    <div class="tres" id="fres" aria-live="polite"><p>Pick what the dispenser holds. The match uses the format, width and core of each refill we list.</p></div>
    <div class="tfoot"><span>Can't tell? Send a photo of the label inside the cover.</span><a class="btn sm line" href="#quote">Send a photo or model</a></div>
  </div>
</div>
<div hidden>%s</div>
<script type="application/json" id="finder-data">%s</script>''' % (step1, "".join('<span data-pic="%s">%s</span>' % (k, G.draw(k)) for k in PICS), data.replace("</", "<\\/"))


# ------------------------------------------------------------------ home page (paper)
def pick(payload, rx):
    for it in payload["items"]:
        if re.search(rx, it["n"]):
            return it
    raise AssertionError("no item for " + rx)


def chips(it):
    sp, out = it.get("sp") or {}, []
    for k, fmt in (("format", "%s"), ("ply", "%s-ply"), ("roll_width_in", "%s in wide"), ("roll_length_ft", "%s ft"), ("core_in", "%s in core"),
                   ("capacity_gal", "%s gal"), ("gauge", "%s"), ("_", "")):
        v = sp.get(k)
        if v not in (None, "", 0):
            out.append(fmt % v)
    return "".join("<span>%s</span>" % E(str(c)) for c in out[:4])


def pcard(it, pic, badge=""):
    return ('<article class="pcard"><div class="pic">%s%s</div><div class="tx"><h3>%s</h3><div class="pk">%s</div><div class="chips">%s</div>'
            '<div class="price">Firm price in 1 business day</div>'
            '<button class="btn sm line" type="button" data-add="%s" data-n="%s" data-p="%s">Add to quote list</button></div></article>'
            % ('<span class="badge">%s</span>' % badge if badge else "", G.draw(pic), E(it["n"]), E(it.get("p", "")), chips(it),
               it["i"], E(it["n"]).replace('"', "&quot;"), E(it.get("p", "")).replace('"', "&quot;")))


def fam_home_paper(site, payload, guide_objs):
    f = site["fam"]
    tiles = "".join('<a class="jtile" href="catalog.html?cat=%s"><span class="pic">%s</span><span class="tx"><b>%s</b><span class="d">%s</span><span class="n">%d item types &rarr;</span></span></a>'
                    % (g["id"], G.draw(g["draw"]), g["job"], g["blurb"], g["_n"]) for g in site["groups"])
    best = [(r"^Hardwound roll towel, 8 in x 800 ft, white", "hardwound", "Recycled option"), (r"^Multifold towel, 9.2 in x 9.4 in, white, 250", "multifold", ""),
            (r"^Jumbo roll \(JRT\) bath tissue, 2-ply, 3.5 in x 1,000", "jrt", ""), (r"^Coreless high-capacity bath tissue, 2-ply, 1,000", "coreless", ""),
            (r"^Center-pull towel", "centerpull", ""), (r"^Standard bath tissue, 2-ply, 500", "tp", "Recycled option"),
            (r"^Trash liner, 40 x 46", "liner", ""), (r"^Foam hand soap, 1,200 mL cartridge", "soap", "")]
    cards = ""
    for rx, pic, badge in best:
        try:
            it = pick(payload, rx)
        except AssertionError:
            continue
        cards += pcard(it, pic, badge if it.get("e") else "")
    guides = "".join('<a class="short" href="%s"><span class="ic">%s</span><span><b>%s</b><span>%s</span></span></a>'
                     % (g["file"], svg("doc"), g["title"], g["blurb"]) for g in guide_objs)
    faq = ""
    for q, key, ans in site["faq"]:
        faq += '<details><summary>%s</summary><p%s>%s</p></details>\n    ' % (q, ' data-f="%s"' % key if key else "", ans if ans else "Yes, up to your card's limit.")
    total = payload["total"]
    body = fam_head(site, home=True) + '''
<main id="main">
<section class="fhero"><div class="wrap">
  <div>
    <span class="kicker">%s</span>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <div class="actions"><a class="btn" href="catalog.html">Browse %d item types</a><a class="btn ghost" href="#quote">Get a quote</a></div>
  </div>
  %s
</div></section>
%s

<section class="fsec" id="categories"><div class="wrap">
  <div class="fhd"><div><span class="kick">Shop by job</span><h2>What are you restocking?</h2></div><p>Open a job to see every size, pack and spec, then add what you need to one quote list. No account, no login.</p></div>
  <div class="jtiles">%s</div>
</div></section>

<section class="fsec mist" id="formats"><div class="wrap">
  <div class="fhd"><div><span class="kick">Common formats</span><h2>The refills most buildings run on</h2></div><p>Each card shows the size, ply and case pack. Prices come back on a firm quote within one business day; nothing here is a guess.</p></div>
  <div class="pcards">%s</div>
  <p style="margin-top:22px"><a class="btn line" href="catalog.html">See all %d item types &rarr;</a></p>
</div></section>

<section class="fsec dark" id="photo"><div class="wrap">
  <div class="fhd" style="margin-bottom:0"><div><span class="kick">Proprietary dispenser?</span><h2>Send a photo of the label. We find the refill.</h2></div>
  <div><p>Many dispensers take only their own brand's refill. Photograph the label inside the cover, or type the make and model, and we quote the correct refill or a compatible one. A compatible refill is always labeled as compatible, never as the original brand.</p>
  <div class="actions" style="display:flex;gap:12px;flex-wrap:wrap;margin-top:18px"><a class="btn" href="#quote">Send the make and model</a><a class="btn ghost" href="#finder">Use the finder</a></div></div></div>
</div></section>

<section class="fsec" id="public"><div class="wrap">
  <div class="fhd"><div><span class="kick">Public buyers</span><h2>Built for card holders, schools and agencies</h2></div><p>The facts a buyer has to check before an order, in one place.</p></div>
  <div class="pub">
    <div class="pub-card"><h3>Company facts</h3><dl>
      <div><dt>Legal name</dt><dd>Signalitic Inc</dd></div>
      <div><dt>Address</dt><dd>Mahomet, Illinois 61853</dd></div>
      <div><dt>UEI</dt><dd class="mono" data-f="uei">X3CHCA59D4G3</dd></div>
      <div><dt>NAICS</dt><dd class="mono">424130 &middot; 424690</dd></div>
      <div><dt>Size</dt><dd>Small business</dd></div>
      <div><dt>SAM.gov</dt><dd><span class="pill2">Submitted Dec 8, 2026</span></dd></div>
      <div><dt>Delivery</dt><dd>FOB destination</dd></div>
    </dl></div>
    <div class="pub-card"><h3>What we do on every order</h3><ul class="ticks">
      <li><span><b>Recycled content stated</b><span>Federal buyers must buy recycled-content paper under the EPA Comprehensive Procurement Guideline. Each line shows the recycled content.</span></span></li>
      <li><span><b>AbilityOne checked first</b><span>For federal orders, if an item is on the AbilityOne Procurement List we tell you before we quote it.</span></span></li>
      <li><span><b>Safety Data Sheets with chemicals</b><span>Sent with the quote for every cleaning chemical.</span></span></li>
      <li data-f="cardOnly"><span><b>Purchase card friendly</b><span>Pay a secure invoice for exactly the quoted amount, within your card's own limit.</span></span></li>
    </ul></div>
  </div>
</div></section>

<section class="fsec mist" id="guides"><div class="wrap">
  <div class="fhd"><div><span class="kick">Guides</span><h2>Short guides that prevent a wrong order</h2></div><p>Can sizes for liners, and which refill goes in which dispenser.</p></div>
  <div class="shorts">%s<a class="short" href="catalog.html?q=recycled"><span class="ic">%s</span><span><b>Recycled-content paper</b><span>Towel and tissue options with recycled content, for EPA CPG buys.</span></span></a></div>
</div></section>

<section class="fsec" id="faq"><div class="wrap">
  <div class="fhd"><div><span class="kick">Questions</span><h2>Quick answers</h2></div><p>Anything else: one email, answered the same business day.</p></div>
  <div class="ffaq">
    %s
  </div>
</div></section>

%s
</main>
''' % (f["kicker"], f["h1"], f["lede"], total, paper_finder(payload), fam_trust(site), tiles, cards, total,
       guides, svg("leaf"), faq,
       fam_quote(site)) \
        + fam_foot(site)
    return body


# ------------------------------------------------------------------ theme
def fam_theme_css(site):
    f = site["fam"]
    return '''
/* family theme: %(name)s */
:root{--brand:%(brand)s;--deep:%(deep)s;--bright:%(bright)s;--tint:%(tint)s;--aqua:%(aqua)s;--action:%(action)s;--action-ink:%(action_ink)s;
  --display:"%(display)s","Public Sans",system-ui,sans-serif;--hero-bg:%(hero_bg)s;--hero-ink:#fff;--hero-sub:rgba(255,255,255,.86);
  --kicker-bg:rgba(255,255,255,.12);--kicker-ink:#fff;--tile2:%(tile2)s;--tile3:%(tile3)s;--tile4:%(tile4)s}
''' % dict(f, name=site["name"]) + f.get("css", "")


# ------------------------------------------------------------------ the shared request step (brief A, quote list item 4-6)
def fam_quote(site, who=None, items_ph="One per line: item, size or part number, quantity. Or a dispenser make and model."):
    who = who or ["Office or department buyer", "Purchase card holder", "Facilities or custodial manager", "School or university buyer", "State or local buyer", "Federal buyer", "Other"]
    wopts = "".join("<option>%s</option>" % o for o in who)
    return '''<section class="fsec mist" id="quote"><div class="wrap fq">
  <div class="fq-side">
    <span class="kick">Request a quote</span>
    <h2>Send the list. Get a firm price.</h2>
    <p>Items from your quote list fill in below. A dispenser model or a photo of the label is plenty to start.</p>
    <ul class="ticks">
      <li><span><b>By the next business day</b><span>Received by 3 pm Central, quoted by the end of the next business day.</span></span></li>
      <li><span><b>Every line spelled out</b><span>Maker, part number, country of origin, price and valid-through date.</span></span></li>
      <li><span><b>Nothing to pay until you approve</b><span>Purchase order, Net 30, or a card invoice for exactly the quoted amount.</span></span></li>
    </ul>
    <p class="fq-mail">Or email <a data-f="emailLink" href="mailto:signalitic@gmail.com">signalitic@gmail.com</a></p>
  </div>
  <div class="fq-card">
    <form id="rfqForm" novalidate>
      <p class="req-note">Fields marked <span class="star" aria-hidden="true">*</span><span class="sr">with a star</span> are needed. Everything else is optional.</p>
      <div class="f"><label for="q-email">Work email <span class="star" aria-hidden="true">*</span></label><input id="q-email" name="email" type="email" autocomplete="email" required aria-required="true"><span class="why">Where the quote goes.</span></div>
      <div class="f"><label for="q-name">Your name</label><input id="q-name" name="name" autocomplete="name"></div>
      <div class="f wide"><label for="q-items">What you need <span class="star" aria-hidden="true">*</span></label><textarea id="q-items" name="items" rows="5" placeholder="%s"></textarea><span class="why" id="q-from-list" hidden></span></div>
      <div class="f wide"><label for="q-agency">School, agency or office</label><input id="q-agency" name="agency" autocomplete="organization" placeholder="e.g. Facilities and Services"></div>
      <details class="more wide"><summary>More detail (optional): delivery ZIP, date, payment, phone</summary><div class="more-in">
        <div class="f"><label for="q-zip">Deliver-to ZIP</label><input id="q-zip" name="zip" inputmode="numeric" autocomplete="postal-code"><span class="why">So freight is in the price.</span></div>
        <div class="f"><label for="q-due">Needed by</label><input id="q-due" name="due" type="date"></div>
        <div class="f"><label for="q-who">I am a</label><select id="q-who" name="who"><option value="">Select</option>%s</select></div>
        <div class="f"><label for="q-fund">Paying by</label><select id="q-fund" name="fund"><option value="">Select</option><option>Purchase order or contract</option><option data-f="cardOnly">Government purchase card</option><option>Not sure yet</option></select></div>
        <div class="f"><label for="q-sol">PO or reference number</label><input id="q-sol" name="sol"></div>
        <div class="f"><label for="q-phone">Phone</label><input id="q-phone" name="phone" type="tel" autocomplete="tel"><span class="why">Only if a question would hold up the quote.</span></div>
        <label class="tick"><input type="checkbox" name="orEqual" checked> An equal brand is fine (always labeled as an equal on the quote)</label>
      </div></details>
      <div class="hp" aria-hidden="true"><label for="q-website">Leave this empty</label><input id="q-website" name="website" tabindex="-1" autocomplete="off"></div>
      <div class="send wide"><button class="btn" type="submit">Send my request &rarr;</button><small id="rfqMsg" role="status">We reply within one business day. Nothing is charged until you approve a quote.</small></div>
      <div class="fallback wide" id="rfqFallback" hidden>
        <p><strong>Email program did not open?</strong> Copy the text below and send it to <a data-f="emailLink" href="mailto:signalitic@gmail.com">signalitic@gmail.com</a>.</p>
        <textarea id="rfqText" rows="8" readonly aria-label="Request text to copy"></textarea>
        <button class="btn sm line" type="button" id="rfqCopy">Copy RFQ text</button>
      </div>
    </form>
    <div class="done" id="rfqDone" tabindex="-1" hidden>
      <span class="kick">Received</span><h3>Thank you. Your request is in.</h3>
      <p><span id="rfqHow">Your request reached our inbox.</span> Keep this reference number:</p>
      <div class="ref mono" id="rfqRef">SIG-</div>
      <p>Received by 3 pm Central, you get a firm quote by the end of the next business day. If we cannot meet your date, we tell you the same day.</p>
    </div>
  </div>
</div></section>''' % (items_ph, wopts)

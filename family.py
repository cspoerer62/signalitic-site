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


GLYPH = {
    # paper roll seen end-on, with the sheet running off it
    "paper": '<circle cx="17" cy="18" r="9" fill="none" stroke="#fff" stroke-width="3.6"/><circle cx="17" cy="18" r="2.6" fill="%(b)s"/><path d="M26 18v12H12" fill="none" stroke="#fff" stroke-width="3.6" stroke-linejoin="round"/>',
    # water drop
    "restroom": '<path d="M20 7c5 7 9 11.5 9 16.5a9 9 0 0 1-18 0C11 18.5 15 14 20 7z" fill="none" stroke="#fff" stroke-width="3.4" stroke-linejoin="round"/><path d="M16 24.5a4 4 0 0 0 4 4" fill="none" stroke="%(b)s" stroke-width="3" stroke-linecap="round"/>',
    # warning triangle
    "safety": '<path d="M20 7l13 23H7z" fill="%(b)s" stroke="%(b)s" stroke-width="2" stroke-linejoin="round"/><rect x="18.3" y="14" width="3.4" height="9" rx="1.2" fill="%(d)s"/><rect x="18.3" y="25" width="3.4" height="3.2" rx="1.2" fill="%(d)s"/>',
}


def logo_svg(site, xmlns=False):
    f = site["fam"]
    g = GLYPH[f.get("home") or "paper"] % dict(b=f["bright"], d=f["deep"])
    return ('<svg %sviewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" rx="10" fill="%s"/>%s</svg>'
            % ('xmlns="http://www.w3.org/2000/svg" ' if xmlns else "", f["deep"], g))


def logo(site):
    return logo_svg(site)


# ------------------------------------------------------------------ chrome
def fam_head(site, home=False):
    f = site["fam"]
    pre = "" if home else "index.html"
    nav = f["nav"](pre)
    links = "\n      ".join('<a href="%s"%s>%s</a>' % (h, ' class="tool"' if tool else "", t) for h, t, tool in nav)
    return '''<a class="skip" href="#main">Skip to content</a>
<div class="fstrip"><div class="wrap">
  <div><span><i></i><b>Signalitic Inc</b></span><span data-f="factStrip">%s</span>%s<span class="x">Quote target: next business day</span></div>
  <div><span data-f="cardOnly">Visa and Mastercard purchase cards accepted on a secure invoice</span><a href="%s">Federal contracting officers &rarr;</a></div>
</div></div>
<header class="fhead" id="head"><div class="wrap">
  <a class="flogo" href="index.html" aria-label="%s home">%s<span><strong>%s</strong><small>%s</small></span></a>
  <form class="fsearch" action="catalog.html" method="get" role="search"><label class="sr" for="hq">Search the catalog</label><input id="hq" name="q" type="search" placeholder="%s"><button type="submit">Search</button></form>
  <nav class="fnav" id="mainnav" aria-label="Main">
      %s
  </nav>
  <div class="fhead-act"><a class="qpill" href="catalog.html#list" data-qpill>%s<span>Quote list</span> <b data-qcount>0</b></a><button class="fmenu" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div></header>
''' % (G.FACT, G.PHONE, G.MAIN_URL, E(site["name"]), logo(site), E(f["wordmark"]).replace("Signalitic ", '<span class="bw">Signalitic </span>'), E(f["tagline"]), f["search_ph"], links, svg("list"))


def fam_trust(site):
    items = [("clock", "Quote target: next business day"), ("card", "Card now; PO once we are your vendor"), ("truck", "FOB destination. Tracking when the carrier issues it."),
             ("doc", "Maker and origin named on each quote line")]
    return '<div class="ftrust"><div class="wrap"><ul>%s</ul></div></div>' % "".join("<li>%s%s</li>" % (svg(i), t) for i, t in items)


def fam_foot(site, extra_js=""):
    doors = DOM.sector_doors(site["slug"])
    f = site["fam"]
    nav = f["nav"]("index.html")
    shop = "".join('<a href="%s">%s</a>' % (h, t) for h, t, _ in nav)
    return '''<footer class="ffoot"><div class="wrap">
  <div><div class="big">%s</div><p>A Signalitic Inc store. We supply products only, delivered to your building, with a firm line-item quote first.</p>
    <div class="id">Signalitic Inc<br>477 County Road 2500 North<br>Mahomet, Illinois 61853<br>UEI <span data-f="uei">X3CHCA59D4G3</span> &middot; NAICS 424130<br>SAM.gov: <span data-f="samShort">Submitted December 8, 2026</span></div></div>
  <div><h4>Shop</h4>%s</div>
  <div><h4>Contact</h4><a data-f="emailLink" href="mailto:signalitic@gmail.com">signalitic@gmail.com</a><a href="index.html#quote">Request a quote</a><a href="catalog.html#list">Your quote list</a></div>
  %s
  <div class="fine"><span data-f="cardOnly">%s. </span>&copy; <span id="yr">2026</span> Signalitic Inc. %s is operated by Signalitic Inc, an independent commercial supplier and reseller. This is not a government website, and Signalitic Inc is not affiliated with or endorsed by any government agency, university or manufacturer. Brand names belong to their owners. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
<div class="mbar"><a class="btn line" data-f="phoneCall" href="#" hidden>Call</a><a class="btn line" data-f="emailLink" href="mailto:signalitic@gmail.com">Email us</a><a class="btn" href="catalog.html#list">Quote list (<span data-qcount>0</span>)</a></div>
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
            '<div class="price">Quote target: next business day</div>'
            '<button class="btn sm line" type="button" data-add="%s" data-n="%s" data-p="%s">Add to quote list</button></div></article>'
            % ('<span class="badge">%s</span>' % badge if badge else "", G.draw(pic), E(it["n"]), E(it.get("p", "")), chips(it),
               it["i"], E(it["n"]).replace('"', "&quot;"), E(it.get("p", "")).replace('"', "&quot;")))


def fam_home_paper(site, payload, guide_objs):
    f = site["fam"]
    tiles = "".join('<a class="jtile" href="catalog.html?cat=%s"><span class="pic">%s</span><span class="tx"><b>%s</b><span class="d">%s</span><span class="n">%d item types &rarr;</span></span></a>'
                    % (g["id"], G.draw(g["draw"]), g["job"], g["blurb"], g["_n"]) for g in site["groups"])
    best = [(r"^Hardwound roll towel, 8 in x 800 ft, white", "hardwound", ""), (r"^Multifold towel, 9.2 in x 9.4 in, white, 250", "multifold", ""),
            (r"^Jumbo roll \(JRT\) bath tissue, 2-ply, 3.5 in x 1,000", "jrt", ""), (r"^Coreless high-capacity bath tissue, 2-ply, 1,000", "coreless", ""),
            (r"^Center-pull towel", "centerpull", ""), (r"^Standard bath tissue, 2-ply, 500", "tp", ""),
            (r"^Trash liner, 40 x 46", "liner", ""), (r"^Foam hand soap, 1,200 mL cartridge", "soap", "")]
    cards = ""
    for rx, pic, badge in best:
        try:
            it = pick(payload, rx)
        except AssertionError:
            continue
        cards += pcard(it, pic)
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
  <div class="fhd"><div><span class="kick">Common formats</span><h2>The refills most buildings run on</h2></div><p>Each card shows the size, ply and case pack. Sizes are checked against your dispenser before we quote, and we aim to send the firm price by the next business day.</p></div>
  <div class="pcards">%s</div>
  <p style="margin-top:22px"><a class="btn line" href="catalog.html">See all %d item types &rarr;</a></p>
</div></section>

<section class="fsec dark slim" id="photo"><div class="wrap">
  <div class="fhd" style="margin-bottom:0"><div><span class="kick">Brand-locked dispenser?</span><h2>Send a photo of the label. We find the refill.</h2></div>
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
      <div><dt>Size</dt><dd>Small business (self-assessed, not yet certified)</dd></div>
      <div><dt>SAM.gov</dt><dd><span class="pill2">Submitted Dec 8, 2026</span></dd></div>
      <div><dt>Delivery</dt><dd>FOB destination. Tracking when the carrier issues it.</dd></div>
    </dl></div>
    <div class="pub-card"><h3>What we do on every order</h3><ul class="ticks">
      <li><span><b>Recycled content stated</b><span>Federal buyers must buy recycled-content paper under the EPA Comprehensive Procurement Guideline. Each quote line states the recycled content of what we offer.</span></span></li>
      <li><span><b>AbilityOne checked first</b><span>For federal orders, if an item is on the AbilityOne Procurement List we tell you before we quote it.</span></span></li>
      <li><span><b>Safety Data Sheets with chemicals</b><span>Sent with the quote for every cleaning chemical.</span></span></li>
      <li data-f="cardOnly"><span><b>Purchase card friendly</b><span>Pay a secure invoice for exactly the quoted amount, within your card's own limit.</span></span></li>
    </ul></div>
  </div>
</div></section>

<section class="fsec mist" id="faq"><div class="wrap">
  <div class="fhd"><div><span class="kick">Guides and answers</span><h2>Get it right the first time</h2></div><p>Liner sizes, which refill goes in which dispenser, and the questions buyers ask most.</p></div>
  <div class="shorts" id="guides" style="margin-bottom:22px">%s<a class="short" href="catalog.html?q=recycled"><span class="ic">%s</span><span><b>Recycled-content paper</b><span>Towel and tissue options with recycled content, for EPA CPG buys.</span></span></a></div>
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
      <li><span><b>Nothing to pay until you approve</b><span>A purchase order once we are set up as your vendor, or a card invoice for exactly the quoted amount.</span></span></li>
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
      <div class="send wide"><button class="btn" type="submit">Prepare my request email &rarr;</button><small id="rfqMsg" role="status">We aim to quote by the next business day. Nothing is charged until you approve a quote.</small></div>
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


# ------------------------------------------------------------------ restroom
G.D["grabbar"] = '<path d="M16 34h60"/><rect x="8" y="25" width="9" height="18" rx="2"/><rect x="75" y="25" width="9" height="18" rx="2"/><path d="M8 52h76" stroke-dasharray="3 4"/>'
G.D["dryer"] = '<rect x="22" y="8" width="48" height="34" rx="9"/><path d="M34 21h24"/><path d="M38 47v5M46 47v8M54 47v5"/>'
G.D["mirror"] = '<rect x="24" y="5" width="44" height="56" rx="3"/><path d="M33 22l11-9M33 35l22-18"/>'
G.D["rsign"] = '<rect x="20" y="8" width="52" height="50" rx="5"/><circle cx="46" cy="21" r="4"/><path d="M46 27v12M39 31h14M41 49l5-10 5 10"/><circle cx="30" cy="50" r="1.4"/><circle cx="34" cy="50" r="1.4"/><circle cx="58" cy="50" r="1.4"/><circle cx="62" cy="50" r="1.4"/>'
G.D["hinge"] = '<rect x="30" y="8" width="14" height="50" rx="2"/><rect x="48" y="8" width="14" height="50" rx="2"/><path d="M44 18h4M44 33h4M44 48h4"/>'


_ADA_N = [0]


def ada_svg(compact=False):
    """Wall elevation, 1 in = 5 px, floor at y=440. Numbers only from 08-standards-verified.md (2010 ADA Standards)."""
    F0 = 440
    y = lambda h: F0 - h * 5
    _ADA_N[0] += 1
    u = str(_ADA_N[0])
    t = []
    t.append('<svg class="ada" viewBox="0 0 800 470" role="img" aria-labelledby="adaT%s adaD%s"><title id="adaT%s">Mounting heights at a glance</title>'
             '<desc id="adaD%s">Grab bar top 33 to 36 inches. Toilet paper 7 to 9 inches in front of the toilet, outlet 15 to 48 inches high. '
             'Mirror bottom edge 40 inches maximum over a sink, 35 inches elsewhere. Operable parts 15 to 48 inches. '
             'Objects with a leading edge 27 to 80 inches high project 4 inches maximum.</desc>' % (u, u, u, u))
    t.append('<defs><pattern id="hatch%s" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#FFF1DC"/>'
             '<path d="M0 0v8" stroke="#B45309" stroke-width="2"/></pattern></defs>' % u)
    t.append('<rect width="800" height="470" fill="#F7FBFD"/>')
    # scale
    t.append('<path d="M72 %d V%d" stroke="#0A2540" stroke-width="2"/>' % (y(80), F0))
    for h in (15, 27, 40, 48, 80):
        t.append('<path d="M66 %d h12" stroke="#0A2540" stroke-width="2"/><text x="60" y="%d" text-anchor="end" class="n">%d in</text>' % (y(h), y(h) + 5, h))
    # zone 1: toilet, grab bar, toilet paper
    t.append('<path d="M104 %d v-46 h64 v-14 h16 v14 c0 20-12 32-28 36 v10 z" fill="#fff" stroke="#0A2540" stroke-width="2.5"/>' % F0)
    t.append('<rect x="96" y="%d" width="176" height="9" rx="4.5" fill="#0B5FD8"/>' % (y(34.5) - 4))
    t.append('<text x="96" y="%d" class="l">Grab bar top 33&#8211;36 in</text>' % (y(34.5) - 16))
    t.append('<rect x="206" y="%d" width="34" height="24" rx="5" fill="#fff" stroke="#0A2540" stroke-width="2.5"/>' % y(22))
    t.append('<text x="196" y="%d" class="s">Toilet paper 7&#8211;9 in</text><text x="196" y="%d" class="s">in front of the toilet,</text><text x="196" y="%d" class="s">outlet 15&#8211;48 in</text>' % (y(22) + 44, y(22) + 60, y(22) + 76))
    # zone 2: sink and mirror
    t.append('<rect x="318" y="%d" width="112" height="%d" rx="4" fill="#EAF8FC" stroke="#0A2540" stroke-width="2.5"/>' % (y(70), y(40) - y(70)))
    t.append('<path d="M330 %d l18 -14 M330 %d l34 -26" stroke="#007C9E" stroke-width="2"/>' % (y(45), y(54)))
    t.append('<path d="M306 %d h136" stroke="#B45309" stroke-width="2.5" stroke-dasharray="6 4"/>' % y(40))
    t.append('<path d="M308 %d h132 l-10 18 h-112z" fill="#fff" stroke="#0A2540" stroke-width="2.5"/>' % y(34))
    t.append('<text x="306" y="%d" class="l">Mirror bottom edge</text><text x="306" y="%d" class="s">40 in max over a sink,</text><text x="306" y="%d" class="s">35 in elsewhere</text>' % (y(80) + 4, y(80) + 21, y(80) + 37))
    # zone 3: protruding objects
    t.append('<rect x="470" y="%d" width="24" height="%d" fill="url(#hatch%s)" stroke="#B45309" stroke-width="1.5"/>' % (y(80), y(27) - y(80), u))
    t.append('<text x="502" y="%d" class="l">4 in max projection</text><text x="502" y="%d" class="s">for wall objects with a</text><text x="502" y="%d" class="s">leading edge 27&#8211;80 in</text>' % (y(80) + 4, y(80) + 21, y(80) + 37))
    # zone 4: reach range
    t.append('<rect x="560" y="%d" width="220" height="%d" rx="6" fill="#DDF7EE"/>' % (y(48), y(15) - y(48)))
    t.append('<rect x="594" y="%d" width="40" height="54" rx="6" fill="#fff" stroke="#0A2540" stroke-width="2.5"/>' % y(44))
    t.append('<rect x="676" y="%d" width="62" height="38" rx="9" fill="#fff" stroke="#0A2540" stroke-width="2.5"/>' % y(42))
    t.append('<text x="572" y="%d" class="l" fill="#0B6B4F">Operable parts 15&#8211;48 in</text><text x="572" y="%d" class="s">soap, towel and dryer controls;</text><text x="572" y="%d" class="s">lower when reaching over</text><text x="572" y="%d" class="s">an obstruction</text>' % (y(15) - 52, y(15) - 36, y(15) - 20, y(15) - 5))
    t.append('<path d="M0 %d h800" stroke="#0A2540" stroke-width="3"/>' % F0)
    t.append('<style>.ada text{font-family:"Public Sans",system-ui,sans-serif;fill:#0A2540}.ada .n{font:600 13px "IBM Plex Mono",monospace}.ada .l{font-weight:800;font-size:16px}.ada .s{font-size:14px}</style></svg>')
    return "".join(t)


ADA_NOTE = ("Selected dimensions from the 2010 ADA Standards for Accessible Design (sections 308 reach ranges, 307 protruding objects, 603.3 mirrors, "
            "609.4 grab bar height, 609.2 and 609.3 grab bar size and wall space, 604.7 toilet paper dispensers). The standard has exceptions and more rules than fit here; state and local codes may add more. "
            "Your architect or building official decides what applies. This is a summary for ordering, not legal advice.")


def guide_ada(site):
    rows = [("Grab bar, top of gripping surface", "33&#8211;36 in above the floor", "609.4"),
            ("Grab bar, outside diameter (round)", "1-1/4 to 2 in", "609.2.1"),
            ("Grab bar, space to the wall", "1-1/2 in", "609.3"),
            ("Toilet paper dispenser", "Centerline 7&#8211;9 in in front of the toilet; outlet 15&#8211;48 in above the floor", "604.7"),
            ("Mirror over a sink or countertop", "Bottom edge of reflecting surface 40 in max", "603.3"),
            ("Mirror not over a sink", "Bottom edge of reflecting surface 35 in max", "603.3"),
            ("Operable parts (soap, towel, dryer controls)", "15&#8211;48 in, unobstructed reach", "308.2.1, 308.3.1"),
            ("Reaching forward over an obstruction", "48 in max if the reach is 20 in deep or less; 44 in max if 20&#8211;25 in deep", "308.2.2"),
            ("Reaching sideways over an obstruction", "48 in max if the reach is 10 in deep or less; 46 in max if 10&#8211;24 in deep", "308.3.2"),
            ("Wall-mounted objects, leading edge 27&#8211;80 in high", "Project 4 in max into the walkway", "307.2"),
            ("Headroom along a walkway", "80 in min clear height", "307.4")]
    tbl = "".join("<tr><td data-l=\"What\">%s</td><td data-l=\"Dimension\"><b>%s</b></td><td data-l=\"Section\" class=\"mono\">%s</td></tr>" % r for r in rows)
    return dict(file="ada-mounting-heights.html", title="ADA mounting heights cheat sheet", draw="grabbar",
                blurb="Grab bar, mirror, dispenser and reach heights from the 2010 ADA Standards, on one wall.",
                cta=("Shop grab bars", "catalog.html?cat=grab-bars"),
                body='''<section class="fsec"><div class="wrap">
  <div class="adabox adascroll">%s</div>
  <div class="ctable-wrap" style="margin-top:28px"><table class="ctable adatable"><thead><tr><th>What</th><th>Dimension</th><th>Section</th></tr></thead><tbody>%s</tbody></table></div>
  <p class="adanote">%s</p>
  <div class="pub" style="margin-top:28px">
    <div class="pub-card"><h3>What we put on the quote</h3><ul class="ticks">
      <li><span><b>The maker's dimensions</b><span>Diameter, wall clearance, projection and mounting height range from the manufacturer's sheet, line by line.</span></span></li>
      <li><span><b>The maker's words, not ours</b><span>If a manufacturer states an item is designed to meet the ADA Standards, the quote quotes them. We do not certify installations.</span></span></li>
    </ul></div>
    <div class="pub-card"><h3>What to send us</h3><ul class="ticks">
      <li><span><b>Wall type and blocking</b><span>Drywall with blocking, masonry or partition, so the quote names the right mounting for your wall.</span></span></li>
      <li><span><b>Lengths and finish</b><span>Grab bar lengths per stall, finish, and whether flanges show.</span></span></li>
    </ul></div>
  </div>
</div></section>''' % (ada_svg(), tbl, ADA_NOTE))


ROOMS = [
    ("Men's restroom", "#0B5FD8", [("Towel dispensers", "?cat=dispensers"), ("Hand dryers", "?cat=hand-dryers"), ("Urinal screens", "?q=urinal"), ("Receptacles", "?cat=receptacles"), ("Signs", "?cat=signs")]),
    ("Women's restroom", "#007C9E", [("Sanitary receptacles", "?cat=feminine"), ("Seat covers", "?q=seat cover"), ("Mirrors", "?q=mirror"), ("Baby changing", "?q=baby changing"), ("Receptacles", "?cat=receptacles")]),
    ("Family and single-user", "#0B6B4F", [("Grab bars", "?cat=grab-bars"), ("Baby changing", "?q=baby changing"), ("Tilt mirror", "?q=tilt mirror"), ("Family sign", "?q=family restroom")]),
    ("Locker room", "#B45309", [("Robe hooks", "?q=hook"), ("Soap and sanitizer", "?cat=sanitizer"), ("Grab bars", "?cat=grab-bars"), ("Shelves", "?q=shelf")]),
    ("Break room", "#0A2540", [("Paper towels", "?q=towel"), ("Sanitizer stations", "?cat=sanitizer"), ("Liners", "?cat=liners"), ("Receptacles", "?cat=receptacles")]),
    ("Park and public restroom", "#5B3FD8", [("Partition hardware", "?q=partition"), ("Stainless mirrors", "?q=stainless mirror"), ("Hand dryers", "?cat=hand-dryers"), ("Liners", "?cat=liners")]),
]


def fam_home_restroom(site, payload, guide_objs):
    f = site["fam"]
    tiles = "".join('<a class="jtile" href="catalog.html?cat=%s"><span class="pic">%s</span><span class="tx"><b>%s</b><span class="d">%s</span><span class="n">%d item types &rarr;</span></span></a>'
                    % (g["id"], G.draw(g["draw"]), g["job"], g["blurb"], g["_n"]) for g in site["groups"])
    rooms = "".join('<div class="room" style="--rc:%s"><h3>%s</h3><div class="rchips">%s</div></div>'
                    % (c, n, "".join('<a href="catalog.html%s">%s</a>' % (h, t) for t, h in chips)) for n, c, chips in ROOMS)
    fin = []
    for name, q, sw in (("Stainless steel", "stainless", "linear-gradient(135deg,#e9edf1,#aeb7c0 45%,#f4f6f8 55%,#9aa4ae)"), ("Satin", "satin", "linear-gradient(135deg,#d7dde3,#bcc4cc)"),
                        ("Matte black", "matte black", "#1d1f22"), ("White", "white", "#ffffff")):
        n = sum(1 for it in payload["items"] if q in it["n"].lower())
        if n:
            fin.append('<a class="swatch" href="catalog.html?q=%s"><span style="background:%s"></span><b>%s</b><small>%d item%s</small></a>' % (q.replace(" ", "+"), sw, name, n, "" if n == 1 else "s"))
    doors = "".join('<a class="door" href="#quote" data-who="%s"><b>%s</b><span>%s</span></a>' % w for w in [
        ("School or university buyer", "Schools and campuses", "Summer refits, building by building, on one quote."),
        ("State or local buyer", "Cities and parks", "Vandal-resistant stainless and park restroom hardware."),
        ("Federal buyer", "Bases and federal offices", "Card buys under the micro-purchase limit, or a PO."),
        ("Facilities or custodial manager", "Building services", "Refills matched to the dispensers you already run.")])
    faq = "".join('<details><summary>%s</summary><p%s>%s</p></details>\n    ' % (q, ' data-f="%s"' % key if key else "", ans if ans else "Yes, up to your card's limit.") for q, key, ans in site["faq"])
    guides = "".join('<a class="short" href="%s"><span class="ic">%s</span><span><b>%s</b><span>%s</span></span></a>' % (g["file"], svg("doc"), g["title"], g["blurb"]) for g in guide_objs)
    chips = "".join('<a href="catalog.html?q=%s">%s</a>' % (q.replace(" ", "+"), q) for q in ("grab bar 36", "touchless towel dispenser", "hand dryer", "baby changing", "braille sign", "partition latch"))
    body = fam_head(site, home=True) + '''
<main id="main">
<section class="fhero"><div class="wrap">
  <div>
    <span class="kicker">%s</span>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <p class="needby">Need it by a date? Put it on the request; the quote says what can meet it.</p>
    <form class="hsearch" action="catalog.html" method="get" role="search"><label class="sr" for="hq2">Search restroom supplies</label><input id="hq2" name="q" type="search" placeholder="Try: grab bar 36, hand dryer, seat covers"><button class="btn" type="submit">Search</button></form>
    <div class="hchips"><span>Popular:</span>%s</div>
  </div>
  <a class="adamini" href="ada-mounting-heights.html" aria-label="Open the ADA mounting heights cheat sheet">
    <span class="adamini-top"><b>ADA quick check</b><small>Open the cheat sheet &rarr;</small></span>%s</a>
</div></section>
%s

<section class="fsec" id="rooms"><div class="wrap">
  <div class="fhd"><div><span class="kick">Shop by room</span><h2>What goes in each room</h2></div><p>Each room lists what usually goes in it. Tap a chip to see those items, then add them to one quote list.</p></div>
  <div class="rooms">%s</div>
</div></section>

<section class="fsec mist" id="categories"><div class="wrap">
  <div class="fhd"><div><span class="kick">Shop by type</span><h2>%d item types, grouped by what you replace</h2></div><p>Open a type to compare sizes, finishes and mounting in a table.</p></div>
  <div class="jtiles">%s</div>
</div></section>

<section class="fsec dark" id="ada"><div class="wrap adaband">
  <div><span class="kick">ADA quick check</span><h2>Check the height before you order.</h2>
  <p>Grab bars, mirrors, dispensers and reach ranges from the 2010 ADA Standards on one wall diagram; the cheat sheet adds a table with the section numbers. Every grab bar and dispenser quote states the maker's dimensions so you can check it against your plan.</p>
  <div class="actions" style="display:flex;gap:12px;flex-wrap:wrap;margin-top:20px"><a class="btn" href="ada-mounting-heights.html">Open the cheat sheet</a><a class="btn ghost" href="catalog.html?cat=grab-bars">Shop grab bars</a></div>
  <p class="adanote light">A summary for ordering, not legal advice. Your architect or building official decides what applies.</p></div>
  <div class="adabox">%s</div>
</div></section>

<section class="fsec" id="finder-sec"><div class="wrap fq">
  <div class="fq-side"><span class="kick">Refills that fit</span><h2>Match my dispenser</h2>
    <p>Three picks show which towels, tissue and soap we list in the format your dispenser takes. Brand-locked dispensers need the make and model; a photo of the label inside the cover is enough.</p>
    <div class="swatches" aria-label="Shop by finish"><b>Shop by finish</b>%s</div></div>
  %s
</div></section>

<section class="fsec mist" id="public"><div class="wrap">
  <div class="fhd"><div><span class="kick">Who we supply</span><h2>Public buildings, every kind</h2></div><p>Pick yours and the request form below opens with it filled in.</p></div>
  <div class="doors3">%s</div>
</div></section>

<section class="fsec" id="faq"><div class="wrap">
  <div class="fhd"><div><span class="kick">Guides and answers</span><h2>Before you order</h2></div><p>What to count, which liner fits which can, and the questions buyers ask most.</p></div>
  <div class="shorts" id="guides" style="margin-bottom:22px">%s</div>
  <div class="ffaq">
    %s
  </div>
</div></section>

%s
</main>
''' % (f["kicker"], f["h1"], f["lede"], chips, ada_svg(True), fam_trust(site), rooms, payload["total"], tiles, ada_svg(), "".join(fin), paper_finder(payload), doors, guides, faq,
       fam_quote(site, items_ph="One per line: item, size, finish, quantity. Or a dispenser make and model.")) + fam_foot(site)
    return body


# ------------------------------------------------------------------ safety and PPE (brief F)
STANDARDS = [("ANSI/ISEA Z308.1", "First aid kits, Class A and B", "catalog.html?cat=first-aid"),
             ("ANSI/ISEA 105", "Glove cut levels A1 to A9", "catalog.html?q=cut"),
             ("ANSI Z87.1", "Safety glasses, goggles, shields", "catalog.html?q=Z87.1"),
             ("ANSI Class 2 and 3", "Hi-vis vests and apparel", "catalog.html?q=hi-vis"),
             ("ANSI Z535", "DANGER, WARNING, CAUTION, NOTICE", "catalog.html?cat=signs"),
             ("NRR", "Earplugs and earmuffs by rating", "catalog.html?q=NRR")]

HAZARDS = [("Cuts and sharp edges", "catalog.html?q=cut", "glove"), ("Chemicals and splash", "catalog.html?q=chemical", "spill"),
           ("Eyes and face", "catalog.html?q=Z87.1", "glasses"), ("Noise", "catalog.html?q=NRR", "ear"),
           ("Being seen", "catalog.html?q=hi-vis", "vest"), ("Slips and trips", "catalog.html?cat=floor", "floorstripe"),
           ("Injuries and bleeding", "catalog.html?cat=first-aid", "firstaid"), ("Fire and exits", "catalog.html?cat=fire", "extinguisher")]

STARTERS = [("Front office or classroom", "For a front desk, classroom or small office.", [
                r"^First aid kit, ANSI/ISEA Z308\.1 Class A, 10 person", r"^First aid refill pack, ANSI Class A", r"^First aid refill, adhesive bandage",
                r"^Nitrile disposable glove, powder-free, industrial, 4 mil, blue, size L", r"^Safety sign, 'First Aid'", r"^Exit sign, photoluminescent"]),
            ("Custodial closet", "Cleaning chemicals, wet floors and body-fluid cleanup.", [
                r"^Nitrile disposable glove, powder-free, industrial, 6 mil, black, size L", r"^Chemical-resistant glove, nitrile", r"^Safety goggles, indirect vent",
                r"^Spill kit, universal, 5 gal", r"^Floor stand safety cone sign", r"^Bloodborne pathogen cleanup kit"]),
            ("Maintenance shop", "Sharp parts, noise, flying debris and lockout.", [
                r"^First aid kit, ANSI/ISEA Z308\.1 Class B, 25 person", r"^Cut-resistant glove, 13-gauge HPPE knit, nitrile palm, ANSI cut A4", r"^Safety glasses, clear lens, anti-fog",
                r"^Foam earplugs, disposable, uncorded", r"^Eyewash bottle station, double", r"^Lockout tag"]),
            ("Grounds and road crew", "Traffic, sun, rough handling and work far from a building.", [
                r"^Safety vest, hi-vis, ANSI Class 2, mesh, zipper", r"^Hard hat, Type I Class E, 4-point ratchet suspension, yellow", r"^Traffic cone, 36 in",
                r"^Safety glasses, gray tinted", r"^Leather palm work glove", r"^First aid kit, ANSI/ISEA Z308\.1 Class A, weatherproof"])]


def _safety_data(payload):
    its = payload["items"]
    gl = [it for it in its if re.search(r"glove", it["n"], re.I) and not re.search(r"dispenser", it["n"], re.I)]
    kits, refills = [], []
    for it in its:
        st = str((it.get("sp") or {}).get("standard", ""))
        m = re.search(r"Class ([AB])", st)
        if not m:
            continue
        if it["n"].startswith("First aid kit"):
            kits.append(dict(i=it["i"], n=it["n"], p=it.get("p", ""), c=m.group(1), pp=int(it["sp"].get("persons") or 0)))
        elif it["n"].startswith("First aid refill pack"):
            refills.append(dict(i=it["i"], n=it["n"], p=it.get("p", ""), c=m.group(1)))
    assert kits and refills and len(gl) > 20, (len(kits), len(refills), len(gl))
    return dict(gloves=[dict(i=it["i"], n=it["n"], p=it.get("p", "")) for it in gl], kits=kits, refills=refills)


def safety_tools(payload):
    g1 = "".join(opt("gq1", v, l, p) for v, l, p in [("cut", "Sharp edges, blades, glass", None), ("chem", "Chemicals or cleaners", None), ("heat", "Hot parts or welding", None),
                                                    ("impact", "Pinch points, knocks", None), ("grip", "Handling and grip", None), ("disp", "Short, clean tasks", None)])
    g2 = "".join(opt("gq2", v, l) for v, l in [("light", "Paper, packaging, light assembly"), ("medium", "Small parts, sheet metal edges, glass"), ("heavy", "Sharp metal, stamping, blades"), ("severe", "Heavy sharp metal, glass panes")])
    k1 = "".join(opt("kq1", v, l) for v, l in [("office", "Office, classroom, front desk"), ("vehicle", "Vehicle or outdoor crew"), ("shop", "Shop, kitchen, warehouse, lab"), ("remote", "High-risk or far from a clinic")])
    k2 = "".join(opt("kq2", v, l) for v, l in [("10", "Up to 10"), ("25", "Up to 25"), ("50", "Up to 50"), ("100", "Up to 100"), ("200", "200 or more")])
    k3 = "".join(opt("kq3", v, l) for v, l in [("wall", "On the wall"), ("port", "Carried around"), ("out", "Outdoors or wet")])
    data = json.dumps(_safety_data(payload), separators=(",", ":")).replace("</", "<\\/")
    return '''<div class="tools2">
  <div class="tool" id="glove-tool" aria-labelledby="gH">
    <div class="tool-top"><span id="gH">Find my glove</span><small>by ANSI/ISEA 105-2024 cut level</small></div>
    <div class="tool-body">
      <fieldset class="tq"><legend><span>1</span>What does the hand touch?</legend><div class="opts wide">%s</div></fieldset>
      <fieldset class="tq" id="gq2" hidden><legend><span>2</span>What kind of edge?</legend><div class="opts wide">%s</div></fieldset>
      <div class="tres" id="gres" aria-live="polite"><p>Pick the job. The result shows the level, why, and the gloves we list at it.</p></div>
    </div>
  </div>
  <div class="tool" id="kit-tool" aria-labelledby="kH">
    <div class="tool-top"><span id="kH">Find my first-aid kit</span><small>ANSI/ISEA Z308.1 Class A or B</small></div>
    <div class="tool-body">
      <fieldset class="tq"><legend><span>1</span>Where will it live?</legend><div class="opts wide">%s</div></fieldset>
      <fieldset class="tq"><legend><span>2</span>People usually in that area</legend><div class="opts row">%s</div></fieldset>
      <fieldset class="tq"><legend><span>3</span>Mounted how?</legend><div class="opts row">%s</div></fieldset>
      <div class="tq qty"><label for="kq4"><span>4</span>How many kits (one per building or area)?</label><input id="kq4" type="number" min="1" max="999" value="1" inputmode="numeric"></div>
      <div class="tres" id="kres" aria-live="polite"><p>Three picks. The result shows the class, the reasoning line by line, and the kits we list.</p></div>
    </div>
  </div>
</div>
<script type="application/json" id="safety-data">%s</script>''' % (g1, g2, k1, k2, k3, data)


def fam_home_safety(site, payload, guide_objs):
    f = site["fam"]
    tiles = "".join('<a class="jtile" href="catalog.html?cat=%s"><span class="pic">%s</span><span class="tx"><b>%s</b><span class="d">%s</span><span class="n">%d item types &rarr;</span></span></a>'
                    % (g["id"], G.draw(g["draw"]), g.get("job", g["name"]), g["blurb"], g["_n"]) for g in site["groups"])
    stds = "".join('<a href="%s"><b>%s</b><span>%s</span></a>' % (h, s, d) for s, d, h in STANDARDS)
    hz = "".join('<a class="hz" href="%s"><span class="pic">%s</span><b>%s</b></a>' % (h, G.draw(p), n) for n, h, p in HAZARDS)
    kits = []
    for name, blurb, rxs in STARTERS:
        its = [pick(payload, rx) for rx in rxs]
        lines = json.dumps([[it["i"], it["n"], it.get("p", "")] for it in its]).replace('"', "&quot;")
        kits.append('<div class="skit"><h3>%s</h3><p>%s</p><details class="skd" open><summary>What is in it</summary><ul>%s</ul></details><button class="btn" type="button" data-addset="%s">Add all %d lines</button></div>'
                    % (name, blurb, "".join("<li>%s</li>" % E(it["n"]) for it in its), lines, len(its)))
    doors = "".join('<a class="door" href="#quote" data-who="%s"><b>%s</b><span>%s</span></a>' % w for w in [
        ("School or university buyer", "Schools and campuses", "Science labs, shops, kitchens, custodial and grounds."),
        ("State or local buyer", "Cities, counties, parks", "Road and grounds crews, water and wastewater, public works."),
        ("Federal buyer", "Bases and federal offices", "Card buys under the micro-purchase limit, or a PO."),
        ("Facilities or custodial manager", "Building services", "Restock lists by building, quoted again on request.")])
    faq = "".join('<details><summary>%s</summary><p%s>%s</p></details>\n    ' % (q, ' data-f="%s"' % key if key else "", ans if ans else "Yes, up to your card's limit.") for q, key, ans in site["faq"])
    guides = "".join('<a class="short" href="%s"><span class="ic">%s</span><span><b>%s</b><span>%s</span></span></a>' % (g["file"], svg("doc"), g["title"], g["blurb"]) for g in guide_objs)
    body = fam_head(site, home=True) + '''
<main id="main">
<section class="fhero"><div class="wrap">
  <div>
    <span class="kicker">%s</span>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <div class="actions"><a class="btn" href="#glove-tool">Find my glove</a><a class="btn" href="#kit-tool">Find my first-aid kit</a><a class="btn ghost" href="#quote">Get a quote</a></div>
  </div>
  <div class="stdcard"><div class="stdtop">Shop by standard</div><div class="stds">%s</div></div>
</div></section>
%s

<section class="fsec" id="tools"><div class="wrap">
  <div class="fhd"><div><span class="kick">Glove and kit finders</span><h2>The right glove or kit in three picks</h2></div><p>Each answer says why, marks what is a rule of thumb, and names the edition of the standard. Add the lines, with quantities, straight to your quote list.</p></div>
  %s
</div></section>

<section class="fsec mist" id="hazards"><div class="wrap">
  <div class="fhd"><div><span class="kick">Shop by hazard or product</span><h2>Start from what could hurt someone</h2></div><p>Or open a product type below to compare class, rating, size and pack in a table.</p></div>
  <div class="hzs">%s</div>
  <h3 class="subh" id="categories">%d item types by product</h3>
  <div class="jtiles">%s</div>
</div></section>

<section class="fsec dark" id="starters"><div class="wrap">
  <div class="fhd"><div><span class="kick">Starter kits by job</span><h2>One click adds every line.</h2></div><p>Each line goes in at a quantity of one. Set counts and sizes in the quote list before you send it.</p></div>
  <div class="skits">%s</div>
</div></section>

<section class="fsec mist" id="public"><div class="wrap">
  <div class="fhd"><div><span class="kick">Who we supply</span><h2>Public workplaces, every kind</h2></div><p>Pick yours and the request form below opens with it filled in.</p></div>
  <div class="doors3">%s</div>
</div></section>

<section class="fsec" id="faq"><div class="wrap">
  <div class="fhd"><div><span class="kick">Guides and answers</span><h2>Plain words on the standards</h2></div><p>General guidance, not compliance advice. Your safety officer, insurer or the rule itself decides what your workplace needs.</p></div>
  <div class="shorts" id="guides" style="margin-bottom:22px">%s</div>
  <div class="ffaq">
    %s
  </div>
</div></section>

%s
</main>
''' % (f["kicker"], f["h1"], f["lede"], stds, fam_trust(site), safety_tools(payload), hz, payload["total"], tiles, "".join(kits), doors, guides, faq,
       fam_quote(site, items_ph="One per line: item, standard or class, size, quantity. For example: Class B kit, 2; cut A4 gloves size L, 12 pairs.")) + fam_foot(site)
    return body

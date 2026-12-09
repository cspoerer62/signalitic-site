"""Sector-site generator: one standalone store per buyer group, each meant for its own domain.

Run:   python sites.py            (writes sites/<slug>/, the sources)
Then:  python build.py sites      (inlines everything into sites-dist/<slug>/ and prerenders)

Each site is one config block in SITES below: name, tagline, palette, fonts, hero copy, which catalog
subcategories it shows (grouped into the tiles and catalog chips), and its featured guides.
Pieces are reused from gen_site.py (drawings, spec lists, liner table, catalog markup, quote form),
so the shop, facilities and sector sites stay in step.

Company facts (UEI, email, SAM status, card acceptance) come from config.js at page load, same as every other page.
Links are relative inside a site, so a site works at the root of any domain. Links to the other Signalitic sites
are absolute and come from gen_site.MAIN_URL and gen_site.SECTOR_LINKS (one place to change when domains are bought).
"""
import io, os, re, shutil
import gen_site as G

here = G.here
w = G.w

# ------------------------------------------------------------------ extra drawings (92 x 66 boxes, same style as gen_site.D)
G.D["vac"] = '<path d="M58 6l-10 6 8 28"/><rect x="26" y="38" width="42" height="16" rx="6"/><circle cx="34" cy="56" r="4"/><circle cx="60" cy="56" r="4"/><path d="M30 46h18"/>'
G.D["brush"] = '<path d="M46 4v32"/><ellipse cx="46" cy="42" rx="11" ry="7"/><path d="M36 42l-4 8M56 42l4 8M46 49v6"/><path d="M30 54h32l-3 8H33z"/>'
G.D["station"] = '<rect x="30" y="6" width="32" height="26" rx="5"/><path d="M46 14v8M42 18h8"/><path d="M40 32v22M52 32v22"/><path d="M28 58h36"/>'
G.D["sanitary"] = '<path d="M28 10h36l-3 38H31z"/><path d="M26 10h40"/><path d="M46 18v14"/><path d="M36 52h20l4 8H32z"/>'
G.D["soapdisp"] = '<rect x="26" y="6" width="40" height="46" rx="6"/><path d="M40 52v6h12v-6M46 14v14M38 22h16"/>'

# ------------------------------------------------------------------ sites
PAPER_ALL = {t[0]: t for t in G.PAPER_TOWELS + G.PAPER_TISSUE + G.PAPER_OTHER + G.PAPER_DISP}
GRP_LINER = ("liner", "Trash liners", "By can size and gallon, mil thickness, color and case count. Clear, black and colored.")
GRP_SOAP = ("soapdisp", "Soap and sanitizer dispensers", "Manual or touchless, refillable or cartridge. Tell us the cartridge or bottle size you use now.")
GRP_BIN = ("bin", "Restroom and waste receptacles", "Step-on, open-top, swing-top and recycling receptacles, sized to the space and to the liner.")

SITES = [
    dict(
        slug="paper-janitorial",
        name="Signalitic Paper & Janitorial Supply",          # working name: change here when the domain is chosen
        short="Paper & Janitorial Supply",
        sub="Towels, tissue, liners and cleaning supplies",
        domain="bulkpapersupply.com",                          # candidate; not bought yet
        light_hero=True,
        palette=dict(dark="#0b3a42", dark2="#0f5560", link="#0a7486", linkdeep="#065a69", tint="#e8f7f9", tint2="#cdeef3",
                     accent="#2b7a2f", accent2="#1f6a28", bright="#7ccf45", soft="#e9f6e6", em="#0a7486",
                     shadow="11,58,66", acc_rgb="43,122,47", link_rgb="10,116,134", topbar_text="#d3eef2"),
        fonts=("Figtree", "Figtree:wght@400;500;600;700;800", None),
        topline="Illinois small business. Quotes within one business day.",
        pill="For offices, schools, campuses and public buildings",
        h1="Paper and janitorial supplies, <em>quoted to fit what you already use</em>",
        lede="See the towel, tissue, liner and cleaner formats and sizes, add what you need to a quote list, and get a firm line-item quote within one business day. Delivered to your building.",
        title="Signalitic Paper & Janitorial Supply | Paper towels, tissue, liners and cleaning supplies",
        desc="Paper towels, toilet tissue, dispensers, trash liners by can size, cleaning chemicals, floor care, mops and hand soap. Search the catalog, build a quote list and get a firm quote in one business day.",
        bullets=[("clock", "Quote in one business day", "Firm prices by line, delivery included.", False),
                 ("card", "Purchase card friendly", "Pay by card on a secure invoice, up to your card's limit.", True),
                 ("paper", "Matched to your dispensers", "Tell us the make and model; we quote the right refill.", False),
                 ("truck", "Delivered to your building", "FOB Destination, tracked, with a packing list.", False)],
        groups=[
            dict(id="towels", name="Paper towels", draw="hardwound", subs=[("paper-towels", None)], blurb="Hardwound, multifold, C-fold and center-pull towels in the formats your dispensers take."),
            dict(id="tissue", name="Tissue and napkins", draw="tp", subs=[("toilet-tissue", None), ("facial-napkins", None)], blurb="Standard, jumbo and coreless bath tissue, facial tissue, napkins and seat covers."),
            dict(id="dispensers", name="Dispensers", draw="manual", subs=[("dispensers", None)], blurb="Wall-mount towel, tissue, seat-cover and soap dispensers, manual and touchless."),
            dict(id="liners", name="Trash liners", draw="liner", subs=[("trash-liners", None)], blurb="By can size, gallon, mil and color. See the can-size guide."),
            dict(id="chemicals", name="Cleaning chemicals", draw="spray", subs=[("chemicals", None)], blurb="Floor cleaners, disinfectants, degreasers and restroom cleaners. Safety Data Sheets with the quote."),
            dict(id="floor-care", name="Floor care", draw="vac", subs=[("floor-care", None)], blurb="Vacuums, floor pads, mats and caution signs."),
            dict(id="mops-tools", name="Mops and tools", draw="mop", subs=[("mops-brooms", None), ("cloths-sponges", None), ("carts-containers", None)], blurb="Mop heads, brooms, brushes, cloths, sponges, carts, buckets and cans."),
            dict(id="soap-sanitizer", name="Hand soap and sanitizer", draw="soap", subs=[("hygiene/soap-sanitizer", None)], blurb="Liquid and foam soap, sanitizer refills and wipes, matched to the dispenser."),
        ],
        formats=[PAPER_ALL["hardwound"], PAPER_ALL["multifold"], PAPER_ALL["cfold"], PAPER_ALL["tp"], PAPER_ALL["jrt"],
                 ("liner", "Trash liners", "Fit the can: gallon size, mil, color and case count."), PAPER_ALL["manual"], PAPER_ALL["touchless"]],
        formats_head=("Common formats at a glance", "Pick the shape that matches the dispenser or can you have. The catalog lists each one by size, ply, pack and color."),
        guides=["liners", "dispensers"],
        search_ph="Search: hardwound towel, jumbo tissue, 33 gallon liner, disinfectant...",
        checklist=G.PAPER_SPEC,
        checklist_head=("Spec checklist", "You do not need all of these. The dispenser make and model and the case size you use now cover most of it."),
        match_lede="Many dispensers only work with their own brand's refills. Tell us the make and model, or send a photo of the label inside the cover, and we quote the correct refill or a compatible one. Compatible items are always labeled as compatible, never passed off as the original brand.",
        faq=[("Can I pay with a purchase card?", "faqShopCards", None),
             ("How fast do I get a quote?", None, "Within one business day of a complete request."),
             ("Can you match the refills for my dispensers?", None, "Yes. Send the dispenser make and model, or a photo of the label inside it, and we quote the correct refill or a compatible one, labeled as compatible."),
             ("Do you install dispensers or do the cleaning?", None, "No. We supply products only, delivered to your building. We do not install equipment or provide cleaning services."),
             ("Are you the manufacturer?", None, "No. We are a reseller. Every quote names the manufacturer and the country of origin.")],
        sister="restroom-supply",
    ),
    dict(
        slug="restroom-supply",
        name="Signalitic Restroom Supply",
        short="Restroom Supply",
        sub="Dispensers, receptacles and restroom refills",
        domain="restroomsupplydirect.com",
        light_hero=False,
        palette=dict(dark="#2a1740", dark2="#43285f", link="#6a3fa8", linkdeep="#4f2d86", tint="#f4effb", tint2="#e5d9f6",
                     accent="#b02a5b", accent2="#962150", bright="#f08cb0", soft="#fbe8ef", em="#f4b6cf",
                     shadow="42,23,64", acc_rgb="176,42,91", link_rgb="106,63,168", topbar_text="#e6dcf5"),
        fonts=("DM Sans", "DM+Sans:wght@400;500;600;700;800", "Fraunces:opsz,wght@9..144,600;9..144,700"),
        topline="Illinois small business. Quotes within one business day.",
        pill="For facilities, schools, parks and public buildings",
        h1="Restroom dispensers, receptacles and refills, <em>sorted by what is on your wall</em>",
        lede="Towel, tissue, soap and seat-cover dispensers, waste and sanitary receptacles, liners and restroom accessories. Find the type, add it to a quote list, and get a firm line-item quote within one business day.",
        title="Signalitic Restroom Supply | Dispensers, receptacles, liners and restroom accessories",
        desc="Restroom towel, tissue, soap and seat-cover dispensers, waste and sanitary receptacles, liners, accessories and sanitizer stations. Search the catalog, build a quote list and get a firm quote in one business day.",
        bullets=[("clock", "Quote in one business day", "Firm prices by line, delivery included.", False),
                 ("card", "Purchase card friendly", "Pay by card on a secure invoice, up to your card's limit.", True),
                 ("paper", "Refills that fit", "Send the dispenser make and model; we quote the matching refill.", False),
                 ("truck", "Delivered to your building", "FOB Destination, tracked, with a packing list.", False)],
        groups=[
            dict(id="dispensers", name="Dispensers", draw="manual", subs=[("dispensers", None)], blurb="Towel, tissue, soap and seat-cover dispensers, wall-mount, manual and touchless."),
            dict(id="receptacles", name="Waste receptacles and cans", draw="bin", subs=[("restroom-receptacles", None), ("carts-containers", r"^(Trash can|Slim trash|Step-on|Desk-side)")], blurb="Step-on, open-top, swing-top, towel-waste and recycling receptacles."),
            dict(id="liners", name="Liners", draw="liner", subs=[("trash-liners", None)], blurb="By can size, gallon, mil and color. See the can-size guide."),
            dict(id="accessories", name="Restroom accessories", draw="brush", subs=[("restroom-accessories", None), ("mops-brooms", r"^Toilet bowl brush")], blurb="Toilet brushes, plungers, baby changing stations, air-freshener systems and urinal care."),
            dict(id="sanitizer", name="Sanitizer stations", draw="station", subs=[("sanitizer-stations", None), ("hygiene/soap-sanitizer", None)], blurb="Floor-standing and wall-mount stations, drip trays, soap and sanitizer refills."),
            dict(id="feminine", name="Feminine hygiene units", draw="sanitary", subs=[("feminine-hygiene", None)], blurb="Sanitary napkin receptacles, liners, bags and dispenser-ready product."),
            dict(id="refills", name="Towel, tissue and seat-cover refills", draw="cfold", subs=[("paper-towels", None), ("toilet-tissue", None), ("facial-napkins", None)], blurb="The rolls, folds and covers that load into the dispensers above."),
            dict(id="cleaners", name="Restroom cleaning", draw="spray", subs=[("chemicals", r"^(Restroom cleaner|Disinfect|Tub and tile|All-purpose|Air freshener|Drain opener|Glass cleaner|Liquid bleach)")], blurb="Restroom cleaner, disinfectants and all-purpose cleaners. Safety Data Sheets with the quote."),
        ],
        formats=[PAPER_ALL["manual"], PAPER_ALL["touchless"], PAPER_ALL["keylock"], GRP_SOAP, PAPER_ALL["seat"], GRP_BIN,
                 ("sanitary", "Sanitary napkin receptacles", "Foot-pedal and swing-lid units with liners or disposal bags."), ("station", "Sanitizer stations", "Floor-standing and wall-mount units with drip trays.")],
        formats_head=("Common types at a glance", "Pick the shape that matches the space. The catalog lists each one by size, material and pack."),
        guides=["restroom-checklist", "dispensers", "liners"],
        search_ph="Search: step-on receptacle, touchless towel dispenser, sanitary napkin, seat cover...",
        checklist=[("Dispenser make and model:", "or a photo of the label inside the cover."), ("What it holds:", "towel format, tissue roll, soap cartridge or seat covers."),
                   ("Operation:", "manual, touchless, or key-lock."), ("Mounting:", "surface wall-mount or recessed."), ("Material and finish:", "plastic or stainless steel, and the color."),
                   ("Receptacle size:", "gallons, and the shape of the opening."), ("Liner size:", "or the can size, and we pick the liner."), ("Quantity:", "per restroom, and how many restrooms.")],
        checklist_head=("What to send us", "A photo of what is on the wall is the fastest start. The make and model and the size of each receptacle cover most of it."),
        match_lede="Many dispensers only work with their own brand's refills. Tell us the make and model, or send a photo of the label inside the cover, and we quote the correct refill or a compatible one. Compatible items are always labeled as compatible, never passed off as the original brand.",
        faq=[("Can I pay with a purchase card?", "faqShopCards", None),
             ("How fast do I get a quote?", None, "Within one business day of a complete request."),
             ("Can you match refills to the dispensers I already have?", None, "Yes. Send the make and model, or a photo of the label inside the cover, and we quote the correct refill or a compatible one, labeled as compatible."),
             ("Do you install dispensers or receptacles?", None, "No. We supply products only, delivered to your building. We do not install equipment or provide cleaning services."),
             ("Are you the manufacturer?", None, "No. We are a reseller. Every quote names the manufacturer and the country of origin.")],
        sister="paper-janitorial",
    ),
]
BY_SLUG = {s["slug"]: s for s in SITES}


# ------------------------------------------------------------------ catalog payload for one site
def site_payload(site):
    full = G.catalog_data()
    sub_name = {}
    sub_icon = {}
    sub_cat = {}
    for c in full["cats"]:
        for s in c["subs"]:
            sub_name[s["id"]] = s["name"]
            sub_icon[s["id"]] = s["icon"]
            sub_cat[s["id"]] = c["id"]
    taken = set()
    cats, items = [], []
    for g in site["groups"]:
        picked = []
        for spec, rx in g["subs"]:
            cat, _, sid = spec.rpartition("/")
            for it in full["items"]:
                if it["s"] != sid or (cat and it["c"] != cat) or it["i"] in taken:
                    continue
                if rx and not re.search(rx, it["n"]):
                    continue
                picked.append(it)
                taken.add(it["i"])
        assert picked, "group %s of %s is empty" % (g["id"], site["slug"])
        subs, seen = [], set()
        for it in picked:
            if it["s"] not in seen:
                seen.add(it["s"])
                subs.append({"id": it["s"], "name": sub_name[it["s"]], "icon": sub_icon[it["s"]]})
        for it in picked:
            row = dict(it)
            row["c"] = g["id"]
            items.append(row)
        cats.append({"id": g["id"], "name": g["name"], "icon": picked[0]["ic"], "req": False, "subs": subs})
        g["_n"] = len(picked)
    return {"total": len(items), "site": site["name"], "cats": cats, "items": items}


# ------------------------------------------------------------------ chrome
def mark(p, size=None):
    return ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="%s"/><rect x="8" y="24" width="8" height="8" fill="%s"/>'
            '<path d="M8 17a15 15 0 0 1 15 15M8 9a23 23 0 0 1 23 23" fill="none" stroke="#fff" stroke-width="4"/></svg>') % (p["dark"], p["bright"])


def favicon(p):
    c = lambda h: h.replace("#", "%23")
    return ("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%%3E%%3Crect width='40' height='40' rx='9' fill='%s'/%%3E"
            "%%3Crect x='8' y='24' width='8' height='8' fill='%s'/%%3E%%3Cpath d='M8 17a15 15 0 0 1 15 15M8 9a23 23 0 0 1 23 23' fill='none' stroke='%%23fff' stroke-width='4'/%%3E%%3C/svg%%3E") % (c(p["dark"]), c(p["bright"]))


def fonts_link(site):
    fam, spec, extra = site["fonts"]
    q = "family=%s&family=IBM+Plex+Mono:wght@500;600" % spec.replace(" ", "+")
    if extra:
        q += "&family=" + extra.replace(" ", "+")
    return ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
            '<link href="https://fonts.googleapis.com/css2?%s&display=swap" rel="stylesheet">') % q


def sector_page(site, title, desc, body):
    p = site["palette"]
    return '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta name="theme-color" content="%s">
<script>document.documentElement.className = "js";</script>
<link rel="icon" href="%s">
%s
<link rel="stylesheet" href="site.css">
</head>
<body>
%s
</body>
</html>
''' % (title.replace("&", "&amp;"), desc.replace("&", "&amp;").replace('"', "&quot;"), p["dark"], favicon(p), fonts_link(site), body)


def esc(s):
    return s.replace("&", "&amp;")


def nav_links(site, home):
    pre = "" if home else "index.html"
    guide_anchor = pre + "#guides"
    items = [(pre + "#categories", "Shop by type"), ("catalog.html", "Catalog"), (guide_anchor, "Guides"),
             (pre + "#card", "Purchase card"), (pre + "#faq", "FAQ")]
    return "\n      ".join('<a href="%s"%s>%s</a>' % (h, ' data-f="cardOnly"' if "card" in h else "", t) for h, t in items)


def head(site, home=False):
    p = site["palette"]
    pre = "" if home else "index.html"
    return ('''<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>%s</span><span>A Signalitic Inc store &nbsp;&middot;&nbsp; <a href="%s">Federal contracting officers &rarr;</a></span></div></div>
<header class="head" id="head"><div class="wrap">
  <a class="logo" href="index.html" aria-label="%s home">%s<span><strong>%s</strong><small>%s</small></span></a>
  <nav class="nav" id="mainnav" aria-label="Main">
      %s
  </nav>
  <div class="head-actions"><a class="btn sm" href="%s#quote">Get a quote</a><button class="menu-btn" id="menuBtn" type="button" aria-expanded="false" aria-controls="mainnav">Menu</button></div>
</div></header>
''' % (site["topline"], G.MAIN_URL, esc(site["name"]), mark(p), esc(site["name"]), esc(site["sub"]), nav_links(site, home), pre)) + G.REG


def foot(site, scripts=True):
    other = BY_SLUG[site["sister"]]
    doors = ('<div class="doors"><b>Other Signalitic Inc sites</b><a href="%s">Federal contracting officers</a><a href="%sshop/">Office &amp; campus shop</a>'
             '<a href="%s">%s</a></div>') % (G.MAIN_URL, G.MAIN_URL, G.SECTOR_LINKS[other["slug"]], esc(other["name"]))
    return '''<footer><div class="wrap">
  <div class="cols">
    <div><div class="big">Signalitic Inc</div><p><strong>A Signalitic Inc store</strong><br>%s<br><span data-f="location">Illinois, USA</span></p></div>
    <div><h4>Shop</h4><a href="catalog.html">Catalog</a><a href="index.html#categories">Shop by type</a><a href="index.html#guides">Guides</a><a href="index.html#faq">FAQ</a></div>
    <div><h4>Contact</h4><a data-f="emailLink" href="mailto:signalitic@gmail.com">signalitic@gmail.com</a><a href="index.html#quote">Request a quote</a></div>
  </div>
  %s
  <div class="fine"><span data-f="cardOnly">%s. </span>&copy; <span id="yr">2026</span> Signalitic Inc. %s is operated by Signalitic Inc, an independent commercial supplier and reseller. This is not a government website, and Signalitic Inc is not affiliated with or endorsed by any government agency, university or manufacturer. Brand names belong to their owners. Last updated <span data-f="updated">December 9, 2026</span>.</div>
</div></footer>
<script src="config.js"></script>
<script src="app.js"></script>''' % (esc(site["name"]), doors, G.GPC, esc(site["name"]))


# ------------------------------------------------------------------ guides
def guide_liners(site):
    rows = "".join("<tr><td>%s</td><td>%s</td><td>%s</td></tr>" % r for r in G.LINERS)
    cat = "liners"
    return dict(
        file="liner-guide.html", title="Trash liners by can size", blurb="Typical liner sizes for common can sizes, and what else to send for the right fit.", draw="liner",
        cta=("Browse trash liners", "catalog.html?cat=%s" % cat),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Liner sizing guide</span><h2>Trash liners by can size</h2><p>Typical liner sizes for common can sizes. Confirm against your own cans; the exact fit depends on the can's shape.</p></div>
  <div class="card rv" style="overflow-x:auto"><table class="sizes"><thead><tr><th>Can size</th><th>Typical liner (inches)</th><th>Where it is used</th></tr></thead><tbody>%s</tbody></table></div>
  <p class="note rv"><strong>Also needed:</strong> mil thickness (1 to 2 mil is common), color (clear for recycling, black or colored for waste) and case count. Send your can list and we fill in the rest.</p>
</div></section>
<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">How to measure</span><h2>Three things that pick the right liner</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>Can size</h3><p>The gallon size on the can, or its width and height if it is not marked. A photo of the can works too.</p></div>
    <div class="card rv" style="--d:.06s"><h3>What goes in it</h3><p>Office paper needs a thinner liner than kitchen or restroom waste. Tell us what the can holds.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Color and pack</h3><p>Clear for recycling, black or colored for trash. Case counts run from a few hundred to a thousand or more.</p></div>
  </div>
</div></section>''')


def guide_dispensers(site):
    def grp(h, d, items):
        return G.grp(h, d, items)
    if site["slug"] == "paper-janitorial":
        groups = (grp("Paper towels", "Choose the format your dispenser takes.", G.PAPER_TOWELS) + grp("Toilet tissue", "From household-style rolls to high-capacity restroom rolls.", G.PAPER_TISSUE)
                  + grp("Dispensers", "We quote dispensers with the matching refills.", G.PAPER_DISP))
        title, blurb = "Paper towel, tissue and dispenser guide", "Every towel and tissue format, and the dispenser type each one fits."
    else:
        groups = (grp("Dispensers", "We quote dispensers with the matching refills.", G.PAPER_DISP + [GRP_SOAP, PAPER_ALL["seat"]])
                  + grp("Refills that load into them", "Choose the format your dispenser takes.", [PAPER_ALL[k] for k in ("hardwound", "hicap", "multifold", "cfold", "centerpull", "tp", "jrt", "coreless")]))
        title, blurb = "Restroom dispenser and refill guide", "Dispenser types by operation, and the towel and tissue formats that load into them."
    return dict(
        file="dispenser-guide.html", title=title, blurb=blurb, draw="manual", cta=("See dispensers in the catalog", "catalog.html?cat=dispensers"),
        body='''<section><div class="wrap">
  %s
</div></section>
<section id="match" class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Refills that fit</span><h2>We match refills to the dispenser already on your wall</h2><p>%s</p></div>
  <div class="cards">
    <div class="card rv">%s<h3>1. Send the dispenser</h3><p>Make and model, or a photo of the label. Count of dispensers per building if you know it.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>2. We pick the refill</h3><p>The right roll or fold, width and core, with the part number on the quote.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>3. Original or compatible, labeled</h3><p>If we offer a compatible refill, the quote says so and says what it is compatible with.</p></div>
  </div>
</div></section>
<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">%s</span><h2>%s</h2><p>%s</p></div>
  %s
</div></section>''' % (groups, site["match_lede"], G.tile("send"), G.tile("paper", "r"), G.tile("check"), "What to send us", site["checklist_head"][0],
                       site["checklist_head"][1], G.checks(site["checklist"])))


def guide_restroom_checklist(site):
    def block(title, items):
        return '<div class="card rv"><h3>%s</h3>%s</div>' % (title, "<ul>%s</ul>" % "".join("<li>%s</li>" % i for i in items))
    cards = "".join([
        block("The room", ["How many restrooms, and in which buildings.", "Stalls, urinals and sinks in each, so each fixture gets a dispenser or receptacle.", "Single-user rooms, family rooms and locker rooms listed on their own."]),
        block("Towels and tissue", ["Towel dispenser make and model, and the format it takes (roll, C-fold or multifold).", "Tissue dispenser type: standard, jumbo roll or coreless.", "Seat-cover dispensers, if the room has them."]),
        block("Soap and sanitizer", ["Soap dispenser type and the cartridge or bottle size you refill now.", "Wall-mount or floor-standing sanitizer stations, and where they sit."]),
        block("Waste", ["Each receptacle: gallons, shape, material, and step-on, open-top or swing-top.", "Towel-waste and recycling receptacles, if separate.", "Liner size for each, or the can size, and we pick the liner."]),
        block("Stall and sanitary", ["Sanitary napkin receptacles in stalls, and the liners or bags they use.", "Toilet brushes, plungers and hooks per stall.", "Baby changing stations, if any."]),
        block("Ordering", ["How often you restock, and who receives the delivery.", "Whether you want the same list quoted again next time.", "Your need-by date and delivery address."]),
    ])
    return dict(
        file="restroom-checklist.html", title="Restroom supply checklist", blurb="What to count and photograph before you ask for a quote, room by room.", draw="sanitary",
        cta=("Browse the catalog", "catalog.html"),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Before you order</span><h2>Count it, photograph it, send it</h2><p>You do not need every answer. A photo of each type of dispenser and receptacle, plus how many of each, is enough for a first quote.</p></div>
  <div class="cards">%s</div>
  <p class="note rv"><strong>One more thing:</strong> if your building has a standard fixture package from a facilities office or a required contract source, use it for those items. We are here for the rest.</p>
</div></section>''' % cards)


GUIDES = {"liners": guide_liners, "dispensers": guide_dispensers, "restroom-checklist": guide_restroom_checklist}


def guide_page(site, g):
    body = head(site) + '''
<main id="main">
<section class="phero"><div class="wrap">
  <div class="crumbs"><a href="index.html">Home</a> / Guides / %s</div>
  <h1>%s</h1><p>%s</p>
  <div class="actions"><a class="btn" href="%s">%s</a><a class="btn line light" href="index.html#quote">Get a quote</a></div>
</div></section>
%s
<section><div class="wrap"><div class="cta rv"><div><h2>Send the list</h2><p>A firm quote comes back within one business day, with recycled content and country of origin on each line.</p></div><a class="btn" href="index.html#quote">Request a quote &rarr;</a></div></div></section>
</main>
''' % (g["title"], g["title"], g["blurb"], g["cta"][1], g["cta"][0], g["body"]) + foot(site)
    return sector_page(site, "%s | %s" % (g["title"], site["name"]), g["blurb"], body)


# ------------------------------------------------------------------ home page
def home_page(site, payload):
    gt = ""
    for g in site["groups"]:
        gt += ('<a class="gtile rv" href="catalog.html?cat=%s"><span class="draw">%s</span><b>%s</b><span class="d">%s</span><span class="more">%d item types &rarr;</span></a>\n    '
               % (g["id"], G.draw(g["draw"]), g["name"], g["blurb"], g["_n"]))
    fmts = "".join(G.tcard(*f) for f in site["formats"])
    guides = ""
    guide_objs = []
    for gid in site["guides"]:
        g = GUIDES[gid](site)
        guide_objs.append(g)
        guides += ('<a class="gtile rv" href="%s"><span class="draw">%s</span><b>%s</b><span class="d">%s</span><span class="more">Read the guide &rarr;</span></a>\n    ' % (g["file"], G.draw(g["draw"]), g["title"], g["blurb"]))
    bullets = "".join('<li%s>%s<span><b>%s</b>%s</span></li>' % (' data-f="cardOnly"' if card else "", G.ic(ic), t, d) for ic, t, d, card in site["bullets"])
    faq = ""
    for q, key, ans in site["faq"]:
        faq += '<details><summary>%s</summary><p%s>%s</p></details>\n    ' % (q, ' data-f="%s"' % key if key else "", ans if ans else "Yes, up to your card's limit.")
    total, ngroups = payload["total"], len(site["groups"])
    body = head(site, home=True) + '''
<main id="main">
<section class="hero"><div class="wrap">
  <div>
    <span class="pill">%s</span>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <div class="actions"><a class="btn" href="catalog.html">Browse the catalog</a><a class="btn line light" href="#quote">Get a quote</a><a class="btn line light" href="#match">Match my dispenser</a></div>
  </div>
  <aside class="hero-card" aria-label="Why order here"><h2>Easy to order, easy to pay</h2>
    <ul>%s</ul></aside>
</div></section>

<section id="categories"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Shop by type</span><h2>What do you need to restock?</h2><p>%d item types in %d groups. Open a group to see sizes, packs and specs, then add what you need to a quote list.</p></div>
  <div class="gtiles">
    %s
  </div>
  <p class="note rv"><strong>Not seeing your item?</strong> We quote almost anything in these lines. <a href="catalog.html">Open the catalog</a> and add a custom line, or use the quote form below.</p>
</div></section>

<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">See it first</span><h2>%s</h2><p>%s</p></div>
  <div class="types">%s</div>
</div></section>

<section id="match"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Refills that fit</span><h2>We match refills to the dispenser already on your wall</h2><p>%s</p></div>
  <div class="cards">
    <div class="card rv">%s<h3>1. Send the dispenser</h3><p>Make and model, or a photo of the label. Count of dispensers per building if you know it.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>2. We pick the refill</h3><p>The right roll or fold, width and core, with the part number on the quote.</p></div>
    <div class="card rv" style="--d:.12s">%s<h3>3. Original or compatible, labeled</h3><p>If we offer a compatible refill, the quote says so and says what it is compatible with.</p></div>
  </div>
</div></section>

<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">%s</span><h2>%s</h2><p>%s</p></div>
  %s
</div></section>

<section id="guides"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Guides</span><h2>Short guides that save a wrong order</h2></div>
  <div class="gtiles">
    %s
  </div>
</div></section>

<section id="card" class="tint" data-f="cardOnly"><div class="wrap">
  <div class="band rv">
    <div><span class="kick" style="color:#fff;opacity:.85">Purchase cards</span><h2>Put it on the card</h2><p>%s. Send the items and the ship-to, we quote back in one business day, and you pay on a secure online invoice. Check your own card's per-purchase limit before ordering. Larger orders go by purchase order.</p></div>
    <ol><li>Build a quote list<small>Add items from the catalog, or send a photo or a list.</small></li><li>Get the quote<small>Firm prices, manufacturer and country of origin on each line.</small></li><li>Pay the invoice by card<small>Items ship to your building with tracking.</small></li></ol>
  </div>
</div></section>

<section id="how"><div class="wrap">
  <div class="sec-head rv"><span class="kick">How ordering works</span><h2>Three steps, no account to set up</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>Build a quote list</h3><p>Search the catalog, add items and quantities, or use the form below. Include a ship-to address and when you need it.</p></div>
    <div class="card rv" style="--d:.06s"><h3>Review a firm quote</h3><p>Each line shows the manufacturer, part number, country of origin, price and the date the quote is good through.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Approve and receive</h3><p data-f="awardStep">Purchase order or purchase card. Items ship to your building with tracking.</p></div>
  </div>
  <p class="note rv">If your office has a required contract or preferred vendor for an item, use that for it. We are here for everything else, and for the items that are hard to find.</p>
</div></section>

<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Buying notes</span><h2>Recycled content and AbilityOne</h2></div>
  <div class="cards two">
    <div class="card rv">%s<h3>Recycled content</h3><p>Federal buyers must buy recycled-content paper under the EPA Comprehensive Procurement Guideline. We state recycled content on every line of the quote.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>AbilityOne</h3><p>If an item is on the AbilityOne Procurement List, federal rules (FAR Subpart 8.7) make that source required for federal buyers. For federal orders we check the list, tell you when it applies, and do not quote a substitute for a required item.</p></div>
  </div>
</div></section>

<section id="faq"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Questions</span><h2>Quick answers</h2></div>
  <div class="faq rv">
    %s
  </div>
</div></section>

%s
</main>
''' % (site["pill"], site["h1"], site["lede"], bullets, total, ngroups, gt, site["formats_head"][0], site["formats_head"][1], fmts,
       site["match_lede"], G.tile("send"), G.tile("paper", "r"), G.tile("check"), "What to send us", site["checklist_head"][0], site["checklist_head"][1], G.checks(site["checklist"]),
       guides, G.GPC, G.tile("globe"), G.tile("shield", "r"), faq,
       G.quote_section(lede="Tell us what you need and where it goes, or build a list in the catalog. We send a firm line-item quote, with manufacturer and country of origin on each line.")) + foot(site)
    return sector_page(site, site["title"], site["desc"], body), guide_objs


def catalog_page(site, payload):
    body = head(site) + G.catalog_inner(
        payload, '<a href="index.html">Home</a> / Catalog', "Browse the catalog",
        "%d item types in %d groups. Search, narrow by group, add what you need to a quote list, and send it. We reply with a firm line-item quote within one business day." % (payload["total"], len(payload["cats"])),
        site["search_ph"],
        '<strong>Not seeing your item?</strong> We quote almost anything in these lines; add a free-text line. Open your quote list and use "Add a custom line".',
        "Item types are listed by what a buyer specifies. We are a reseller; every quote names the manufacturer and country of origin line by line. No prices are shown here; the quote has them.") \
        + foot(site) + '\n<script src="catalog.js"></script>'
    return sector_page(site, "Catalog | " + site["name"], "Search %d item types: %s. Build a quote list and send it for a firm line-item quote." % (payload["total"], ", ".join(g["name"].lower() for g in site["groups"][:5])), body)


# ------------------------------------------------------------------ css
SECTOR_CSS = '''
/* sector sites: group tiles, liner table, shared bits */
.gtiles { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 16px; }
.gtile { display: flex; flex-direction: column; gap: 8px; background: #fff; border: 1px solid var(--line); border-radius: 18px; padding: 16px; text-decoration: none; color: var(--ink); box-shadow: var(--shadow); transition: transform .15s, border-color .15s; min-width: 0; }
.gtile:hover { transform: translateY(-3px); border-color: var(--blue); }
.gtile .draw { height: 92px; border-radius: 12px; background: var(--sky); display: grid; place-items: center; color: var(--blue); }
.gtile:nth-child(even) .draw { background: var(--red-soft); color: var(--red); }
.gtile .draw svg { width: 100px; height: 72px; }
.gtile b { font-size: 18px; line-height: 1.2; }
.gtile .d { color: var(--muted); font-size: 14.5px; line-height: 1.45; }
.gtile .more { margin-top: auto; padding-top: 4px; font-weight: 700; color: var(--blue-deep); font-size: 14.5px; }
.cards.two { grid-template-columns: repeat(2, 1fr); }
table.sizes { width: 100%; min-width: 520px; border-collapse: collapse; font-size: 16px; }
table.sizes th { text-align: left; background: var(--navy); color: #fff; padding: 12px 14px; font-weight: 700; }
table.sizes th:first-child { border-radius: 8px 0 0 0; }
table.sizes th:last-child { border-radius: 0 8px 0 0; }
table.sizes td { padding: 12px 14px; border-top: 1px solid var(--line); }
table.sizes td:first-child { font-weight: 800; font-family: var(--mono); }
.footer-note { color: var(--muted); }
@media (max-width: 1000px) { .gtiles { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
@media (max-width: 560px) { .gtiles { grid-template-columns: minmax(0, 1fr); } .gtile .draw { height: 80px; } }
'''


def theme_css(site):
    p = site["palette"]
    fam, _, extra = site["fonts"]
    font = '"%s", "Segoe UI", system-ui, sans-serif' % fam
    css = '''
/* theme: %(name)s */
:root {
  --navy: %(dark)s; --navy-2: %(dark2)s; --blue: %(link)s; --blue-deep: %(linkdeep)s; --sky: %(tint)s; --sky-2: %(tint2)s;
  --red: %(accent)s; --red-bright: %(bright)s; --red-soft: %(soft)s; --accent: %(accent)s;
  --font: %(font)s; --shadow: 0 6px 22px rgba(%(shadow)s, 0.09);
}
.topbar { color: %(topbar_text)s; }
.btn { box-shadow: 0 4px 14px rgba(%(acc_rgb)s, 0.28); }
.btn:hover { box-shadow: 0 8px 20px rgba(%(acc_rgb)s, 0.32); }
.btn.blue { box-shadow: 0 4px 14px rgba(%(link_rgb)s, 0.3); }
.band { box-shadow: 0 18px 44px rgba(%(link_rgb)s, 0.3); }
.steps3 .card::before { box-shadow: 0 4px 12px rgba(%(acc_rgb)s, 0.35); }
.cta { background: linear-gradient(135deg, %(accent)s, %(accent2)s); box-shadow: 0 16px 40px rgba(%(acc_rgb)s, 0.28); }
.hero h1 em { color: %(em)s; }
.cat-search input:focus-visible { outline-color: %(bright)s; }
.qp-x:focus-visible { outline-color: %(bright)s; }
.cc-badge.sds { color: %(linkdeep)s; }
.band p, .band li small { color: #fff; }
''' % dict(p, name=site["name"], font=font)
    if extra:
        css += '\nh1, h2 { font-family: "%s", Georgia, serif; font-weight: 700; letter-spacing: -0.01em; }\n' % extra.split(":")[0]
    if site["light_hero"]:
        css += '''
/* bright variant: light hero and page headers */
.topbar { background: %(tint)s; }
.topbar a { color: %(linkdeep)s; }
.hero { background: radial-gradient(700px 380px at 90%% -10%%, %(tint2)s 0%%, rgba(205, 238, 243, 0) 65%%), linear-gradient(180deg, %(tint)s 0%%, #fff 100%%); color: var(--ink); }
.hero::after { opacity: 0.22; }
.hero .pill { color: %(linkdeep)s; background: #fff; border-color: %(tint2)s; }
.hero h1 { color: var(--navy); }
.hero .lede { color: var(--muted); }
.btn.line.light { color: var(--navy); border-color: var(--navy); }
.hero-card { border: 1px solid var(--line); box-shadow: var(--shadow); }
.phero { background: linear-gradient(180deg, %(tint)s 0%%, #fff 100%%); color: var(--ink); border-bottom: 1px solid var(--line); }
.phero::after { opacity: 0.16; }
.phero p { color: var(--muted); }
.crumbs { color: var(--faint); }
.crumbs a { color: %(linkdeep)s; }
.cat-search input { border-color: %(tint2)s; box-shadow: var(--shadow); }
.cat-search input:focus-visible { outline-color: %(link)s; }
.regstrip { background: #fff; }
''' % p
    return css


def site_css(site):
    rd = lambda n: io.open(os.path.join(here, n), encoding="utf-8").read()
    return rd("shop/shop.css") + "\n" + rd("shop/catalog.css") + "\n" + SECTOR_CSS + theme_css(site)


# ------------------------------------------------------------------ main
def generate(site):
    d = "sites/%s/" % site["slug"]
    payload = site_payload(site)
    home, guide_objs = home_page(site, payload)
    w(d + "index.html", home)
    w(d + "catalog.html", catalog_page(site, payload))
    for g in guide_objs:
        w(d + g["file"], guide_page(site, g))
    w(d + "site.css", site_css(site))
    for f in ("config.js", "app.js"):
        shutil.copyfile(os.path.join(here, f), os.path.join(here, d, f))
    shutil.copyfile(os.path.join(here, "shop", "catalog.js"), os.path.join(here, d, "catalog.js"))
    w(d + "CNAME.example", "%s\n" % site["domain"])
    print("   %s: %d items in %d groups" % (site["slug"], payload["total"], len(payload["cats"])))


if __name__ == "__main__":
    for s in SITES:
        generate(s)

"""Sector-site generator: one standalone store per buyer group, each meant for its own domain.

Run:   python sites.py            (writes sites/<slug>/, the sources)
Then:  python build.py sites      (inlines everything into sites-dist/<slug>/ and prerenders)

Each site is one config block in SITES below: name, tagline, palette, fonts, hero copy, which catalog
subcategories it shows (grouped into the tiles and catalog chips), and its featured guides.
Pieces are reused from gen_site.py (drawings, spec lists, liner table, catalog markup, quote form),
so the shop, facilities and sector sites stay in step.

Company facts (UEI, email, SAM status, card acceptance) come from config.js at page load, same as every other page.
Links are relative inside a site, so a site works at the root of any domain. Links to the other Signalitic sites
are absolute and come from domains.py, the one list of domains (edit it, then rerun gen_site.py and sites.py).
"""
import io, os, re, shutil
import gen_site as G
import domains as DOM
import family as F
import r7

here = G.here
w = G.w

# ------------------------------------------------------------------ extra drawings (92 x 66 boxes, same style as gen_site.D)
G.D["vac"] = '<path d="M58 6l-10 6 8 28"/><rect x="26" y="38" width="42" height="16" rx="6"/><circle cx="34" cy="56" r="4"/><circle cx="60" cy="56" r="4"/><path d="M30 46h18"/>'
G.D["brush"] = '<path d="M46 4v32"/><ellipse cx="46" cy="42" rx="11" ry="7"/><path d="M36 42l-4 8M56 42l4 8M46 49v6"/><path d="M30 54h32l-3 8H33z"/>'
G.D["station"] = '<rect x="30" y="6" width="32" height="26" rx="5"/><path d="M46 14v8M42 18h8"/><path d="M40 32v22M52 32v22"/><path d="M28 58h36"/>'
G.D["sanitary"] = '<path d="M28 10h36l-3 38H31z"/><path d="M26 10h40"/><path d="M46 18v14"/><path d="M36 52h20l4 8H32z"/>'
G.D["soapdisp"] = '<rect x="26" y="6" width="40" height="46" rx="6"/><path d="M40 52v6h12v-6M46 14v14M38 22h16"/>'

G.D["warnsign"] = '<path d="M46 6l30 50H16z"/><path d="M46 24v16M46 47v3"/>'
G.D["floorstripe"] = '<path d="M6 54h80"/><path d="M12 54l16-30h10L22 54zM38 54l16-30h10L48 54zM64 54l16-30"/>'
G.D["spill"] = '<path d="M26 20h40l-4 38H30z"/><path d="M24 20h44"/><path d="M46 28c-6 8-6 12 0 12s6-4 0-12z"/>'
G.D["eyewash"] = '<rect x="20" y="42" width="52" height="14" rx="4"/><path d="M34 42V30c0-6 7-6 7 0M58 42V30c0-6-7-6-7 0"/><path d="M34 22l-4-6M46 20v-8M58 22l4-6"/>'
G.D["extinguisher"] = '<rect x="32" y="22" width="26" height="38" rx="8"/><path d="M40 22v-8h12v8M52 14h14l4 6M45 32v16"/>'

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
        light_hero=True,
        fam=dict(brand="#0A7F4F", deep="#065C39", bright="#3DDC84", tint="#E3F8EC", aqua="#00C2D1", action="#FFC400", action_ink="#0B1220",
                 display="Outfit", fonts="Outfit:wght@600;700;800", tile2="#DDF6F8", tile3="#FFF4CC", tile4="#E8F0FF",
                 hero_bg="radial-gradient(720px 420px at 100% 0%, rgba(61,220,132,.30), transparent 62%), radial-gradient(520px 360px at 0% 110%, rgba(0,194,209,.22), transparent 60%), linear-gradient(135deg,#065C39 0%,#0A7F4F 100%)",
                 wordmark="Signalitic Paper & Janitorial", tagline="Towels, tissue, liners, cleaning",
                 search_ph="Search: hardwound towel, JRT tissue, 33 gal liner...",
                 nav=lambda pre: [(pre + "#finder", "Dispenser finder", True), ("catalog.html", "Catalog", False), (pre + "#public", "Public buyers", False),
                                  (pre + "#guides", "Guides", False), (pre + "#quote", "Quick order", False)],
                 kicker="Paper and janitorial supply for public buildings",
                 h1="The right refill for the dispenser <mark>already on your wall.</mark>",
                 lede="Towels, tissue, liners, cleaners and soap for schools, offices and agencies. Match your dispenser in three picks, build one quote list, and get a straight answer in one business day.",
                 css=""),
        palette=dict(dark="#0b3a42", dark2="#0f5560", link="#0a7486", linkdeep="#065a69", tint="#e8f7f9", tint2="#cdeef3",
                     accent="#2b7a2f", accent2="#1f6a28", bright="#7ccf45", soft="#e9f6e6", em="#0a7486",
                     shadow="11,58,66", acc_rgb="43,122,47", link_rgb="10,116,134", topbar_text="#d3eef2"),
        fonts=("Figtree", "Figtree:wght@400;500;600;700;800", None),
        topline="Illinois company in Mahomet. A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.",
        pill="For offices, schools, campuses and public buildings",
        h1="Paper and janitorial supplies, <em>quoted to fit what you already use</em>",
        lede="See the towel, tissue, liner and cleaner formats and sizes, add what you need to a quote list, and get a straight answer in one business day.",
        title="Signalitic Paper & Janitorial Supply | Paper towels, tissue, liners and cleaning supplies",
        desc="Paper towels, toilet tissue, dispensers, trash liners by can size, cleaning chemicals, floor care, mops and hand soap. Search the catalog, build a quote list and get a straight answer in one business day.",
        bullets=[("clock", "A straight answer in one business day", "Firm prices by line, freight shown on every quote.", False),
                 ("card", "Purchase card friendly", "Pay by card on a secure invoice, up to your card's limit.", True),
                 ("paper", "Matched to your dispensers", "Tell us the make and model; we quote the right refill.", False),
                 ("truck", "FOB destination", "Tracking when the carrier issues it.", False)],
        groups=[
            dict(id="towels", job="Hand drying", name="Paper towels", draw="hardwound", subs=[("paper-towels", None)], blurb="Hardwound, multifold, C-fold and center-pull towels in the formats your dispensers take."),
            dict(id="tissue", job="Toilet tissue and napkins", name="Tissue and napkins", draw="tp", subs=[("toilet-tissue", None), ("facial-napkins", None)], blurb="Standard, jumbo and coreless bath tissue, facial tissue, napkins and seat covers."),
            dict(id="dispensers", job="Dispensers", name="Dispensers", draw="manual", subs=[("dispensers", None)], blurb="Wall-mount towel, tissue, seat-cover and soap dispensers, manual and touchless."),
            dict(id="liners", job="Trash liners", name="Trash liners", draw="liner", subs=[("trash-liners", None)], blurb="By can size, gallon, mil and color. See the can-size guide."),
            dict(id="chemicals", job="Cleaning chemicals", name="Cleaning chemicals", draw="spray", subs=[("chemicals", None)], blurb="Floor cleaners, disinfectants, degreasers and restroom cleaners. Safety Data Sheets with the quote."),
            dict(id="floor-care", job="Floor care", name="Floor care", draw="vac", subs=[("floor-care", None)], blurb="Vacuums, floor pads, mats and caution signs."),
            dict(id="mops-tools", job="Mops and tools", name="Mops and tools", draw="mop", subs=[("mops-brooms", None), ("cloths-sponges", None), ("carts-containers", None)], blurb="Mop heads, brooms, brushes, cloths, sponges, carts, buckets and cans."),
            dict(id="soap-sanitizer", job="Soap and sanitizer", name="Hand soap and sanitizer", draw="soap", subs=[("hygiene/soap-sanitizer", None)], blurb="Liquid and foam soap, sanitizer refills and wipes, matched to the dispenser."),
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
             ("How fast do I get a quote?", None, "A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest."),
             ("Can you match the refills for my dispensers?", None, "Yes. Send the dispenser make and model, or a photo of the label inside it, and we quote the correct refill or a compatible one, labeled as compatible."),
             ("Do you install dispensers or do the cleaning?", None, "No. We supply products only, delivered to your building. We do not install equipment or provide cleaning services."),
             ("Are you the manufacturer?", None, "No. We are a reseller. Every quote names the manufacturer and the country of origin.")],
    ),
    dict(
        slug="restroom-supply",
        name="Signalitic Restroom Supply",
        short="Restroom Supply",
        sub="Dispensers, receptacles and restroom refills",
        light_hero=False,
        fam=dict(brand="#0B5FD8", deep="#0A2540", bright="#00B8D9", tint="#EAF8FC", aqua="#007C9E", action="#0B5FD8", action_ink="#FFFFFF",
                 display="Bricolage Grotesque", fonts="Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700;12..96,800", tile2="#DDF7EE", tile3="#FFF1DC", tile4="#E8EEFF",
                 hero_bg="radial-gradient(760px 460px at 105% -10%, rgba(0,184,217,.38), transparent 60%), radial-gradient(560px 380px at -10% 120%, rgba(11,95,216,.45), transparent 60%), linear-gradient(160deg,#0A2540 0%,#0D3466 100%)",
                 wordmark="Signalitic Restroom Supply", tagline="Fixtures, dispensers and refills",
                 search_ph="Search: grab bar, hand dryer, seat covers...", home="restroom",
                 nav=lambda pre: [(pre + "#rooms", "Shop by room", False), ("catalog.html", "Catalog", False), ("ada-mounting-heights.html", "ADA heights", True),
                                  (pre + "#finder-sec", "Match a refill", False), (pre + "#quote", "Quick order", False)],
                 kicker="Restroom supply for schools, cities and agencies",
                 h1="Find it, check it fits, <mark>quote it in one day.</mark>",
                 lede="Dispensers, grab bars, hand dryers, mirrors, signs and the refills that load them. Build one quote list for the whole room and get a straight answer in one business day.",
                 css=".btn.ghost{border-color:rgba(255,255,255,.55)}"),
        guide_cta="You get a straight answer in one business day, with the maker, part number and the maker's stated dimensions on each line.",
        palette=dict(dark="#2a1740", dark2="#43285f", link="#6a3fa8", linkdeep="#4f2d86", tint="#f4effb", tint2="#e5d9f6",
                     accent="#b02a5b", accent2="#962150", bright="#f08cb0", soft="#fbe8ef", em="#f4b6cf",
                     shadow="42,23,64", acc_rgb="176,42,91", link_rgb="106,63,168", topbar_text="#e6dcf5"),
        fonts=("DM Sans", "DM+Sans:wght@400;500;600;700;800", "Fraunces:opsz,wght@9..144,600;9..144,700"),
        topline="Illinois company in Mahomet. A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.",
        pill="For facilities, schools, parks and public buildings",
        h1="Restroom dispensers, receptacles and refills, <em>sorted by what is on your wall</em>",
        lede="Towel, tissue, soap and seat-cover dispensers, waste and sanitary receptacles, liners and restroom accessories. Find the type, add it to a quote list, and get a straight answer in one business day.",
        title="Signalitic Restroom Supply | Dispensers, grab bars, hand dryers and restroom refills",
        desc="Restroom dispensers, grab bars, hand dryers, mirrors, partition hardware, restroom signs, receptacles and refills, with an ADA mounting-height cheat sheet. Build a quote list and get a straight answer in one business day.",
        bullets=[("clock", "A straight answer in one business day", "Firm prices by line, freight shown on every quote.", False),
                 ("card", "Purchase card friendly", "Pay by card on a secure invoice, up to your card's limit.", True),
                 ("paper", "Refills that fit", "Send the dispenser make and model; we quote the matching refill.", False),
                 ("truck", "FOB destination", "Tracking when the carrier issues it.", False)],
        groups=[
            dict(id="dispensers", job="Dispensers", name="Dispensers", draw="manual", subs=[("dispensers", None)], blurb="Towel, tissue, soap and seat-cover dispensers, manual and touchless."),
            dict(id="hand-dryers", job="Hand dryers", name="Hand dryers", draw="dryer", subs=[("hand-dryers", None)], blurb="High-speed, standard and low-profile dryers by voltage and finish."),
            dict(id="grab-bars", job="Grab bars", name="Grab bars", draw="grabbar", subs=[("grab-bars", None)], blurb="By length, diameter, finish and shape, with the maker's dimensions on the quote."),
            dict(id="mirrors", job="Mirrors and partition hardware", name="Mirrors and hardware", draw="mirror", subs=[("mirrors-hardware", None)], blurb="Framed and tilt mirrors, shelves, hooks, stall latches and hinges."),
            dict(id="receptacles", job="Waste receptacles", name="Waste receptacles", draw="bin", subs=[("restroom-receptacles", None), ("carts-containers", r"^(Trash can|Slim trash|Step-on|Desk-side)")], blurb="Step-on, open-top, swing-top, towel-waste and recycling."),
            dict(id="signs", job="Restroom signs", name="Restroom signs", draw="rsign", subs=[("restroom-signs", None)], blurb="Raised characters and Grade 2 braille: men, women, all-gender, family."),
            dict(id="accessories", job="Baby changing and accessories", name="Accessories", draw="brush", subs=[("restroom-accessories", None), ("mops-brooms", r"^Toilet bowl brush")], blurb="Baby changing stations, brushes, plungers, urinal care, odor control."),
            dict(id="feminine", job="Feminine hygiene units", name="Feminine hygiene", draw="sanitary", subs=[("feminine-hygiene", None)], blurb="Sanitary napkin receptacles, liners, bags and product."),
            dict(id="sanitizer", job="Soap and sanitizer", name="Soap and sanitizer", draw="station", subs=[("sanitizer-stations", None), ("hygiene/soap-sanitizer", None)], blurb="Stations, drip trays, soap and sanitizer refills."),
            dict(id="refills", job="Towel, tissue and seat covers", name="Towel and tissue refills", draw="cfold", subs=[("paper-towels", None), ("toilet-tissue", None), ("facial-napkins", None)], blurb="The rolls, folds and covers that load the dispensers."),
            dict(id="liners", job="Liners", name="Liners", draw="liner", subs=[("trash-liners", None)], blurb="By can size, gallon, mil and color."),
            dict(id="cleaners", job="Restroom cleaning", name="Restroom cleaning", draw="spray", subs=[("chemicals", r"^(Restroom cleaner|Disinfect|Tub and tile|All-purpose|Air freshener|Drain opener|Glass cleaner|Liquid bleach)")], blurb="Restroom cleaner and disinfectants, Safety Data Sheets with the quote."),
        ],
        formats=[PAPER_ALL["manual"], PAPER_ALL["touchless"], PAPER_ALL["keylock"], GRP_SOAP, PAPER_ALL["seat"], GRP_BIN,
                 ("sanitary", "Sanitary napkin receptacles", "Foot-pedal and swing-lid units with liners or disposal bags."), ("station", "Sanitizer stations", "Floor-standing and wall-mount units with drip trays.")],
        formats_head=("Common types at a glance", "Pick the shape that matches the space. The catalog lists each one by size, material and pack."),
        guides=["ada", "restroom-checklist", "dispensers", "liners"],
        search_ph="Search: step-on receptacle, touchless towel dispenser, sanitary napkin, seat cover...",
        checklist=[("Dispenser make and model:", "or a photo of the label inside the cover."), ("What it holds:", "towel format, tissue roll, soap cartridge or seat covers."),
                   ("Operation:", "manual, touchless, or key-lock."), ("Mounting:", "surface wall-mount or recessed."), ("Material and finish:", "plastic or stainless steel, and the color."),
                   ("Receptacle size:", "gallons, and the shape of the opening."), ("Liner size:", "or the can size, and we pick the liner."), ("Quantity:", "per restroom, and how many restrooms.")],
        checklist_head=("What to send us", "A photo of what is on the wall is the fastest start. The make and model and the size of each receptacle cover most of it."),
        match_lede="Many dispensers only work with their own brand's refills. Tell us the make and model, or send a photo of the label inside the cover, and we quote the correct refill or a compatible one. Compatible items are always labeled as compatible, never passed off as the original brand.",
        faq=[("Can I pay with a purchase card?", "faqShopCards", None),
             ("How fast do I get a quote?", None, "A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest."),
             ("Can you match refills to the dispensers I already have?", None, "Yes. Send the make and model, or a photo of the label inside the cover, and we quote the correct refill or a compatible one, labeled as compatible."),
             ("Do you install dispensers or receptacles?", None, "No. We supply products only, delivered to your building. We do not install equipment or provide cleaning services."),
             ("Are you the manufacturer?", None, "No. We are a reseller. Every quote names the manufacturer and the country of origin.")],
    ),
]
# SAFETY is defined below (it is long); every site takes its domain from domains.py
BY_SLUG = {}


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
def mark(p, site=None):
    if site and site.get("fam"):
        p = dict(p, dark=site["fam"]["deep"], bright=site["fam"]["bright"])
    if site and site.get("shape") == "triangle":
        return ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="%s"/><path d="M20 6L35 33H5z" fill="%s"/>'
                '<rect x="18" y="15" width="4" height="10" fill="%s"/><rect x="18" y="27" width="4" height="4" fill="%s"/></svg>') % (p["dark"], p["bright"], p["dark"], p["dark"])
    return ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect width="40" height="40" fill="%s"/><g transform="scale(.4)"><path d="M50 40 L80 52 L50 64 L20 52Z" fill="#F07A3C"/><path d="M20 52 L50 64 L50 90 L20 78Z" fill="#D9531B"/><path d="M50 64 L80 52 L80 78 L50 90Z" fill="#A83C0E"/><g transform="matrix(1,0.4,0,1,20,52)"><rect x="4" y="3" width="22" height="20" rx="2" fill="#FFFFFF"/><g transform="translate(3,1) scale(.24)"><path d="M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5" fill="none" stroke="#0A1F3C" stroke-width="14"/></g></g><path d="M42.2 29.5 A9 9 0 0 1 57.8 29.5" fill="none" stroke="%s" stroke-width="6"/><path d="M33.5 24.5 A19 19 0 0 1 66.5 24.5" fill="none" stroke="%s" stroke-width="6"/></g>'
            '</svg>') % (p["dark"], p["bright"])


def favicon(p, site=None):
    c = lambda h: h.replace("#", "%23")
    if site and site.get("fam"):
        import urllib.parse
        return "data:image/svg+xml," + urllib.parse.quote(F.logo_svg(site, xmlns=True).replace(' aria-hidden="true"', ""), safe=" =:/'")
    if site and site.get("fam"):
        p = dict(p, dark=site["fam"]["deep"], bright=site["fam"]["bright"])
    if site and site.get("shape") == "triangle":
        return ("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%%3E%%3Crect width='40' height='40' rx='9' fill='%s'/%%3E"
                "%%3Cpath d='M20 6L35 33H5z' fill='%s'/%%3E%%3Crect x='18' y='15' width='4' height='10' fill='%s'/%%3E%%3Crect x='18' y='27' width='4' height='4' fill='%s'/%%3E%%3C/svg%%3E") % (c(p["dark"]), c(p["bright"]), c(p["dark"]), c(p["dark"]))
    return ("data:image/svg+xml,%%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%%3E%%3Crect width='40' height='40' rx='9' fill='%s'/%%3E"
            "%%3Cg transform='scale(.4)'%%3E%%3Cpath d='M50 40 L80 52 L50 64 L20 52Z' fill='%%23F07A3C'/%%3E%%3Cpath d='M20 52 L50 64 L50 90 L20 78Z' fill='%%23D9531B'/%%3E%%3Cpath d='M50 64 L80 52 L80 78 L50 90Z' fill='%%23A83C0E'/%%3E%%3Cg transform='matrix(1,0.4,0,1,20,52)'%%3E%%3Crect x='4' y='3' width='22' height='20' rx='2' fill='%%23FFFFFF'/%%3E%%3Cg transform='translate(3,1) scale(.24)'%%3E%%3Cpath d='M63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5' fill='none' stroke='%%230A1F3C' stroke-width='14'/%%3E%%3C/g%%3E%%3C/g%%3E%%3Cpath d='M42.2 29.5 A9 9 0 0 1 57.8 29.5' fill='none' stroke='%s' stroke-width='6'/%%3E%%3Cpath d='M33.5 24.5 A19 19 0 0 1 66.5 24.5' fill='none' stroke='%s' stroke-width='6'/%%3E%%3C/g%%3E%%3C/svg%%3E") % (c(p["dark"]), c(p["bright"]))


def fonts_link(site):
    if site.get("fam"):
        return ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
                '<link href="https://fonts.googleapis.com/css2?family=%s&family=Public+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@500;600&display=swap" rel="stylesheet">') % site["fam"]["fonts"]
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
''' % (title.replace("&", "&amp;"), desc.replace("&", "&amp;").replace('"', "&quot;"), site["fam"]["deep"] if site.get("fam") else p["dark"], favicon(p, site), fonts_link(site), body)


def esc(s):
    return s.replace("&", "&amp;")


def nav_links(site, home):
    pre = "" if home else "index.html"
    guide_anchor = pre + "#guides"
    items = [(pre + "#categories", "Shop by type"), ("catalog.html", "Catalog"), (guide_anchor, "Guides"),
             (pre + "#card", "Purchase card"), (pre + "#faq", "FAQ")]
    return "\n      ".join('<a href="%s"%s>%s</a>' % (h, ' data-f="cardOnly"' if "card" in h else "", t) for h, t in items)


def head(site, home=False):
    if site.get("fam"):
        return F.fam_head(site, home)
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
''' % (site["topline"], G.MAIN_URL, esc(site["name"]), mark(p, site), esc(site["name"]), esc(site["sub"]), nav_links(site, home), pre)) + G.REG


def foot(site, scripts=True):
    if site.get("fam"):
        return F.fam_foot(site)
    doors = DOM.sector_doors(site["slug"])
    return '''<footer><div class="wrap">
  <div class="cols">
    <div><div class="big">Signalitic Inc</div><p><strong>A Signalitic Inc store</strong><br>%s<br><span data-f="location">Illinois, USA</span></p></div>
    <div><h4>Shop</h4><a href="catalog.html">Catalog</a><a href="index.html#categories">Shop by type</a><a href="index.html#guides">Guides</a><a href="index.html#faq">FAQ</a></div>
    <div><h4>Contact</h4><a data-f="emailLink" href="mailto:sales@signalitic.net">sales@signalitic.net</a><a href="index.html#quote">Request a quote</a></div>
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


GUIDES = {"liners": guide_liners, "dispensers": guide_dispensers, "restroom-checklist": guide_restroom_checklist, "ada": F.guide_ada}


# ------------------------------------------------------------------ safety site guides (general guidance, not compliance advice)
GENERAL_NOTE = ('<p class="note rv"><strong>General guidance only.</strong> This page explains common practice in plain words. It is not legal, safety or compliance advice. '
                'Standards are revised from time to time and your workplace may be subject to rules not listed here. Your safety officer, your insurer or the rule itself decides what your '
                'workplace needs, and the quote names the standard and class of each item so you can check it.</p>')


def table(head, rows, first_class=""):
    th = "".join("<th>%s</th>" % h for h in head)
    tr = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % c for c in r) for r in rows)
    return '<div class="card rv" style="overflow-x:auto"><table class="sizes"><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (th, tr)


def guide_signs(site):
    rows = [
        ('<span class="sw" style="--sw:#c8102e"></span>DANGER', "Red", "A hazard that will cause death or serious injury if it is not avoided.", "High voltage. Confined space. Equipment locked out."),
        ('<span class="sw" style="--sw:#f26a21"></span>WARNING', "Orange", "A hazard that could cause death or serious injury if it is not avoided.", "Forklift traffic. Overhead hazard. Hazardous chemicals."),
        ('<span class="sw" style="--sw:#ffc20e"></span>CAUTION', "Yellow", "A hazard that may cause minor or moderate injury if it is not avoided.", "Watch your step. Low clearance. Slippery when wet."),
        ('<span class="sw" style="--sw:#0b5fa5"></span>NOTICE', "Blue", "Information about policy or property, with no injury hazard.", "Visitors check in. Area under video surveillance."),
    ]
    other = [("Safety instruction", "Green on white", "Where to find safety equipment or what to do: first aid, eyewash, safety shower, exits."),
             ("Fire equipment", "Red", "Where fire extinguishers, alarms and hose connections are."),
             ("Mandatory action", "Blue", "A required action, usually protective equipment: hard hat, safety glasses, hearing protection."),
             ("Prohibition", "Red circle and slash", "Something that must not be done: no smoking, no entry, no open flame.")]
    return dict(
        file="sign-guide.html", title="DANGER, WARNING, CAUTION and NOTICE signs", blurb="What each signal word means, which color goes with it, and how to choose the right one for a hazard.", draw="warnsign",
        cta=("Browse safety signs", "catalog.html?cat=signs"),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Signal words</span><h2>Four signal words, four levels</h2><p>A safety sign starts with a signal word in a colored header. The word tells a reader how serious the hazard is before they read anything else. The system used on most new signs in the United States is ANSI Z535.</p></div>
  %s
  <p class="note rv"><strong>Pick the word by the worst likely result.</strong> If the hazard can kill, it is DANGER or WARNING. If the worst result is a minor injury, it is CAUTION. If nobody can be hurt, it is NOTICE. Do not use DANGER on everything: signs that cry wolf get ignored.</p>
</div></section>
<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">A separate system</span><h2>OSHA's sign classes are not the same thing</h2>
  <p>OSHA's sign rule (29 CFR 1910.145) uses three classes of its own: Danger, Caution and Safety Instruction. They are not the ANSI Z535 signal words above, and the two should not be mixed on one sign. If your program cites OSHA's classes, tell us and we quote to them. Colors on this page follow ANSI Z535; check them against the edition your program names.</p></div>
</div></section>
<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Before you order</span><h2>What to tell us for a sign quote</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>The wording</h3><p>Signal word and message, for example "DANGER, High Voltage, Keep Out". Say if you need a second language.</p></div>
    <div class="card rv" style="--d:.06s"><h3>Size and material</h3><p>Aluminum for outdoors and rough use, rigid plastic for indoors, adhesive vinyl for flat walls and doors.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Where it goes</h3><p>Wall, door, post or floor stand, indoors or out, and how far away a reader will be. Larger text reads from farther away.</p></div>
  </div>
  %s
</div></section>''' % (table(["Signal word", "Color", "What it means", "Example messages"], rows), GENERAL_NOTE))


def guide_first_aid(site):
    rows = [("Who it is for", "Typical offices, classrooms and other low-hazard workplaces.", "Higher-risk work, more complex injuries, and places where help is farther away."),
            ("What it covers", "Common minor injuries: cuts, scrapes, minor burns, sprains and strains.", "The same, plus a wider range and more of each item, for more complex injuries."),
            ("Quantity of supplies", "A basic set of each item.", "More of each item, and extra items such as splints and larger dressings."),
            ("Examples of where it fits", "Offices, classrooms, front desks, break rooms, vehicles.", "Warehouses, workshops, kitchens, labs, maintenance shops, construction and other industrial areas."),
            ("Size to pick", "By the hazards and how many people use the area. Makers label kits by people served.", "The same, plus shifts and how far help is. The standard does not size kits by headcount alone.")]
    return dict(
        file="first-aid-guide.html", title="First aid kits: ANSI Z308.1 Class A or Class B", blurb="The two kit classes in plain words, how to size a kit, and what to tell us to quote the right one.", draw="firstaid",
        cta=("Browse first aid kits", "catalog.html?cat=first-aid"),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Class A and Class B</span><h2>Two classes, one question: how risky is the place?</h2><p>ANSI/ISEA Z308.1 is the American national standard for the minimum contents of a workplace first aid kit. The current edition is Z308.1-2026, approved by ANSI on September 15, 2026; it keeps the two classes. Item counts changed between editions, so the quote names the edition each maker states. Class A is for the common injuries of typical workplaces. Class B has more supplies and a wider range, for higher-risk or more complex settings. The standard leaves the choice to your hazard assessment.</p></div>
  %s
  <p class="note rv"><strong>Rule of thumb:</strong> when two classes could fit, the larger class leaves less to chance. If the hazards are unusual (chemicals, heavy machinery, far from a clinic), ask your safety officer or a first aid trainer what the area needs.</p>
</div></section>
<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">How to choose</span><h2>Four questions that pick the kit</h2></div>
  <div class="cards">
    <div class="card rv"><h3>1. How many people?</h3><p>Makers label kits by the number of people served. Count the most people in that area at one time, then let the hazards and distance decide whether one kit is enough.</p></div>
    <div class="card rv" style="--d:.06s"><h3>2. What hazards?</h3><p>Cuts and burns in a kitchen, cuts and impacts in a shop, falls on a job site. Match the class to the real risk.</p></div>
    <div class="card rv" style="--d:.12s"><h3>3. Where does it live?</h3><p>Wall cabinet for a fixed spot, portable case for moving about, weatherproof case for outdoors and vehicles.</p></div>
    <div class="card rv"><h3>4. Who restocks it?</h3><p>Kits use up their contents and some items expire. Plan refills; we quote refill packs and single items by the box.</p></div>
  </div>
  %s
</div></section>
<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Good to know</span><h2>OSHA and the standard</h2></div>
  <div class="cards two">
    <div class="card rv">%s<h3>OSHA asks for "adequate" supplies</h3><p>The OSHA first aid rule (29 CFR 1910.151) asks employers to provide adequate first aid supplies where there is no clinic nearby. OSHA points to ANSI Z308.1 as a reference for minimum contents. Whether a kit is adequate for your workplace is your decision.</p></div>
    <div class="card rv" style="--d:.06s">%s<h3>Eyewash is separate</h3><p>Some workplaces also need emergency eyewash where harmful materials are used. Personal eyewash bottles in a kit are not the same as a plumbed or gravity-fed eyewash station. See our spill and eyewash group.</p></div>
  </div>
</div></section>''' % (table(["", "Class A", "Class B"], rows), GENERAL_NOTE, G.tile("shield", "r"), G.tile("drop")))


def guide_gloves(site):
    mats = [("Nitrile (disposable)", "Puncture resistant, good with oils, many chemicals and solvents, latex-free.", "General work, cleaning, light chemical contact, auto and shop work, food service.", "Gloves for chemicals are thicker than exam-weight; check the chemical against the glove's chart."),
            ("Vinyl (disposable)", "Low cost and loose-fitting. Little stretch, and less protection against chemicals and punctures.", "Short, light tasks: food prep, light cleaning, quick changes.", "Not for chemical work or tasks where the glove can tear."),
            ("Latex (disposable)", "Stretchy and sensitive. Some people are allergic to natural rubber latex.", "Only where the whole workplace has agreed to it.", "Many sites ask for latex-free as a rule; tell us if yours does."),
            ("Leather and coated work gloves", "Grip and abrasion protection for handling. Coatings add grip when wet or oily.", "Material handling, maintenance, grounds, warehouse.", "Not cut-rated or chemical-rated unless the listing says so."),
            ("Cut-resistant (knit, coated)", "A knit of high-performance fiber, often with a coated palm. Rated by cut level, A1 to A9.", "Sheet metal, glass, blades, packaging, stamping.", "Cut-resistant is not cut-proof or puncture-proof.")]
    cut = [("A1", "200", "Light: paper, packaging, light assembly"), ("A2", "500", "Light: small parts, light-duty handling"), ("A3", "1,000", "Medium: general handling, glass, sheet metal edges"),
           ("A4", "1,500", "Medium: sheet metal and glass handling"), ("A5", "2,200", "Heavy: sharp metal edges, blades, stamping"),
           ("A6", "3,000", "Heavy: larger blades and sharp parts"), ("A7", "4,000", "Very heavy: heavy-duty metal and glass"),
           ("A8", "5,000", "Very heavy: demanding sharp-edge work"), ("A9", "6,000", "Highest level: the most severe cut hazards")]
    return dict(
        file="glove-guide.html", title="Glove selection guide", blurb="Nitrile, vinyl or cut-resistant: what each is good for, and what the ANSI cut levels A1 to A9 mean.", draw="glove",
        cta=("Browse gloves", "catalog.html?cat=gloves"),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">By material</span><h2>Start with the task, then the material</h2><p>Ask what the glove is for: touching a product, a chemical, a sharp edge, or something hot or cold. Then pick the material that suits it.</p></div>
  %s
  <p class="note rv"><strong>Thickness:</strong> disposable gloves are sold by thickness in mil (a thousandth of an inch). About 3 to 4 mil is light and sensitive, 5 to 6 mil is the usual general-purpose weight, and 8 mil and up is heavy duty. Boxes of 100, ten boxes to a case, are common.</p>
</div></section>
<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Cut levels</span><h2>What ANSI cut levels A1 to A9 mean</h2><p>The ANSI/ISEA 105 glove standard (current edition 105-2024) rates cut resistance from A1 (lowest) to A9 (highest). The number comes from a lab test (ASTM F2992): the weight, in grams, a blade needs to cut through the material within 20 mm of blade travel. The 2024 edition adds a pentagon pictogram for cut, abrasion and puncture on the glove. It is a way to compare gloves, not a promise about any one job.</p></div>
  %s
  <p class="note rv"><strong>Match the level to the hazard.</strong> A higher level is not always better: the highest levels can be stiffer and hotter to wear, and hands work better in a glove that fits. If your risk assessment names a level, tell us and we quote to it. Cut-resistant gloves do not protect against punctures, heat or chemicals unless the listing says so.</p>
  %s
</div></section>
<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Before you order</span><h2>What to tell us for a glove quote</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>The task</h3><p>What the glove touches: food, oils, chemicals (name them), sharp edges, hot parts, rough surfaces.</p></div>
    <div class="card rv" style="--d:.06s"><h3>Material and level</h3><p>Nitrile, vinyl, coated or cut-resistant, and the cut level or thickness your program asks for.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Sizes and counts</h3><p>Sizes S to XXL by count, powder-free or not, latex-free if required, and the box or case pack you want.</p></div>
  </div>
</div></section>''' % (table(["Material", "Strengths", "Good for", "Watch for"], mats), table(["ANSI cut level", "Starts at (grams)", "Typical use (our shorthand, not part of ISEA 105)"], cut), GENERAL_NOTE))


GUIDES.update({"signs": guide_signs, "first-aid": guide_first_aid, "gloves": guide_gloves})


def guide_kit_check(site):
    rows = "".join("<tr><td>%d</td><td></td><td></td><td></td><td></td><td></td><td></td></tr>" % i for i in range(1, 15))
    return dict(
        file="first-aid-kit-check.html", title="First aid kit check sheet (printable)", draw="firstaid",
        blurb="One sheet for a building walk-through: where each kit is, its class, what is low or expired, and who checked it.",
        cta=("Find the right kit", "index.html#kit-tool"),
        body='''<section><div class="wrap">
  <div class="sec-head rv"><span class="kick">Walk-through sheet</span><h2>Check every kit, building by building</h2><p>Print one sheet per building. Walk to each kit, open it, and note what is low, used or past its date. Send us the sheet (a phone photo is fine) and we quote the refills by kit, with the class and edition the maker states.</p></div>
  <p class="noprint"><button class="btn" type="button" onclick="window.print()">Print this sheet</button></p>
  <p><b>Building:</b> ______________________ &nbsp; <b>Date:</b> ____________ &nbsp; <b>Checked by:</b> ______________________</p>
  <div style="overflow-x:auto"><table class="kitcheck"><thead><tr><th>#</th><th>Kit location</th><th>Class A or B</th><th>Edition on label</th><th>Low, used or expired items</th><th>Cabinet or case OK?</th><th>Initials</th></tr></thead><tbody>%s</tbody></table></div>
  <p class="note rv"><strong>Common items to check:</strong> bandages, gauze and trauma pads, antiseptic and burn treatment, gloves, eye wash, cold packs. Items with a printed date should be inside it. Your safety officer decides what each area needs; this sheet only records what is there.</p>
</div></section>''' % rows)


GUIDES["kit-check"] = guide_kit_check

# ------------------------------------------------------------------ site 5: Safety & PPE Supply
SAFETY = dict(
    slug="safety-ppe",
    name="Signalitic Safety & PPE Supply",
    short="Safety & PPE Supply",
    sub="Signs, floor marking, first aid and PPE",
    shape="triangle",
    light_hero=False,
    fam=dict(brand="#14161A", deep="#14161A", bright="#FFD100", tint="#F2F0EA", aqua="#0B5FA5", action="#FF5A00", action_ink="#14161A",
             display="Archivo", fonts="Archivo:wdth,wght@75..100,700..900", tile2="#FFF4C2", tile3="#FFE6D6", tile4="#E3EEF8",
             hero_bg="radial-gradient(720px 440px at 102% -8%, rgba(255,209,0,.20), transparent 62%), linear-gradient(170deg,#14161A 0%,#2B2F36 100%)",
             wordmark="Signalitic Safety & PPE", tagline="Quoted to the standard you name",
             search_ph="Item, part number, standard or size: cut A4, Class B kit, NRR 32...", home="safety",
             nav=lambda pre: [(pre + "#tools", "Glove and kit finders", True), ("catalog.html", "Catalog", False), (pre + "#hazards", "Shop by hazard", False),
                              (pre + "#starters", "Starter kits", False), ("sign-guide.html", "Sign guide", False), (pre + "#quote", "Quick order", False)],
             kicker="Safety supply for schools, cities and agencies",
             h1="Kits, gloves, hi-vis and signs, <mark>quoted to the standard.</mark>",
             lede="Restock first aid kits building by building, outfit a crew, or match a glove to the job. Every quote line names the standard and class the maker states, with a straight answer in one business day.",
             css=(".btn.ghost{border-color:rgba(255,255,255,.55)}"
                  ".fhero{border-bottom:14px solid transparent;border-image:repeating-linear-gradient(-45deg,#FFD100 0 18px,#14161A 18px 36px) 14}"
                  ".fhero h1{font-stretch:85%;font-weight:900;letter-spacing:-.01em}"
                  ".fsec.dark{border-top:10px solid transparent;border-image:repeating-linear-gradient(-45deg,#FFD100 0 14px,#14161A 14px 28px) 10}"
                  ".kick{color:#8A5A00}.fsec.dark .kick,.fhero .kick{color:#FFD100}"
                  ".fnav a.tool{color:var(--deep);background:#FFD100;border-radius:8px;padding:2px 10px;align-self:center}")),
    palette=dict(dark="#1b1b1d", dark2="#2c2c30", link="#0b5fa5", linkdeep="#084a82", tint="#fff8e0", tint2="#ffeaa6",
                 accent="#a85f00", accent2="#8c4e00", bright="#ffc20e", soft="#fff1c4", em="#ffc20e",
                 shadow="27,27,29", acc_rgb="168,95,0", link_rgb="11,95,165", topbar_text="#ffe9a6"),
    fonts=("Barlow", "Barlow:wght@400;500;600;700;800", "Barlow Condensed:wght@600;700;800"),
    topline="Illinois company in Mahomet. A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.",
    pill="For facilities, schools, campuses and public buildings",
    h1="Safety signs, floor marking, first aid and PPE, <em>quoted to the standard you name</em>",
    lede="Signs by signal word, floor marking tape, first aid kits and refills, gloves, eye and ear protection, hi-vis and spill kits. Find the type, add it to a quote list, and get a straight answer in one business day.",
    title="Signalitic Safety & PPE Supply | Safety signs, floor marking, first aid kits, gloves and PPE",
    desc="Safety signs, floor marking tape, ANSI Z308.1 first aid kits and refills, work gloves, eye and ear protection, hi-vis, spill kits and eyewash. Search the catalog, build a quote list and get a straight answer in one business day.",
    bullets=[("clock", "A straight answer in one business day", "Firm prices by line, freight shown on every quote.", False),
             ("card", "Purchase card friendly", "Pay by card on a secure invoice, up to your card's limit.", True),
             ("list", "Standards named on the quote", "ANSI class, size and rating on every line, so you can check it.", False),
             ("truck", "FOB destination", "Tracking when the carrier issues it.", False)],
    groups=[
        dict(id="signs", name="Safety signs and labels", draw="warnsign", subs=[("safety-signs", None), ("site-safety", r"^(Safety sign|Wet floor sign)")], blurb="DANGER, WARNING, CAUTION and NOTICE signs, PPE and exit signs, hazard labels and lockout tags."),
        dict(id="floor", name="Floor marking and barriers", draw="floorstripe", subs=[("floor-marking", None), ("site-safety", r"^(Traffic cone|Barricade tape|Floor marking tape|Anti-slip)")], blurb="Floor marking and hazard tape, anti-slip tape, stanchions, barricades, cones and cable covers."),
        dict(id="first-aid", name="First aid kits and refills", draw="firstaid", subs=[("first-aid-kits", None), ("first-aid", None)], blurb="ANSI Z308.1 Class A and Class B kits, cabinets, refill packs, bandages and wound care."),
        dict(id="spill", name="Spill control and eyewash", draw="spill", subs=[("spill-eyewash", None), ("site-safety", r"^(Universal spill kit|Absorbent)"), ("eye-ear", r"^Eye ?wash")], blurb="Spill kits, absorbents, containment, and portable and plumbed eyewash stations."),
        dict(id="gloves", name="Gloves", draw="glove", subs=[("gloves", None), ("cut-gloves", None)], blurb="Nitrile and vinyl disposables, work gloves, and cut-resistant gloves by ANSI cut level."),
        dict(id="eye-ear", name="Eye and ear protection", draw="glasses", subs=[("eye-ear", r"^(?!Eye ?wash)")], blurb="Safety glasses, goggles, face shields, earplugs and earmuffs, with the standard and rating."),
        dict(id="body", name="Head, hi-vis and respiratory", draw="vest", subs=[("head-hivis", None), ("respiratory", None)], blurb="Hard hats, hi-vis vests and apparel, dust masks, N95 respirators and disposable coveralls."),
        dict(id="fire", name="Fire, exit and lockout", draw="extinguisher", subs=[("site-safety", r"^(Fire extinguisher|Exit sign|Emergency light|Lockout)")], blurb="Fire extinguishers and cabinets, exit signs, emergency lights and lockout tagout kits."),
    ],
    formats=[("warnsign", "Signs by signal word", "DANGER, WARNING, CAUTION and NOTICE, in aluminum, rigid plastic or adhesive vinyl."),
             ("floorstripe", "Floor marking tape", "Solid colors, hazard stripes and anti-slip grit, in 2 and 3 inch widths."),
             ("firstaid", "First aid kits", "Class A and Class B, by the number of people, in plastic cases and wall cabinets."),
             ("glove", "Gloves", "Disposable nitrile and vinyl, coated work gloves, and cut-resistant by level."),
             ("glasses", "Eye protection", "Glasses, goggles and face shields, marked to the ANSI Z87.1 standard."),
             ("ear", "Hearing protection", "Earplugs and earmuffs, with the noise reduction rating on the listing."),
             ("vest", "Hi-vis", "ANSI Class 2 and Class 3 vests, shirts and rain suits."),
             ("spill", "Spill control", "Spill kits, pads and socks, and eyewash stations.")],
    formats_head=("Common types at a glance", "Pick the shape that matches the job. The catalog lists each one by size, class and pack."),
    guides=["first-aid", "kit-check", "gloves", "signs"],
    match_btn="Match my requirement",
    match=dict(kick="Matched to the standard", h2="We quote to the standard your program names",
               lede="Safety buying often starts from a rule, a risk assessment or an insurer's list. Send the standard, class or rating you were given, or a photo of what you use now. We quote an item that meets it, name the standard on the quote, and say plainly when something is an equivalent.",
               steps=[("send", "", "1. Send the requirement", "The standard or class (for example Class B kit, ANSI Z87.1 glasses, cut level A4) or a photo of what is in use now."),
                      ("list", "r", "2. We pick the item", "Size, class and rating, with the part number and the standard printed on the quote."),
                      ("check", "", "3. Equivalent, labeled", "If we offer an equivalent item, the quote says so and says how it differs from what you asked for.")]),
    search_ph="Search: first aid kit, floor marking tape, cut resistant glove, DANGER sign, spill kit...",
    checklist=[("Item type and use:", "sign, tape, kit, glove, eye or ear protection, spill kit."), ("Standard, class or rating:", "for example ANSI/ISEA Z308.1 Class B, ANSI Z87.1, cut level A4, NRR."),
               ("Size and count:", "glove sizes by count, kit size by number of people, sign size and wording."), ("Material or finish:", "aluminum, rigid plastic or vinyl sign; nitrile, vinyl or coated glove."),
               ("Where it is used:", "indoors or outdoors, wet or chemical areas, how far away a reader will be."), ("Locations:", "how many rooms, buildings or vehicles need one."),
               ("Pack:", "box, case or each, and whether you want the same list quoted again next time."), ("Need-by date:", "and the delivery address.")],
    checklist_head=("What to send us", "A photo of what you use now, plus the standard or class if you have one, is the fastest start. Partial lists are fine."),
    match_lede="",
    notes=dict(kick="Standards and guidance", h2="Standards named on every line",
               cards=[("shield", "r", "Standards on the quote", "Each quote line names the standard and class that item is sold to, such as ANSI/ISEA Z308.1 for first aid kits, ANSI Z87.1 for eye protection and ANSI Z535 for signs. Standards are revised from time to time, so we state the edition we quote."),
                      ("list", "", "General guidance, not compliance advice", "The guides on this site explain common practice in plain words. They are not legal, safety or compliance advice. Your safety officer, insurer or the rule itself decides what your workplace needs.")]),
    faq=[("Can I pay with a purchase card?", "faqShopCards", None),
         ("How fast do I get a quote?", None, "A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest."),
         ("Can you quote to a standard or a class?", None, "Yes. Tell us the standard or class you were given, such as a Class B first aid kit or ANSI cut level A4, and we quote to it and name it on the quote."),
         ("Can you make a sign with our wording?", None, "Send the signal word, the message, the size and the material, and we quote it, or tell you if a stock sign already fits."),
         ("Do you give safety advice or training?", None, "We supply the products; your safety officer decides what is required. Bring them the guides here, and send us the standard or class they name: we quote to it and print it on each line."),
         ("Are you the manufacturer?", None, "No. We are a reseller. Every quote names the manufacturer and the country of origin.")],
    guide_cta="You get a straight answer in one business day, with the standard, manufacturer and country of origin on each line.",
    extra_css='''
/* hazard-stripe edge under the top bar, and sign-color swatches in the guides */
.topbar { border-bottom: 5px solid transparent; border-image: repeating-linear-gradient(-45deg, #ffc20e 0 12px, #1b1b1d 12px 24px) 1; }
.hero h1, .phero h1 { text-transform: none; }
.sw { display: inline-block; width: 14px; height: 14px; border-radius: 3px; margin-right: 8px; vertical-align: -1px; background: var(--sw); border: 1px solid rgba(0,0,0,.25); }
.btn { color: #fff; }
.pill { letter-spacing: .02em; }
''',
)
SITES.append(SAFETY)
for _s in SITES:
    _s["domain"] = DOM.domain(_s["slug"])
BY_SLUG.update({s["slug"]: s for s in SITES})
assert [s["slug"] for s in SITES] == list(DOM.SECTOR_KEYS), "SITES and domains.SECTOR_KEYS differ"


def guide_page(site, g):
    body = head(site) + '''
<main id="main">
<section class="phero"><div class="wrap">
  <div class="crumbs"><a href="index.html">Home</a> / Guides / %s</div>
  <h1>%s</h1><p>%s</p>
  <div class="actions"><a class="btn" href="%s">%s</a><a class="btn line light" href="index.html#quote">Get a quote</a></div>
</div></section>
%s
<section><div class="wrap"><div class="cta rv"><div><h2>Send the list</h2><p>%s</p></div><a class="btn" href="index.html#quote">Request a quote &rarr;</a></div></div></section>
</main>
''' % (g["title"], g["title"], g["blurb"], g["cta"][1], g["cta"][0], g["body"], site.get("guide_cta", "You get a straight answer in one business day, with recycled content and country of origin on each line.")) + foot(site)
    return sector_page(site, "%s | %s" % (g["title"], site["name"]), g["blurb"], body)


# ------------------------------------------------------------------ parameterized sections (default text is the paper and restroom wording)
def match_head(site):
    m = site.get("match")
    if m:
        return '<div class="sec-head rv"><span class="kick">%s</span><h2>%s</h2><p>%s</p></div>' % (m["kick"], m["h2"], m["lede"])
    return ('<div class="sec-head rv"><span class="kick">Refills that fit</span><h2>We match refills to the dispenser already on your wall</h2><p>%s</p></div>' % site["match_lede"])


def match_cards(site):
    m = site.get("match")
    steps = m["steps"] if m else [("send", "", "1. Send the dispenser", "Make and model, or a photo of the label. Count of dispensers per building if you know it."),
                                  ("paper", "r", "2. We pick the refill", "The right roll or fold, width and core, with the part number on the quote."),
                                  ("check", "", "3. Original or compatible, labeled", "If we offer a compatible refill, the quote says so and says what it is compatible with.")]
    delay = ["", ' style="--d:.06s"', ' style="--d:.12s"']
    return '<div class="cards">' + "".join('<div class="card rv"%s>%s<h3>%s</h3><p>%s</p></div>' % (delay[i], G.tile(t, c), h, p) for i, (t, c, h, p) in enumerate(steps)) + "</div>"


NL = chr(10)


def notes_block(site):
    n = site.get("notes")
    if n:
        cards = [(G.tile(t, c), h, p) for t, c, h, p in n["cards"]]
        kick, h2 = n["kick"], n["h2"]
    else:
        kick, h2 = "Buying notes", "Recycled content and AbilityOne"
        cards = [(G.tile("globe"), "Recycled content", "Federal buyers must buy recycled-content paper under the EPA Comprehensive Procurement Guideline. We state recycled content on every line of the quote."),
                 (G.tile("shield", "r"), "AbilityOne", "If an item is on the AbilityOne Procurement List, federal rules (FAR Subpart 8.7) make that source required for federal buyers. For federal orders we check the list, tell you when it applies, and do not quote a substitute for a required item.")]
    delay = ["", ' style="--d:.06s"']
    items = "".join('<div class="card rv"%s>%s<h3>%s</h3><p>%s</p></div>' % (delay[i], t, h, p) for i, (t, h, p) in enumerate(cards))
    return ('<section class="tint"><div class="wrap">' + NL + '  <div class="sec-head rv"><span class="kick">%s</span><h2>%s</h2></div>' + NL
            + '  <div class="cards two">' + NL + '    %s' + NL + '  </div>' + NL + '</div></section>') % (kick, h2, items)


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
    if site.get("fam"):
        fn = {"restroom": F.fam_home_restroom, "safety": F.fam_home_safety}.get(site["fam"].get("home"), F.fam_home_paper)
        return sector_page(site, site["title"], site["desc"], fn(site, payload, guide_objs)), guide_objs
    body = head(site, home=True) + '''
<main id="main">
<section class="hero"><div class="wrap">
  <div>
    <span class="pill">%s</span>
    <h1>%s</h1>
    <p class="lede">%s</p>
    <div class="actions"><a class="btn" href="catalog.html">Browse the catalog</a><a class="btn line light" href="#quote">Get a quote</a><a class="btn line light" href="#match">%s</a></div>
  </div>
  <aside class="hero-card" aria-label="Why order here"><h2>Easy to order, easy to pay</h2>
    <ul>%s</ul></aside>
</div></section>

<section id="categories"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Shop by type</span><h2>What do you need to restock?</h2><p>%d item types in %d groups. Open a group to see sizes, packs and specs, then add what you need to a quote list.</p></div>
  <div class="gtiles">
    %s
  </div>
  <p class="note rv"><strong>Not seeing your item?</strong> Items outside the catalog in these lines can be quoted too. <a href="catalog.html">Open the catalog</a> and add a custom line, or use the quote form below.</p>
</div></section>

<section class="tint"><div class="wrap">
  <div class="sec-head rv"><span class="kick">See it first</span><h2>%s</h2><p>%s</p></div>
  <div class="types">%s</div>
</div></section>

<section id="match"><div class="wrap">
  %s
  %s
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
    <div><span class="kick" style="color:#fff;opacity:.85">Purchase cards</span><h2>Put it on the card</h2><p>%s. Send the items and the ship-to, we give a straight answer in one business day, and you pay on a secure online invoice. Check your own card's per-purchase limit before ordering. Larger orders go by purchase order.</p></div>
    <ol><li>Build a quote list<small>Add items from the catalog, or send a photo or a list.</small></li><li>Get the quote<small>Firm prices, manufacturer and country of origin on each line.</small></li><li>Pay the invoice by card<small>Items ship FOB destination. Tracking when the carrier issues it.</small></li></ol>
  </div>
</div></section>

<section id="how"><div class="wrap">
  <div class="sec-head rv"><span class="kick">How ordering works</span><h2>Three steps, no account to set up</h2></div>
  <div class="steps3">
    <div class="card rv"><h3>Build a quote list</h3><p>Search the catalog, add items and quantities, or use the form below. Include a ship-to address and when you need it.</p></div>
    <div class="card rv" style="--d:.06s"><h3>Review a firm quote</h3><p>Each line shows the manufacturer, part number, country of origin, price and the date the quote is good through.</p></div>
    <div class="card rv" style="--d:.12s"><h3>Approve and receive</h3><p data-f="awardStep">Purchase order or purchase card. Items ship FOB destination. Tracking when the carrier issues it.</p></div>
  </div>
  <p class="note rv">If your office has a required contract or preferred vendor for an item, use that for it. We are here for everything else, and for the items that are hard to find.</p>
</div></section>

%s

<section id="faq"><div class="wrap">
  <div class="sec-head rv"><span class="kick">Questions</span><h2>Quick answers</h2></div>
  <div class="faq rv">
    %s
  </div>
</div></section>

%s
</main>
''' % (site["pill"], site["h1"], site["lede"], site.get("match_btn", "Match my dispenser"), bullets, total, ngroups, gt, site["formats_head"][0], site["formats_head"][1], fmts,
       match_head(site), match_cards(site), "What to send us", site["checklist_head"][0], site["checklist_head"][1], G.checks(site["checklist"]),
       guides, G.GPC, notes_block(site), faq,
       G.quote_section(lede="Tell us what you need and where it goes, or build a list in the catalog. We send a firm line-item quote, with manufacturer and country of origin on each line.")) + foot(site)
    return sector_page(site, site["title"], site["desc"], body), guide_objs


def catalog_page(site, payload):
    body = head(site) + G.catalog_inner(
        payload, '<a href="index.html">Home</a> / Catalog', "Browse the catalog",
        "%d item types in %d groups. Search, narrow by group, add what you need to a quote list, and send it. You get a straight answer in one business day." % (payload["total"], len(payload["cats"])),
        site["search_ph"],
        '<strong>Not seeing your item?</strong> Items outside the catalog in these lines can be quoted too; add a free-text line. Open your quote list and use "Add a custom line".',
        "Item types are listed by what a buyer specifies. We are a reseller; every quote names the manufacturer and country of origin line by line. No prices are shown here; the quote has them. Federal buyers: we check the AbilityOne Procurement List before quoting.") \
        + r7.first_time() + foot(site) + '\n<script src="catalog.js"></script>'
    if site.get("fam"):
        body = body.replace('id="catalog-data"', 'id="catalog-data" data-view="table"', 1)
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
        fam2 = extra.split(":")[0]
        cond = "Condensed" in fam2
        css += '\nh1, h2 { font-family: "%s", %s; font-weight: %s; letter-spacing: %s; }\n' % (
            fam2, '"Arial Narrow", Arial, sans-serif' if cond else "Georgia, serif", "800" if cond else "700", "0" if cond else "-0.01em")
    if site.get("extra_css"):
        css += site["extra_css"]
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
    if site.get("fam"):
        return rd("shop/shop.css") + "\n" + rd("shop/catalog.css") + "\n" + SECTOR_CSS + rd("family.css") + F.fam_theme_css(site)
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
    for f in ("config.js", "app.js", "fam.js"):
        shutil.copyfile(os.path.join(here, f), os.path.join(here, d, f))
    shutil.copyfile(os.path.join(here, "shop", "catalog.js"), os.path.join(here, d, "catalog.js"))
    w(d + "CNAME.example", "%s\n" % site["domain"])
    print("   %s: %d items in %d groups" % (site["slug"], payload["total"], len(payload["cats"])))


if __name__ == "__main__":
    r7.sync_css()
    for s in SITES:
        generate(s)

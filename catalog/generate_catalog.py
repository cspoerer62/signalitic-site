"""Builds catalog.json. Edit the data here, then run:
  python -X utf8 generate_catalog.py
Item TYPES only: no prices, no manufacturer part numbers, no NSNs.
"""
import json, re, os

HERE = os.path.dirname(os.path.abspath(__file__))

ICONS = [
    "paper-towel", "toilet-tissue", "tissue-box", "dispenser", "trash-bag", "spray-bottle",
    "mop", "broom", "vacuum", "cart", "sponge", "soap", "toothbrush", "sanitizer",
    "coffee", "paper-ream", "pen", "folder", "binder", "label", "stapler", "tape",
    "notebook", "envelope", "toner", "desk", "chair", "box", "pallet", "bubble-wrap",
    "poly-bag", "glove", "glasses", "ear", "hard-hat", "vest", "mask", "first-aid",
    "bandage", "battery", "bulb", "tube-light", "flashlight", "plug", "wrench", "hammer",
    "screwdriver", "pliers", "tape-measure", "ladder", "cup", "plate", "utensils",
    "food", "paw", "bone", "extinguisher", "sign", "general",
]

CATS = [
    dict(id="janitorial", name="Janitorial & Sanitation",
         blurb="Paper towels, tissue, dispensers, trash liners, cleaning chemicals, mops, brooms and floor care.",
         psc=["8540", "7930", "7920", "7910"], naics=["424130", "424690", "423850", "423840"]),
    dict(id="hygiene", name="Personal Hygiene & Breakroom",
         blurb="Hand soap, sanitizer, toiletries, hygiene kits and everyday breakroom supplies.",
         psc=["8520", "8530", "8955", "8960", "8925"], naics=["424210", "424690", "424490", "424410"]),
    dict(id="office", name="Office Supplies & Furniture",
         blurb="Copy paper, writing tools, filing, labels, staplers, tape, envelopes, toner and basic office furniture.",
         psc=["7510", "7520", "7530", "7110"], naics=["424120", "424110", "423420", "423210"]),
    dict(id="packaging", name="Packaging & Shipping",
         blurb="Boxes, tape, stretch wrap, mailers, poly bags and cushioning for shipping and storage.",
         psc=["8105", "8115", "8135"], naics=["424130", "424990", "423840"]),
    dict(id="safety", name="Safety & Protective Gear",
         blurb="Work gloves, eye and ear protection, hard hats, hi-vis apparel, respirators and spill and fire items.",
         psc=["4240", "8415", "8465", "4210"], naics=["423840", "424350", "423450"]),
    dict(id="medical", name="Medical Consumables",
         blurb="Exam gloves, bandages, first aid kits and refills, and other non-prescription clinic supplies (on request).",
         psc=["6515", "6545"], naics=["423450", "424210"], on_request=True),
    dict(id="batteries-lighting", name="Batteries & Lighting",
         blurb="Alkaline, lithium and rechargeable cells, sealed lead-acid batteries, LED lamps, tubes, fixtures and flashlights.",
         psc=["6135", "6140", "6240", "6230", "6150"], naics=["423610", "423690", "423720"]),
    dict(id="tools", name="Tools & Hardware",
         blurb="Basic hand tools, tool sets, measuring tools, ladders and common shop consumables.",
         psc=["5120", "5110", "5180", "5440"], naics=["423710", "423840", "423710"]),
    dict(id="foodservice", name="Food Service & Subsistence",
         blurb="Disposable cups, plates, cutlery, containers, wraps and food-handling protective items (on request).",
         psc=["7350", "7210", "8915", "8940"], naics=["424130", "424410", "423440"], on_request=True),
    dict(id="animal", name="Animal Care & Feed",
         blurb="Working-dog food and treats, kennel and handler supplies (on request).",
         psc=["8710", "4240"], naics=["424590", "424910"], on_request=True),
]
for c in CATS:
    c["naics"] = list(dict.fromkeys(c["naics"]))

# subcategory: (id, category, name, blurb, icon, default_psc, default_naics)
SUBS = [
    ("paper-towels", "janitorial", "Paper Towels", "Roll, folded and center-pull towels for restrooms, kitchens and shops.", "paper-towel", "8540", "424130"),
    ("toilet-tissue", "janitorial", "Toilet Tissue", "Standard, jumbo, coreless and high-capacity bath tissue.", "toilet-tissue", "8540", "424130"),
    ("facial-napkins", "janitorial", "Facial Tissue, Napkins & Seat Covers", "Facial tissue, dispenser and dinner napkins, and toilet seat covers.", "tissue-box", "8540", "424130"),
    ("dispensers", "janitorial", "Dispensers", "Wall-mount towel, tissue, soap and seat-cover dispensers.", "dispenser", "8540", "423850"),
    ("trash-liners", "janitorial", "Trash Liners", "Can liners by size and thickness, in mil or micron.", "trash-bag", "8105", "326111"),
    ("chemicals", "janitorial", "Cleaning Chemicals", "Floor cleaners, disinfectants, degreasers, glass and restroom cleaners.", "spray-bottle", "7930", "424690"),
    ("mops-brooms", "janitorial", "Mops, Brooms & Brushes", "Mop heads, handles, brooms, brushes and squeegees.", "mop", "7920", "423850"),
    ("floor-care", "janitorial", "Floor Care & Vacuums", "Vacuums, floor pads and floor-care accessories.", "vacuum", "7910", "423850"),
    ("carts-containers", "janitorial", "Carts, Buckets & Receptacles", "Janitor carts, mop buckets, trash cans and recycling containers.", "cart", "7240", "423850"),
    ("cloths-sponges", "janitorial", "Cloths, Sponges & Wipers", "Microfiber, sponges, scouring pads and industrial wipers.", "sponge", "7920", "423850"),
    ("restroom-receptacles", "janitorial", "Restroom & Waste Receptacles", "Step-on, open-top, swing-top and recycling receptacles for restrooms, halls and offices.", "trash-bag", "7240", "423850"),
    ("restroom-accessories", "janitorial", "Restroom Accessories", "Toilet brushes, plungers, baby changing stations, air-freshener systems and urinal care.", "toilet-tissue", "7240", "423850"),
    ("grab-bars", "janitorial", "Grab Bars", "Stainless steel grab bars by length, diameter, finish and shape, with concealed or exposed flanges.", "general", "4510", "423720"),
    ("hand-dryers", "janitorial", "Hand Dryers", "High-speed, standard and low-profile electric hand dryers, by voltage and finish, and recess kits.", "plug", "4510", "423720"),
    ("mirrors-hardware", "janitorial", "Mirrors, Shelves & Partition Hardware", "Framed restroom mirrors, shelves, hooks, and toilet partition latches, hinges and stops.", "general", "4510", "423720"),
    ("restroom-signs", "janitorial", "Restroom & Room Signs", "Restroom identification signs with raised characters and Grade 2 braille, and room signs.", "sign", "9905", "423990"),
    ("sanitizer-stations", "janitorial", "Sanitizer & Wipe Stations", "Floor-standing and wall-mount sanitizer stations, drip trays and wipe stations.", "sanitizer", "8520", "423850"),
    ("feminine-hygiene", "janitorial", "Feminine Hygiene Units", "Sanitary napkin receptacles, liners, bags and dispenser-ready product.", "tissue-box", "8530", "423850"),

    ("soap-sanitizer", "hygiene", "Hand Soap & Sanitizer", "Liquid, foam and bar soap, hand sanitizer and wipes.", "soap", "8520", "424210"),
    ("personal-care", "hygiene", "Toiletries & Hygiene Kits", "Dental, shaving and personal care items and kits.", "toothbrush", "8530", "424210"),
    ("breakroom", "hygiene", "Breakroom", "Coffee, tea, creamer, sweeteners, water and stirrers.", "coffee", "8955", "424490"),

    ("copy-paper", "office", "Copy & Printer Paper", "Copy paper by size, weight, brightness and recycled content, plus cardstock.", "paper-ream", "7530", "424110"),
    ("writing", "office", "Pens, Pencils & Markers", "Pens, pencils, highlighters, markers and correction supplies.", "pen", "7510", "424120"),
    ("filing", "office", "Folders, Binders & Filing", "File folders, hanging folders, binders, dividers and storage boxes.", "folder", "7510", "424120"),
    ("labels-envelopes", "office", "Labels & Envelopes", "Address, shipping and file labels and mailing envelopes.", "envelope", "7530", "424120"),
    ("desk-supplies", "office", "Staplers, Tape & Desk Supplies", "Staplers, staples, clips, tape, scissors, sticky notes and organizers.", "stapler", "7510", "424120"),
    ("notebooks-forms", "office", "Notebooks, Pads & Forms", "Notebooks, legal pads, sticky notes, easel pads and record forms.", "notebook", "7530", "424120"),
    ("toner", "office", "Toner & Ink", "Toner and ink cartridges listed by printer brand and color set.", "toner", "7510", "424120"),
    ("furniture", "office", "Office Furniture", "Task and guest chairs, desks, tables, cabinets and shelving.", "chair", "7110", "423210"),

    ("boxes", "packaging", "Boxes & Cartons", "Corrugated shipping boxes, file boxes and mailing tubes.", "box", "8115", "424130"),
    ("tape-wrap", "packaging", "Tape, Stretch Wrap & Strapping", "Carton sealing tape, stretch film, strapping and dispensers.", "tape", "8135", "424130"),
    ("mailers-bags", "packaging", "Mailers & Poly Bags", "Poly bags, padded and poly mailers.", "poly-bag", "8105", "424130"),
    ("cushioning", "packaging", "Cushioning & Void Fill", "Bubble wrap, foam, kraft paper and packing materials.", "bubble-wrap", "8135", "424130"),

    ("gloves", "safety", "Gloves", "Disposable and reusable work gloves by material and size.", "glove", "8415", "423840"),
    ("eye-ear", "safety", "Eye & Ear Protection", "Safety glasses, goggles, face shields, earplugs and earmuffs.", "glasses", "4240", "423840"),
    ("head-hivis", "safety", "Head Protection & Hi-Vis", "Hard hats and high-visibility vests and apparel.", "vest", "8415", "423840"),
    ("respiratory", "safety", "Respiratory & Disposable Apparel", "Dust masks, N95 respirators, respirators and disposable coveralls.", "mask", "4240", "423840"),
    ("site-safety", "safety", "Site Safety, Spill & Fire", "Cones, signs, tape, spill control and fire extinguishers.", "sign", "9905", "423840"),
    ("safety-signs", "safety", "Safety Signs & Labels", "DANGER, WARNING, CAUTION and NOTICE signs, PPE and exit signs, hazard labels and lockout tags.", "sign", "9905", "423840"),
    ("floor-marking", "safety", "Floor Marking & Barriers", "Floor marking and hazard tape, anti-slip tape, stanchions, barricades and cones.", "tape", "9905", "423840"),
    ("spill-eyewash", "safety", "Spill Control & Eyewash", "Spill kits, absorbents, containment, eyewash stations and emergency flush.", "general", "4240", "423840"),
    ("cut-gloves", "safety", "Cut-Resistant & Specialty Gloves", "Cut-resistant gloves by ANSI cut level, sleeves, heat, impact and chemical gloves.", "glove", "8415", "423840"),

    ("exam-gloves", "medical", "Exam Gloves", "Medical-grade exam gloves by material and size.", "glove", "6515", "423450"),
    ("first-aid", "medical", "First Aid & Wound Care", "First aid kits, refills, bandages, dressings and clinic consumables.", "first-aid", "6545", "423450"),
    ("first-aid-kits", "medical", "First Aid Kits & Cabinets", "ANSI/ISEA Z308.1 Class A and Class B kits, cabinets and refill packs, burn, eye and bleeding-control kits.", "first-aid", "6545", "423450"),

    ("alkaline-lithium", "batteries-lighting", "Disposable Batteries", "Alkaline and lithium cells in common sizes.", "battery", "6135", "423610"),
    ("rechargeable", "batteries-lighting", "Rechargeable Batteries & Chargers", "NiMH cells, chargers and sealed lead-acid batteries.", "battery", "6140", "423610"),
    ("led-lamps", "batteries-lighting", "LED Lamps & Tubes", "LED bulbs, reflector lamps and linear tubes.", "bulb", "6240", "423610"),
    ("fixtures", "batteries-lighting", "Fixtures & Flashlights", "Panels, high bays, exit signs and portable lighting.", "flashlight", "6210", "423610"),
    ("cords-power", "batteries-lighting", "Cords & Surge Protection", "Extension cords and power strips.", "plug", "6150", "423610"),

    ("wrenches-sockets", "tools", "Wrenches & Sockets", "Combination, adjustable and pipe wrenches, sockets and hex keys.", "wrench", "5120", "423710"),
    ("screwdrivers-pliers", "tools", "Screwdrivers & Pliers", "Screwdrivers, nut drivers, pliers and cutters.", "pliers", "5120", "423710"),
    ("hammers-striking", "tools", "Hammers & Striking Tools", "Claw, ball-peen, sledge and rubber hammers.", "hammer", "5120", "423710"),
    ("measuring-cutting", "tools", "Measuring & Cutting", "Tape measures, levels, knives, saws and blades.", "tape-measure", "5120", "423710"),
    ("tool-sets", "tools", "Tool Sets & Storage", "Mechanic and household tool sets, tool boxes and bags.", "screwdriver", "5180", "423710"),
    ("shop-consumables", "tools", "Shop Consumables & Ladders", "Lubricants, sandpaper, cable ties, ladders and fasteners.", "ladder", "5120", "423710"),

    ("disposables", "foodservice", "Disposable Tableware", "Cups, lids, plates, bowls and cutlery.", "cup", "7350", "424130"),
    ("food-wraps", "foodservice", "Containers, Foil & Wraps", "Takeout containers, foil, film and food-handling protection.", "utensils", "7350", "424130"),

    ("dog-food", "animal", "Dog Food & Treats", "Maintenance dog food and treats for working dogs.", "food", "8710", "424590"),
    ("kennel", "animal", "Kennel & Handler Supplies", "Bowls, leashes, collars, waste bags and kennel cleaning items.", "paw", "4240", "424990"),
]
SUBMAP = {s[0]: s for s in SUBS}

ITEMS = []
_ids = set()


def slug(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:90]


def I(sub, name, specs, unit, pack, kw, psc=None, naics=None, epa=False, ao=False, sds=False, brands=None):
    s = SUBMAP[sub]
    it = {
        "id": None, "category": s[1], "subcategory": sub, "name": name,
        "specs": specs, "unit": unit, "pack": pack,
        "keywords": kw, "psc": psc or s[5], "naics": naics or s[6],
    }
    if epa: it["epa_cpg"] = True
    if ao: it["abilityone_note"] = True
    if sds: it["sds"] = True
    if brands: it["common_brands"] = brands
    for k in ("image", "mfr", "mfr_part", "price", "distributor_sku"):
        it[k] = None
    i = slug(name)
    base, n = i, 2
    while i in _ids:
        i = f"{base}-{n}"; n += 1
    _ids.add(i)
    it["id"] = i
    ITEMS.append(it)
    return it


BR_TOWEL = ["Georgia-Pacific", "Kimberly-Clark", "Tork"]
BR_TISSUE = ["Scott", "Georgia-Pacific", "Tork", "Kimberly-Clark"]

# ---------------------------------------------------------------- PAPER TOWELS
for nm, w, ln, core, col, cs, ctp in [
    ("Hardwound roll towel, 7.875 in x 800 ft, natural, 1.5 in core, 6 rolls/case", 7.875, 800, 1.5, "natural", 6, 1),
    ("Hardwound roll towel, 7.875 in x 800 ft, white, 1.5 in core, 6 rolls/case", 7.875, 800, 1.5, "white", 6, 1),
    ("Hardwound roll towel, 8 in x 800 ft, natural, 1.5 in core, 6 rolls/case", 8, 800, 1.5, "natural", 6, 1),
    ("Hardwound roll towel, 8 in x 800 ft, white, 1.5 in core, 6 rolls/case", 8, 800, 1.5, "white", 6, 1),
    ("Hardwound roll towel, 8 in x 600 ft, natural, 1.5 in core, 12 rolls/case", 8, 600, 1.5, "natural", 12, 1),
    ("Hardwound roll towel, 8 in x 350 ft, white, 1.5 in core, 12 rolls/case", 8, 350, 1.5, "white", 12, 1),
    ("Hardwound roll towel, 8 in x 425 ft, natural, 1.5 in core, 12 rolls/case", 8, 425, 1.5, "natural", 12, 1),
    ("High-capacity touchless roll towel, 7.875 in x 1,000 ft, white, 2 in core, 6 rolls/case", 7.875, 1000, 2, "white", 6, 1),
    ("High-capacity touchless roll towel, 7.875 in x 1,000 ft, natural, 2 in core, 6 rolls/case", 7.875, 1000, 2, "natural", 6, 1),
    ("High-capacity touchless roll towel, 8 in x 800 ft, brown, 1.9 in core, 6 rolls/case", 8, 800, 1.9, "brown", 6, 1),
]:
    I("paper-towels", nm, {"format": "hardwound roll", "ply": 1, "roll_width_in": w, "roll_length_ft": ln,
                          "core_in": core, "color": col, "case_pack": cs, "dispenser": "touchless" if "touchless" in nm else "manual or auto-cut"},
      "CS", f"{cs} rolls/case", ["TOWEL,PAPER", "TOWEL,PAPER,ROLL", "roll towel", "hardwound towel", "hard roll towel", "restroom towel",
                                 "touchless towel", "auto-cut towel"], epa=True, brands=BR_TOWEL)

for nm, col, ps, cs in [("white", "white", 250, 16), ("natural", "natural", 250, 16)]:
    I("paper-towels", f"Multifold towel, 9.2 in x 9.4 in, {nm}, 250 sheets/pack, 16 packs/case",
      {"format": "multifold", "ply": 1, "sheet_size_in": "9.2 x 9.4", "sheets_per_pack": ps, "packs_per_case": cs, "color": col, "case_pack": cs * ps},
      "CS", "16 packs/case", ["TOWEL,PAPER", "TOWEL,PAPER,FOLDED", "multi-fold towel", "multifold", "M-fold", "folded paper towel"], epa=True, brands=BR_TOWEL)
I("paper-towels", "Multifold towel, 9.2 in x 9.4 in, white, 334 sheets/pack, 12 packs/case",
  {"format": "multifold", "ply": 1, "sheet_size_in": "9.2 x 9.4", "sheets_per_pack": 334, "packs_per_case": 12, "color": "white", "case_pack": 4008},
  "CS", "12 packs/case", ["TOWEL,PAPER", "multi-fold towel", "multifold"], epa=True, brands=BR_TOWEL)
for col in ("white", "natural"):
    I("paper-towels", f"C-fold towel, 10.1 in x 13.2 in, {col}, 200 sheets/pack, 12 packs/case",
      {"format": "C-fold", "ply": 1, "sheet_size_in": "10.1 x 13.2", "sheets_per_pack": 200, "packs_per_case": 12, "color": col, "case_pack": 2400},
      "CS", "12 packs/case", ["TOWEL,PAPER", "TOWEL,PAPER,FOLDED", "C fold", "c-fold towel", "folded towel", "C fold hand towel"], epa=True, brands=BR_TOWEL)
I("paper-towels", "C-fold towel, 10.1 in x 13.2 in, white, 2-ply, 120 sheets/pack, 12 packs/case",
  {"format": "C-fold", "ply": 2, "sheet_size_in": "10.1 x 13.2", "sheets_per_pack": 120, "packs_per_case": 12, "color": "white", "case_pack": 1440},
  "CS", "12 packs/case", ["TOWEL,PAPER", "C fold", "2-ply C-fold"], epa=True, brands=BR_TOWEL)
for col in ("white", "natural"):
    I("paper-towels", f"Singlefold towel, 9.3 in x 10.5 in, {col}, 250 sheets/pack, 16 packs/case",
      {"format": "singlefold", "ply": 1, "sheet_size_in": "9.3 x 10.5", "sheets_per_pack": 250, "packs_per_case": 16, "color": col, "case_pack": 4000},
      "CS", "16 packs/case", ["TOWEL,PAPER", "TOWEL,PAPER,FOLDED", "single fold", "single-fold towel", "singlefold", "S-fold"], epa=True, brands=BR_TOWEL)
for ply, sh in [(1, 600), (2, 500)]:
    I("paper-towels", f"Center-pull towel, {ply}-ply, 7.6 in x 10 in, white, {sh} sheets/roll, 6 rolls/case",
      {"format": "center-pull roll", "ply": ply, "sheet_size_in": "7.6 x 10", "sheets_per_roll": sh, "color": "white", "case_pack": 6},
      "CS", "6 rolls/case", ["TOWEL,PAPER", "TOWEL,PAPER,ROLL", "center pull", "centerpull towel", "center-feed towel", "controlled-use towel"], epa=True, brands=BR_TOWEL)
for ply, sh, cs in [(2, 85, 30), (2, 128, 12)]:
    I("paper-towels", f"Kitchen roll towel, {ply}-ply, 11 in x 6 in sheets, {sh} sheets/roll, {cs} rolls/case",
      {"format": "kitchen roll (perforated)", "ply": ply, "sheet_size_in": "11 x 6", "sheets_per_roll": sh, "color": "white", "case_pack": cs},
      "CS", f"{cs} rolls/case", ["TOWEL,PAPER", "TOWEL,PAPER,ROLL", "kitchen towel", "household roll towel", "paper towel roll", "kitchen roll"], epa=True,
      brands=["Bounty", "Brawny", "Scott", "Viva"])
I("paper-towels", "Kitchen roll towel, 2-ply, 11 in x 6 in sheets, 85 sheets/roll, 30 rolls/case, select-a-size half sheet",
  {"format": "kitchen roll (perforated)", "ply": 2, "sheet_size_in": "11 x 6 (half sheets)", "sheets_per_roll": 85, "color": "white", "case_pack": 30},
  "CS", "30 rolls/case", ["TOWEL,PAPER", "paper towel roll", "kitchen roll"], epa=True, brands=["Bounty", "Brawny", "Scott", "Viva"])
I("paper-towels", "Dispenser-fed shop towel, heavy-duty, blue, roll, 55 sheets/roll, 30 rolls/case",
  {"format": "shop towel roll", "ply": 1, "sheets_per_roll": 55, "color": "blue", "case_pack": 30, "use": "shop and automotive"},
  "CS", "30 rolls/case", ["TOWEL,SHOP", "shop towels", "blue shop towel", "wiper roll", "TOWEL,PAPER"], epa=True, brands=["Scott", "Kimberly-Clark"])

# ---------------------------------------------------------------- TOILET TISSUE
for ply, sh, cs, col in [(2, 500, 96, "white"), (2, 400, 96, "white"), (2, 500, 80, "white"), (1, 1000, 96, "white"),
                         (1, 1210, 96, "white"), (2, 550, 80, "white")]:
    I("toilet-tissue", f"Standard bath tissue, {ply}-ply, {sh} sheets/roll, {cs} rolls/case",
      {"format": "standard roll", "ply": ply, "sheets_per_roll": sh, "sheet_size_in": "4.5 x 4", "core_in": 1.6, "color": col, "case_pack": cs,
       "septic_safe": True},
      "CS", f"{cs} rolls/case", ["TISSUE,TOILET", "toilet paper", "bath tissue", "bathroom tissue", "TP", "toilet roll", "standard roll"], epa=True, brands=BR_TISSUE)
for ply, w, ln, cs in [(2, 3.3, 1000, 12), (2, 3.5, 750, 12), (1, 3.5, 2000, 12), (2, 3.5, 1000, 12)]:
    I("toilet-tissue", f"Jumbo roll (JRT) bath tissue, {ply}-ply, {w} in x {ln:,} ft, 9 in diameter, {cs} rolls/case",
      {"format": "jumbo roll (JRT)", "ply": ply, "roll_width_in": w, "roll_length_ft": ln, "roll_diameter_in": 9, "core_in": 3.3, "color": "white", "case_pack": cs},
      "CS", f"{cs} rolls/case", ["TISSUE,TOILET", "JRT", "jumbo roll tissue", "jumbo toilet tissue", "jumbo bath tissue", "9 inch jumbo"], epa=True, brands=BR_TISSUE)
I("toilet-tissue", "Jumbo roll (JRT) bath tissue, 2-ply, 3.5 in x 1,000 ft, 10 in diameter, 12 rolls/case",
  {"format": "jumbo roll (JRT)", "ply": 2, "roll_width_in": 3.5, "roll_length_ft": 1000, "roll_diameter_in": 10, "core_in": 3.3, "color": "white", "case_pack": 12},
  "CS", "12 rolls/case", ["TISSUE,TOILET", "JRT", "10 inch jumbo"], epa=True, brands=BR_TISSUE)
for ply, sh, cs in [(2, 1000, 36), (1, 1500, 36), (2, 1600, 18)]:
    I("toilet-tissue", f"Coreless high-capacity bath tissue, {ply}-ply, {sh:,} sheets/roll, {cs} rolls/case",
      {"format": "coreless high-capacity", "ply": ply, "sheets_per_roll": sh, "core_in": 0, "color": "white", "case_pack": cs},
      "CS", f"{cs} rolls/case", ["TISSUE,TOILET", "coreless tissue", "coreless toilet paper", "high capacity tissue", "dispenser tissue"], epa=True, brands=BR_TISSUE)
for ply, sh, cs in [(2, 250, 36), (1, 500, 36)]:
    I("toilet-tissue", f"Interfold dispenser bath tissue, {ply}-ply, {sh} sheets/pack, {cs} packs/case",
      {"format": "interfolded sheets", "ply": ply, "sheets_per_pack": sh, "color": "white", "case_pack": cs},
      "CS", f"{cs} packs/case", ["TISSUE,TOILET", "interfold", "two-way tissue", "single sheet dispenser tissue"], epa=True, brands=BR_TISSUE)
for cs in (24, 48):
    I("toilet-tissue", f"Household bath tissue, 2-ply, mega roll, {cs} rolls/pack",
      {"format": "household roll", "ply": 2, "sheets_per_roll": 330 if cs == 24 else 244, "color": "white", "case_pack": cs},
      "PK", f"{cs} rolls/pack", ["TISSUE,TOILET", "bath tissue", "toilet paper", "mega roll"], epa=True, brands=["Charmin", "Cottonelle", "Angel Soft", "Quilted Northern"])
I("toilet-tissue", "Bath tissue, 2-ply, 500 sheets/roll, recycled, 96 rolls/case, 100% recycled fiber",
  {"format": "standard roll", "ply": 2, "sheets_per_roll": 500, "core_in": 1.6, "color": "white", "case_pack": 96, "recycled_content": "100% recycled fiber, min. 40% post-consumer typical"},
  "CS", "96 rolls/case", ["TISSUE,TOILET", "recycled toilet paper", "green seal tissue"], epa=True, brands=BR_TISSUE)

# ---------------------------------------------------------------- FACIAL / NAPKINS / SEAT COVERS
for nm, sh, cs, fm in [("flat box", 100, 30, "flat box"), ("flat box", 100, 36, "flat box"), ("flat box", 125, 48, "flat box"),
                       ("pop-up box", 100, 36, "pop-up (upright) box"), ("cube box", 85, 36, "cube box")]:
    I("facial-napkins", f"Facial tissue, 2-ply, {fm}, {sh} sheets/box, {cs} boxes/case",
      {"format": fm, "ply": 2, "sheets_per_box": sh, "color": "white", "case_pack": cs},
      "CS", f"{cs} boxes/case", ["TISSUE,FACIAL", "facial tissue", "Kleenex", "tissue box", "face tissue"], epa=True, brands=["Kleenex", "Puffs", "Scott"])
I("facial-napkins", "Pocket facial tissue, 3-ply, 10 tissues/pack, 36 packs/case",
  {"format": "pocket pack", "ply": 3, "sheets_per_pack": 10, "case_pack": 36}, "CS", "36 packs/case", ["TISSUE,FACIAL", "pocket tissue", "travel tissue"], epa=True, brands=["Kleenex", "Puffs"])
for nm, ply, sz, per_pk, pk, extra in [
    ("Dispenser napkin", 1, "6.5 x 9.75 in", 500, 12, "interfolded, white"),
    ("Dispenser napkin", 1, "7 x 13 in", 250, 24, "interfolded, white"),
    ("Dispenser napkin", 1, "6.5 x 9.75 in", 750, 12, "interfolded, natural"),
    ("Luncheon napkin", 1, "11.5 x 11.5 in, 1/4 fold", 400, 12, "white"),
    ("Luncheon napkin", 2, "13 x 13 in, 1/4 fold", 100, 100, "white"),
    ("Dinner napkin", 2, "15 x 17 in, 1/8 fold", 125, 20, "white"),
    ("Dinner napkin", 3, "15 x 17 in, 1/8 fold", 100, 20, "white, 3-ply"),
    ("Beverage napkin", 1, "9.5 x 9.5 in, 1/4 fold", 500, 8, "white"),
    ("Beverage napkin", 2, "9.5 x 9.5 in, 1/4 fold", 250, 8, "white, 2-ply"),
]:
    I("facial-napkins", f"{nm}, {ply}-ply, {sz}, {extra}, {per_pk} per pack, {pk} packs/case",
      {"format": nm.lower(), "ply": ply, "napkin_size": sz, "napkins_per_pack": per_pk, "packs_per_case": pk, "color": extra.split(",")[-1].strip() if "natural" in extra or "white" in extra else "white"},
      "CS", f"{pk} packs/case", ["NAPKIN,PAPER", "napkins", "paper napkins", "table napkin", "dinner napkin", "dispenser napkin"], psc="7350", epa=True, brands=["Dixie", "Georgia-Pacific", "Tork", "Hoffmaster"])
for fm, cs in [("1/2 fold", 2500), ("1/2 fold", 5000), ("1/4 fold", 5000)]:
    I("facial-napkins", f"Toilet seat covers, {fm}, flushable, {cs:,}/case",
      {"format": fm, "size_in": "14.5 x 16.5", "flushable": True, "septic_safe": True, "case_pack": cs},
      "CS", f"{cs:,}/case", ["COVER,TOILET SEAT", "seat covers", "toilet seat cover", "sanitary seat cover"], epa=True, brands=["Georgia-Pacific", "Tork"])

# ---------------------------------------------------------------- DISPENSERS
for nm, fmt, feat, mat, colr in [
    ("Roll towel dispenser, hardwound, manual, for 8 in rolls, wall-mount", "hardwound roll", "manual lever or push", "plastic", "white or smoke"),
    ("Roll towel dispenser, hardwound, touchless auto-cut, for 8 in rolls, battery", "hardwound roll", "touchless sensor, battery powered", "plastic", "white or smoke"),
    ("Roll towel dispenser, high-capacity touchless, for 8 in x 1,000 ft rolls", "high-capacity roll", "touchless sensor", "plastic", "white or black"),
    ("Multifold / C-fold towel dispenser, wall-mount", "multifold and C-fold", "manual", "plastic", "white or smoke"),
    ("Multifold / C-fold towel dispenser, wall-mount, stainless steel", "multifold and C-fold", "manual", "stainless steel", "stainless"),
    ("Center-pull towel dispenser, wall-mount", "center-pull roll", "manual", "plastic", "white or smoke"),
    ("Bath tissue dispenser, 2-roll standard, wall-mount", "standard roll, 2 roll", "manual", "plastic", "white, smoke or black"),
    ("Bath tissue dispenser, jumbo roll (JRT), single, wall-mount", "9 in JRT", "manual", "plastic", "white or smoke"),
    ("Bath tissue dispenser, jumbo roll (JRT), twin, wall-mount", "9 in JRT x 2", "manual", "plastic", "white or smoke"),
    ("Bath tissue dispenser, coreless high-capacity, 2-roll", "coreless", "manual", "plastic", "white or smoke"),
    ("Toilet seat cover dispenser, wall-mount, half-fold", "1/2 fold covers", "manual", "plastic", "white or smoke"),
    ("Facial tissue dispenser, wall-mount, flat box", "flat box", "manual", "metal or plastic", "white or stainless"),
]:
    I("dispensers", nm, {"supplies": fmt, "operation": feat, "material": mat, "color": colr, "mount": "wall"}, "EA", "1 each",
      ["DISPENSER,TOWEL" if "towel" in nm else "DISPENSER,TOILET TISSUE", "towel dispenser" if "towel" in nm else "tissue dispenser", "restroom dispenser", "paper dispenser"],
      brands=["Georgia-Pacific", "Kimberly-Clark", "Tork", "San Jamar"])
for nm, vol, kind in [("Soap dispenser, manual push, refillable, 1,000 mL, wall-mount", "1000 mL", "liquid"),
                      ("Soap dispenser, manual push, refillable, 1,200 mL, wall-mount", "1200 mL", "liquid"),
                      ("Soap dispenser, touchless, battery, 1,000 mL cartridge, wall-mount", "1000 mL", "foam or liquid"),
                      ("Hand sanitizer dispenser, manual, 1,000 mL cartridge, wall-mount", "1000 mL", "gel"),
                      ("Hand sanitizer stand, touchless floor-standing with drip tray", "1000 mL", "gel")]:
    I("dispensers", nm, {"capacity": vol, "supplies": kind, "mount": "wall" if "stand" not in nm else "floor", "color": "white or black"},
      "EA", "1 each", ["DISPENSER,SOAP", "soap dispenser", "sanitizer dispenser", "hand soap dispenser"],
      brands=["GOJO", "Georgia-Pacific", "Kimberly-Clark", "Tork"])

# ---------------------------------------------------------------- TRASH LINERS
liners = [
    # (size, gal, material, gauge, color, qty/case, use)
    ("24 x 23 in", "7-10", "HDPE", "6 micron", "natural", 1000, "high-density"),
    ("24 x 24 in", "7-10", "HDPE", "8 micron", "natural", 1000, "high-density"),
    ("24 x 33 in", "12-16", "HDPE", "8 micron", "natural", 1000, "high-density"),
    ("24 x 33 in", "12-16", "HDPE", "11 micron", "black", 500, "high-density"),
    ("24 x 33 in", "12-16", "LLDPE", "0.7 mil", "black", 500, "low-density"),
    ("30 x 37 in", "20-30", "HDPE", "10 micron", "natural", 500, "high-density"),
    ("30 x 37 in", "20-30", "HDPE", "16 micron", "black", 250, "high-density"),
    ("30 x 37 in", "20-30", "LLDPE", "1.0 mil", "black", 250, "low-density"),
    ("33 x 39 in", "30-33", "HDPE", "16 micron", "black", 250, "high-density"),
    ("33 x 39 in", "30-33", "LLDPE", "1.2 mil", "black", 150, "low-density"),
    ("33 x 39 in", "30-33", "LLDPE", "1.5 mil", "black", 150, "low-density"),
    ("33 x 39 in", "30-33", "LLDPE", "1.5 mil", "clear", 150, "low-density"),
    ("33 x 40 in", "33", "LLDPE", "2.0 mil", "black", 100, "low-density, extra heavy"),
    ("38 x 58 in", "55-60", "HDPE", "22 micron", "black", 100, "high-density"),
    ("38 x 58 in", "55-60", "LLDPE", "1.5 mil", "black", 100, "low-density"),
    ("38 x 58 in", "55-60", "LLDPE", "2.0 mil", "black", 100, "low-density, extra heavy"),
    ("38 x 58 in", "55-60", "LLDPE", "1.5 mil", "clear", 100, "low-density"),
    ("40 x 46 in", "40-45", "LLDPE", "1.5 mil", "black", 100, "low-density"),
    ("40 x 46 in", "40-45", "HDPE", "19 micron", "black", 150, "high-density"),
    ("40 x 48 in", "40-45", "LLDPE", "1.3 mil", "black", 100, "low-density"),
    ("40 x 48 in", "40-45", "LLDPE", "2.0 mil", "black", 100, "low-density, extra heavy"),
    ("43 x 47 in", "56", "LLDPE", "1.5 mil", "black", 100, "low-density"),
    ("43 x 47 in", "56", "HDPE", "22 micron", "black", 100, "high-density"),
    ("33 x 48 in", "42", "LLDPE", "3.0 mil", "black", 20, "contractor"),
    ("33 x 48 in", "42", "LLDPE", "3.0 mil", "clear", 20, "contractor"),
]
for size, gal, mat, gauge, col, q, use in liners:
    I("trash-liners", f"Trash liner, {size}, {gal} gal, {gauge}, {col}, {q}/case",
      {"size_in": size.replace(" in", ""), "capacity_gal": gal, "material": mat, "gauge": gauge, "color": col, "case_pack": q, "style": "flat-pack / star seal" if mat == "HDPE" else "flat-pack, star seal", "type": use},
      "CS", f"{q}/case", ["BAG,PLASTIC", "BAG,REFUSE", "can liner", "trash bag", "garbage bag", "refuse bag", "trash can liner", "liner"],
      epa=True, ao=(size in ("33 x 39 in", "38 x 58 in") and mat == "LLDPE"), brands=["Hefty", "Glad", "Berry"] if q != 20 else ["Hefty", "Glad"])
for gal, sz, gauge, q in [(13, "24 x 27.4 in", "0.9 mil", 200), (30, "30 x 33 in", "1.0 mil", 100), (33, "33 x 39 in", "1.2 mil", 100)]:
    I("trash-liners", f"Drawstring trash bag, {gal} gal, {sz}, {gauge}, white, {q}/case",
      {"size_in": sz.replace(" in", ""), "capacity_gal": gal, "material": "LLDPE", "gauge": gauge, "color": "white", "closure": "drawstring", "case_pack": q},
      "CS", f"{q}/case", ["BAG,PLASTIC", "drawstring bag", "kitchen bag", "tall kitchen bag", "trash bag"], epa=True, brands=["Hefty", "Glad"])
I("trash-liners", "Biohazard bag, 33 x 39 in, 1.3 mil, red, 150/case, labeled",
  {"size_in": "33 x 39", "capacity_gal": "30-33", "material": "LLDPE", "gauge": "1.3 mil", "color": "red", "label": "biohazard symbol", "case_pack": 150},
  "CS", "150/case", ["BAG,BIOHAZARD", "red bag", "infectious waste bag", "medical waste bag"], psc="6530", naics="423450", brands=["Medline"])
I("trash-liners", "Compostable trash liner, 33 gal, 33 x 39 in, 0.85 mil, green, 100/case",
  {"size_in": "33 x 39", "capacity_gal": 33, "material": "compostable resin", "gauge": "0.85 mil", "color": "green", "standard": "ASTM D6400", "case_pack": 100},
  "CS", "100/case", ["BAG,COMPOSTABLE", "compost liner", "biodegradable bag"])
I("trash-liners", "Recycling bag, 33 x 39 in, 1.2 mil, clear, blue, 150/case",
  {"size_in": "33 x 39", "capacity_gal": "30-33", "material": "LLDPE", "gauge": "1.2 mil", "color": "clear blue", "case_pack": 150},
  "CS", "150/case", ["BAG,PLASTIC", "recycling liner", "blue recycling bag"], epa=True)

# ---------------------------------------------------------------- CHEMICALS
S = dict(sds=True)
chem = [
    ("Neutral floor cleaner, concentrate, 1 gal, 4 bottles/case", "neutral pH floor cleaner", "concentrate", "1 gal", 4, ["CLEANER,FLOOR", "floor cleaner", "neutral cleaner", "damp mop cleaner"], ["Ecolab", "Zep", "Spartan"]),
    ("Neutral floor cleaner, concentrate, 5 gal pail", "neutral pH floor cleaner", "concentrate", "5 gal", 1, ["CLEANER,FLOOR", "floor cleaner"], ["Ecolab", "Zep"]),
    ("All-purpose cleaner, ready-to-use, 32 oz trigger spray, 12/case", "all-purpose cleaner", "ready-to-use", "32 oz", 12, ["CLEANER,ALL PURPOSE", "all purpose cleaner", "multi-surface cleaner", "APC"], ["Simple Green", "Fantastik", "Spic and Span"]),
    ("All-purpose cleaner, concentrate, 1 gal, 4 bottles/case", "all-purpose cleaner", "concentrate", "1 gal", 4, ["CLEANER,ALL PURPOSE", "all purpose cleaner"], ["Simple Green", "Pine-Sol", "Zep"]),
    ("Pine-scented multi-surface cleaner, 144 oz, 3 bottles/case", "pine cleaner", "ready-to-use / dilutable", "144 oz", 3, ["CLEANER,PINE", "pine cleaner"], ["Pine-Sol"]),
    ("Glass cleaner, ready-to-use, 32 oz trigger spray, 12/case, ammonia-free", "glass cleaner", "ready-to-use", "32 oz", 12, ["CLEANER,GLASS", "window cleaner", "glass cleaner"], ["Windex"]),
    ("Glass cleaner, 1 gal refill, 4/case", "glass cleaner", "ready-to-use", "1 gal", 4, ["CLEANER,GLASS", "window cleaner"], ["Windex"]),
    ("Disinfectant spray, aerosol, 19 oz, 12/case, EPA-registered", "disinfectant spray", "aerosol", "19 oz", 12, ["DISINFECTANT", "disinfectant spray", "aerosol disinfectant"], ["Lysol", "Clorox"]),
    ("Disinfectant cleaner, quaternary, concentrate, 1 gal, 4/case, EPA-registered", "disinfectant cleaner (quat)", "concentrate", "1 gal", 4, ["DISINFECTANT", "disinfectant", "quat disinfectant", "germicide"], ["Ecolab", "Spartan", "Zep"]),
    ("Disinfectant cleaner, ready-to-use, 32 oz trigger spray, 12/case, EPA-registered", "disinfectant cleaner", "ready-to-use", "32 oz", 12, ["DISINFECTANT", "disinfectant cleaner", "sanitizing spray"], ["Lysol", "Clorox"]),
    ("Disinfecting wipes, 75 count canister, 6/case, EPA-registered", "disinfecting wipes", "wipes", "75 ct canister", 6, ["WIPES,DISINFECTING", "disinfecting wipes", "Clorox wipes", "surface wipes"], ["Clorox", "Lysol"]),
    ("Disinfecting wipes, 160 count bucket, 6/case, EPA-registered", "disinfecting wipes", "wipes", "160 ct bucket", 6, ["WIPES,DISINFECTING", "disinfecting wipes"], ["Clorox", "Lysol"]),
    ("Liquid bleach, sodium hypochlorite 5-8 percent, 1 gal, 6/case", "bleach", "liquid", "1 gal", 6, ["BLEACH", "chlorine bleach", "sodium hypochlorite"], ["Clorox"]),
    ("Liquid bleach, sodium hypochlorite 5-8 percent, 121 oz, 3/case, germicidal", "bleach", "liquid", "121 oz", 3, ["BLEACH", "germicidal bleach"], ["Clorox"]),
    ("Restroom cleaner, acid-based bowl and bathroom cleaner, 32 oz, 12/case", "bowl and restroom cleaner", "ready-to-use, acid", "32 oz", 12, ["CLEANER,TOILET BOWL", "bowl cleaner", "toilet bowl cleaner", "restroom cleaner"], ["Lysol", "Clorox"]),
    ("Restroom cleaner, non-acid, disinfecting, 1 gal, 4/case", "restroom cleaner", "concentrate, non-acid", "1 gal", 4, ["CLEANER,RESTROOM", "restroom cleaner", "washroom cleaner"], ["Ecolab", "Spartan"]),
    ("Tub and tile cleaner, 32 oz trigger spray, 12/case", "tub and tile cleaner", "ready-to-use", "32 oz", 12, ["CLEANER,TILE", "tile cleaner", "shower cleaner", "soap scum remover"], ["Scrubbing Bubbles", "Lysol"]),
    ("Heavy-duty degreaser, concentrate, 1 gal, 4/case", "degreaser", "concentrate, alkaline", "1 gal", 4, ["DEGREASER", "CLEANING COMPOUND", "heavy duty degreaser", "grease cutter"], ["Zep", "Simple Green", "Purple Power"]),
    ("Heavy-duty degreaser, ready-to-use, 32 oz trigger spray, 12/case", "degreaser", "ready-to-use", "32 oz", 12, ["DEGREASER", "kitchen degreaser"], ["Zep", "Simple Green"]),
    ("Citrus adhesive and residue remover, 8 oz, 12/case", "adhesive remover", "citrus solvent", "8 oz", 12, ["REMOVER,ADHESIVE", "adhesive remover", "sticker remover", "label remover"], ["Goo Gone"]),
    ("Graffiti remover, aerosol or liquid, 1 qt", "graffiti remover", "solvent", "1 qt", 1, ["REMOVER,PAINT", "graffiti remover"], []),
    ("Floor stripper, concentrate, 1 gal, 4/case", "floor stripper", "concentrate", "1 gal", 4, ["STRIPPER,FLOOR", "floor stripper", "wax remover", "finish remover"], ["Ecolab", "Spartan"]),
    ("Floor finish, high-gloss polymer, 5 gal pail", "floor finish", "ready-to-use", "5 gal", 1, ["FINISH,FLOOR", "floor finish", "floor wax", "floor polish"], ["Ecolab", "Spartan"]),
    ("Floor sealer, acrylic, 5 gal pail", "floor sealer", "ready-to-use", "5 gal", 1, ["SEALER,FLOOR", "floor sealer"], ["Ecolab", "Spartan"]),
    ("Carpet extraction cleaner, concentrate, 1 gal, 4/case", "carpet cleaner", "concentrate", "1 gal", 4, ["CLEANER,CARPET", "carpet shampoo", "extraction cleaner"], ["Bissell", "Hoover"]),
    ("Carpet spot remover, aerosol, 14-22 oz, 12/case", "carpet spotter", "aerosol", "14-22 oz", 12, ["CLEANER,CARPET", "carpet spot remover", "spotter"], ["Resolve"]),
    ("Stainless steel cleaner and polish, aerosol, 17 oz, 12/case", "stainless polish", "aerosol", "17 oz", 12, ["POLISH,METAL", "stainless steel cleaner", "stainless polish"], ["Zep", "Weiman"]),
    ("Furniture polish, aerosol, 14 oz, 12/case", "furniture polish", "aerosol", "14 oz", 12, ["POLISH,FURNITURE", "furniture polish", "wood polish", "dusting spray"], ["Pledge"]),
    ("Drain opener, liquid, 1 qt, 12/case", "drain opener", "liquid", "1 qt", 12, ["DRAIN OPENER", "drain cleaner", "drain opener"], ["Liquid-Plumr", "Drano"]),
    ("Enzyme odor eliminator, concentrate, 1 gal, 4/case", "odor eliminator", "concentrate, enzyme", "1 gal", 4, ["DEODORIZER", "odor eliminator", "enzyme cleaner", "urine odor remover"], ["Nature's Miracle", "Zep"]),
    ("Air freshener, aerosol, 9-10 oz, 12/case", "air freshener", "aerosol", "9-10 oz", 12, ["DEODORANT,AIR", "air freshener", "room deodorizer"], ["Glade", "Febreze", "Lysol"]),
    ("Urinal screen, deodorizing, 12/case", "urinal screen", "solid", "1 each", 12, ["DEODORIZER,URINAL", "urinal screen", "urinal block"], []),
    ("Oven and grill cleaner, aerosol, 19-20 oz, 6/case", "oven cleaner", "aerosol", "19-20 oz", 6, ["CLEANER,OVEN", "oven cleaner", "grill cleaner"], ["Easy-Off"]),
    ("Absorbent granules, oil and spill absorbent, 40 lb bag", "sorbent", "granular", "40 lb", 1, ["ABSORBENT,SPILL", "oil dry", "floor dry", "spill absorbent"], ["Oil-Dri"]),
    ("Ice melter, calcium chloride or blend, 50 lb bag", "ice melt", "pellets", "50 lb", 1, ["ICE MELT", "deicer", "rock salt", "snow melt"], ["Morton"]),
    ("Hand cleaner, heavy-duty, pumice, 1 gal pump", "heavy-duty hand cleaner", "gel", "1 gal", 4, ["CLEANER,HAND", "hand cleaner", "mechanic's hand soap", "grease hand cleaner"], ["GOJO", "Fast Orange"]),
]
for nm, typ, form, size, cs, kw, br in chem:
    reg = "EPA-registered" in nm
    sp = {"product_type": typ, "form": form, "container_size": size, "case_pack": cs}
    if reg: sp["epa_registered"] = True
    I("chemicals", nm, sp, "CS", f"{cs}/case" if cs > 1 else "1 each", kw + ["cleaner", "cleaning chemical"], sds=True, brands=br or None,
      ao=(typ in ("glass cleaner",)))

# ---------------------------------------------------------------- WINTER (added 12-11: buyers order these Dec-Feb)
for nm, typ, form, kw, br in [
    ("Ice melter, rock salt (sodium chloride), 50 lb bag", "ice melt", "crystals", ["ICE MELT", "rock salt", "road salt", "deicer"], ["Morton"]),
    ("Ice melter, magnesium chloride, pet and concrete friendlier, 50 lb bag", "ice melt", "pellets", ["ICE MELT", "pet safe ice melt", "magnesium chloride", "deicer"], []),
    ("Ice melter, calcium chloride flake, 50 lb bag", "ice melt", "flake", ["ICE MELT", "calcium chloride", "deicer", "snow melt"], []),
]:
    I("chemicals", nm, {"product_type": typ, "form": form, "container_size": "50 lb", "case_pack": 1}, "CS", "1 each",
      kw + ["winter", "sidewalk", "entrance"], sds=True, brands=br or None)
I("mops-brooms", "Snow shovel, 24 in poly blade, D-grip handle",
  {"type": "snow shovel", "blade": "poly", "blade_width_in": 24, "handle": "D-grip"}, "EA", "1 each",
  ["SHOVEL,SNOW", "snow shovel", "winter", "sidewalk"])
I("mops-brooms", "Snow pusher, 36 in poly blade, steel handle",
  {"type": "snow pusher", "blade": "poly", "blade_width_in": 36}, "EA", "1 each",
  ["SHOVEL,SNOW", "snow pusher", "snow plow shovel", "winter"])
I("mops-brooms", "Ice scraper, 7 in steel blade, long handle",
  {"type": "ice scraper", "blade": "steel", "blade_width_in": 7}, "EA", "1 each",
  ["SCRAPER,ICE", "ice chopper", "sidewalk scraper", "winter"])
I("mops-brooms", "Ice melt spreader, handheld broadcast",
  {"type": "spreader", "capacity": "handheld"}, "EA", "1 each",
  ["SPREADER", "salt spreader", "ice melt spreader", "winter"])
for sz in ("3 x 5 ft", "4 x 6 ft", "3 x 10 ft"):
    I("floor-care", f"Entrance mat, scraper/wiper carpet, {sz}, vinyl backing",
      {"type": "entrance mat", "surface": "scraper/wiper carpet", "size": sz, "backing": "vinyl"}, "EA", "1 each",
      ["MAT,FLOOR", "entrance mat", "walk-off mat", "door mat", "winter"])

# ---------------------------------------------------------------- MOPS / BROOMS
for nm, kind, fib, wt, sz, extra in [
    ("Wet mop head, cut-end, cotton blend, 16 oz, white, large, 12/case", "cut-end", "cotton/rayon blend", "16 oz", "large", "12"),
    ("Wet mop head, cut-end, cotton blend, 24 oz, white, 12/case", "cut-end", "cotton/rayon blend", "24 oz", "large", "12"),
    ("Wet mop head, cut-end, cotton, 32 oz, white, extra large, 12/case", "cut-end", "cotton", "32 oz", "extra large", "12"),
    ("Wet mop head, looped-end, blend, 20 oz, white, large, 12/case", "looped-end", "cotton/synthetic blend", "20 oz", "large", "12"),
    ("Wet mop head, looped-end, synthetic, 24 oz, white, 5 in headband, 12/case", "looped-end", "synthetic", "24 oz", "large", "12"),
]:
    I("mops-brooms", nm, {"type": kind, "fiber": fib, "weight": wt, "size": sz, "case_pack": 12}, "CS", "12/case",
      ["MOP,WET", "MOPHEAD", "mop head", "string mop", "wet mop"], ao=True, brands=["Rubbermaid", "O-Cedar", "Libman"])
for sz in ("18 in", "24 in"):
    I("mops-brooms", f"Microfiber flat mop pad, {sz}, hook-and-loop, 12/case",
      {"width": sz, "fiber": "microfiber", "attachment": "hook-and-loop", "case_pack": 12}, "CS", "12/case", ["MOP,FLAT", "microfiber mop", "flat mop pad", "mop pad"], brands=["Rubbermaid", "Unger"])
I("mops-brooms", "Flat mop frame and handle, 18 in, aluminum or fiberglass",
  {"width": "18 in", "handle": "aluminum or fiberglass, 54-60 in"}, "EA", "1 each", ["MOP,FLAT", "mop frame", "microfiber mop frame"], brands=["Rubbermaid", "Unger"])
I("mops-brooms", "Mop handle, fiberglass, 60 in, quick-change or threaded",
  {"length_in": 60, "material": "fiberglass", "connection": "threaded or quick-change"}, "EA", "1 each", ["HANDLE,MOP", "mop handle", "mop stick"], ao=True, brands=["Rubbermaid", "Libman"])
for w in (24, 36, 48):
    I("mops-brooms", f"Dust mop head, cotton or synthetic, {w} in x 5 in, launderable",
      {"width_in": w, "depth_in": 5, "fiber": "cotton or synthetic", "launderable": True}, "EA", "1 each", ["MOP,DUST", "dust mop", "dust mop head", "dry mop", "sweeper"], brands=["Rubbermaid", "O-Cedar"])
I("mops-brooms", "Dust mop frame and handle, 36 in, wire frame",
  {"width_in": 36, "type": "wire/clip-on frame"}, "EA", "1 each", ["MOP,DUST", "dust mop frame", "dust mop handle"], brands=["Rubbermaid"])
for nm, w, fib in [("Push broom, 24 in, synthetic bristle, with handle", 24, "synthetic"), ("Push broom, 36 in, synthetic bristle, with handle", 36, "synthetic"),
                   ("Push broom, 18 in, stiff bristle, outdoor, with handle", 18, "stiff synthetic")]:
    I("mops-brooms", nm, {"width_in": w, "bristle": fib, "handle": "wood or steel", "use": "indoor/outdoor"}, "EA", "1 each", ["BROOM,PUSH", "push broom", "floor broom", "shop broom"], ao=True, brands=["Libman", "Rubbermaid"])
I("mops-brooms", "Corn broom, upright, 5 or 6 tie, 56 in",
  {"bristle": "corn", "length_in": 56}, "EA", "1 each", ["BROOM,CORN", "corn broom", "warehouse broom", "kitchen broom"], ao=True, brands=["Libman"])
I("mops-brooms", "Angle broom, synthetic flagged bristle, 48 in",
  {"bristle": "flagged synthetic", "length_in": 48}, "EA", "1 each", ["BROOM,ANGLE", "angle broom", "household broom"], ao=True, brands=["Libman", "O-Cedar"])
I("mops-brooms", "Lobby broom and dustpan set, upright",
  {"type": "upright lobby set"}, "EA", "1 each", ["BROOM,LOBBY", "lobby dust pan", "broom and dustpan", "lobby set"], brands=["Libman", "Rubbermaid"])
I("mops-brooms", "Dustpan, handheld, plastic or metal, 12 in",
  {"width_in": 12, "material": "plastic or metal"}, "EA", "1 each", ["DUSTPAN", "dust pan"], ao=True, brands=["Libman"])
I("mops-brooms", "Toilet bowl brush with holder, plastic",
  {"material": "plastic", "style": "caddy with brush"}, "EA", "1 each", ["BRUSH,TOILET BOWL", "toilet brush", "bowl brush"], ao=True, brands=["Libman", "Rubbermaid"])
I("mops-brooms", "Plunger, rubber force cup, 6 in cup, 18-24 in wood handle",
  {"cup_in": 6, "handle_in": "18-24"}, "EA", "1 each", ["PLUNGER", "toilet plunger", "force cup"], brands=["Korky"])
I("mops-brooms", "Deck scrub brush, 10 in, stiff bristle, threaded handle socket",
  {"width_in": 10, "bristle": "stiff"}, "EA", "1 each", ["BRUSH,SCRUB", "scrub brush", "deck brush"], ao=True, brands=["Libman"])
I("mops-brooms", "Floor squeegee, 18 in, double-foam or rubber blade, with handle",
  {"width_in": 18, "blade": "rubber"}, "EA", "1 each", ["SQUEEGEE", "floor squeegee", "water pusher"], brands=["Unger", "Rubbermaid"])
I("mops-brooms", "Window squeegee, 12 in, with replacement blade",
  {"width_in": 12, "blade": "rubber"}, "EA", "1 each", ["SQUEEGEE", "window squeegee", "glass squeegee"], brands=["Unger"])
I("mops-brooms", "Telescoping extension pole, 6 to 12 ft, threaded tip",
  {"length_ft": "6-12", "tip": "threaded"}, "EA", "1 each", ["POLE,EXTENSION", "extension pole", "telescoping pole"], brands=["Unger"])
I("mops-brooms", "Cobweb duster, lambswool or synthetic, with handle",
  {"fiber": "lambswool or synthetic", "handle": "extendable"}, "EA", "1 each", ["DUSTER", "cobweb brush", "ceiling duster"], brands=["Libman"])

# ---------------------------------------------------------------- FLOOR CARE
for nm, sp in [
    ("Upright vacuum, commercial, 12 to 15 in, bagged, HEPA filtration", {"type": "upright", "width_in": "12-15", "bag": "yes", "filter": "HEPA"}),
    ("Upright vacuum, commercial, 12 to 15 in, bagless", {"type": "upright", "width_in": "12-15", "bag": "no"}),
    ("Backpack vacuum, commercial, 6 qt, HEPA", {"type": "backpack", "capacity_qt": 6, "filter": "HEPA"}),
    ("Backpack vacuum, commercial, 10 qt, HEPA", {"type": "backpack", "capacity_qt": 10, "filter": "HEPA"}),
    ("Canister vacuum, commercial, 12 to 15 qt, dry", {"type": "canister", "capacity_qt": "12-15"}),
    ("Wet/dry shop vacuum, 12 gal, 5 peak HP", {"type": "wet/dry", "capacity_gal": 12, "peak_hp": 5}),
    ("Wet/dry shop vacuum, 16 gal, 6.5 peak HP", {"type": "wet/dry", "capacity_gal": 16, "peak_hp": 6.5}),
    ("Replacement vacuum bags, upright commercial type, 10 bags/pack", {"type": "bags", "pack": 10}),
]:
    I("floor-care", nm, sp, "EA" if "bags" not in nm else "PK", "1 each" if "bags" not in nm else "10/pack",
      ["VACUUM CLEANER", "vacuum", "sweeper vacuum", "vac"] + (["shop vac"] if "Wet" in nm else []), psc="7910", brands=["Hoover", "Bissell", "Shop-Vac", "Sanitaire", "ProTeam"])
for sz, col, use in [("17 in", "black", "stripping"), ("17 in", "red", "buffing/spray"), ("17 in", "white", "polishing"),
                     ("20 in", "red", "buffing/spray"), ("20 in", "black", "stripping"), ("20 in", "white", "polishing")]:
    I("floor-care", f"Floor machine pad, {sz}, {col}, {use}, 5/case",
      {"diameter": sz, "color": col, "use": use, "case_pack": 5}, "CS", "5/case", ["PAD,FLOOR", "floor pad", "buffer pad", "burnishing pad", "scrub pad"], brands=["3M", "Americo"])
for nm, sp in [
    ("Wet floor caution sign, A-frame, 25 in, yellow", {"height_in": 25, "message": "Caution Wet Floor", "color": "yellow"}),
    ("Entrance floor mat, indoor, 3 ft x 5 ft, nylon, black or gray", {"size_ft": "3 x 5", "material": "nylon/rubber backing"}),
    ("Anti-fatigue mat, 3 ft x 5 ft, 9/16 in thick, black", {"size_ft": "3 x 5", "thickness_in": 0.5625}),
]:
    I("floor-care", nm, sp, "EA", "1 each", ["SIGN,CAUTION", "wet floor sign"] if "sign" in nm else ["MAT,FLOOR", "floor mat", "entrance mat"], psc="7910",
      brands=["Rubbermaid", "Cortina"] if "sign" in nm else ["Wearwell", "Notrax"])

# ---------------------------------------------------------------- CARTS / CONTAINERS
for nm, sp, kw in [
    ("Janitor cart, 3-shelf, with 25 gal vinyl bag, 2 shelves", {"type": "janitor cart", "bag_gal": 25, "shelves": 3}, ["CART,JANITOR", "janitor cart", "housekeeping cart", "custodial cart"]),
    ("Janitor cart, 4-shelf with zippered vinyl bag and lid, 25 gal", {"type": "janitor cart", "bag_gal": 25, "shelves": 4}, ["CART,JANITOR", "janitor cart"]),
    ("Mop bucket, 26 qt, with down-press wringer, yellow", {"capacity_qt": 26, "wringer": "down-press", "color": "yellow"}, ["BUCKET,MOP", "mop bucket", "bucket with wringer"]),
    ("Mop bucket, 35 qt, with side-press wringer, yellow or gray", {"capacity_qt": 35, "wringer": "side-press"}, ["BUCKET,MOP", "mop bucket"]),
    ("Utility bucket, 12 qt, plastic, with handle", {"capacity_qt": 12, "material": "plastic"}, ["BUCKET,UTILITY", "pail"]),
    ("Utility bucket, 32 qt, plastic, with handle", {"capacity_qt": 32, "material": "plastic"}, ["BUCKET,UTILITY", "pail"]),
    ("Trash can, round, 32 gal, plastic, with lid, gray", {"capacity_gal": 32, "shape": "round", "material": "plastic", "lid": "included"}, ["CAN,WASTE", "garbage can", "trash can", "refuse container"]),
    ("Trash can, round, 44 gal, plastic, with lid, gray", {"capacity_gal": 44, "shape": "round", "material": "plastic", "lid": "included"}, ["CAN,WASTE", "garbage can", "trash can"]),
    ("Trash can, round, 55 gal, plastic, with lid, gray", {"capacity_gal": 55, "shape": "round", "material": "plastic", "lid": "included"}, ["CAN,WASTE", "garbage can", "trash can", "barrel"]),
    ("Dolly for 32 to 55 gal round container, plastic", {"fits_gal": "32-55", "casters": 4}, ["DOLLY,CONTAINER", "can dolly", "trash can dolly"]),
    ("Slim trash container, rectangular, 23 gal, gray, recycling", {"capacity_gal": 23, "shape": "slim rectangular", "use": "trash or recycling"}, ["CAN,WASTE", "slim jim", "recycling container", "recycle bin"]),
    ("Step-on can, 12 gal, stainless or plastic", {"capacity_gal": 12, "lid": "foot pedal"}, ["CAN,WASTE", "step can", "pedal trash can"]),
    ("Desk-side wastebasket, 28 qt, rectangular, plastic", {"capacity_qt": 28, "material": "plastic"}, ["BASKET,WASTE", "wastebasket", "office trash can", "desk trash can"]),
]:
    I("carts-containers", nm, sp, "EA", "1 each", kw, brands=["Rubbermaid", "Continental", "Suncast"] if "cart" not in nm.lower() else ["Rubbermaid", "Continental"],
      epa=("Trash can" in nm or "Slim" in nm or "wastebasket" in nm or "recycling" in nm.lower()) and False)

# ---------------------------------------------------------------- CLOTHS / SPONGES
for nm, sp, kw in [
    ("Microfiber cloth, 16 x 16 in, assorted colors, 12/pack", {"size_in": "16 x 16", "material": "microfiber", "pack": 12}, ["CLOTH,CLEANING", "microfiber cloth", "microfiber towel"]),
    ("Microfiber cloth, 12 x 12 in, glass and polish, 12/pack", {"size_in": "12 x 12", "material": "microfiber", "pack": 12}, ["CLOTH,CLEANING", "microfiber"]),
    ("Heavy-duty scouring pad, 6 x 9 in, green, 10/pack", {"size_in": "6 x 9", "grade": "heavy duty", "pack": 10}, ["PAD,SCOURING", "scouring pad", "green pad"]),
    ("Scrub sponge, medium duty, 3 x 4.5 in, 20/case", {"size_in": "3 x 4.5", "type": "scrubber/sponge", "pack": 20}, ["SPONGE", "scrub sponge", "kitchen sponge"]),
    ("Cellulose sponge, 3 x 6 in, 24/case", {"size_in": "3 x 6", "material": "cellulose", "pack": 24}, ["SPONGE", "cellulose sponge"]),
    ("Industrial wiper, disposable, pop-up box, 9 x 16.75 in, 100/box", {"sheet_size_in": "9 x 16.75", "sheets": 100}, ["WIPER,INDUSTRIAL", "wipers", "shop wipers", "WIPER"]),
    ("Cotton rags, mixed colors, 10 lb box", {"weight_lb": 10, "material": "recycled cotton"}, ["RAG,WIPING", "wiping rags", "rags", "cleaning rags"]),
    ("Chamois cloth, synthetic, 3 sq ft", {"material": "synthetic", "size": "approx. 3 sq ft"}, ["CHAMOIS", "chamois"]),
]:
    I("cloths-sponges", nm, sp, "PK" if "pack" in nm or "box" in nm else "CS", nm.split(",")[-1].strip(), kw,
      ao=("sponge" in nm.lower() or "scouring" in nm.lower()), brands=["Scotch-Brite", "3M", "Libman"] if "Cotton" not in nm else None)

# ---------------------------------------------------------------- HYGIENE: soap / sanitizer
for nm, sp, kw, br in [
    ("Liquid hand soap, 1 gal refill, 4/case, antibacterial-free", {"form": "liquid", "size": "1 gal", "case_pack": 4}, ["SOAP,TOILET", "hand soap", "liquid hand soap", "SOAP,LIQUID"], ["GOJO", "Dial", "Softsoap"]),
    ("Liquid hand soap, 800 mL pouch for dispenser, 12/case", {"form": "liquid", "size": "800 mL", "case_pack": 12}, ["SOAP,TOILET", "hand soap refill"], ["Dial", "Softsoap", "GOJO"]),
    ("Foam hand soap, 1,000 mL touch-free cartridge, 6/case", {"form": "foam", "size": "1000 mL", "case_pack": 6}, ["SOAP,TOILET", "foam soap", "foam hand soap"], ["GOJO", "Deb"]),
    ("Foam hand soap, 1,200 mL cartridge, 4/case", {"form": "foam", "size": "1200 mL", "case_pack": 4}, ["SOAP,TOILET", "foam soap"], ["GOJO"]),
    ("Antibacterial liquid hand soap, 7.5 oz pump bottle, 12/case", {"form": "liquid", "size": "7.5 oz", "case_pack": 12, "antibacterial": True}, ["SOAP,TOILET", "antibacterial soap", "hand wash"], ["Dial", "Softsoap"]),
    ("Bar soap, 3.5 oz, individually wrapped, 72/case", {"form": "bar", "size": "3.5 oz", "case_pack": 72}, ["SOAP,TOILET", "bar soap", "hand bar soap"], ["Dial", "Ivory"]),
    ("Bar soap, 1.5 oz, guest size, individually wrapped, 200/case", {"form": "bar", "size": "1.5 oz", "case_pack": 200}, ["SOAP,TOILET", "bar soap", "guest soap"], []),
    ("Hand sanitizer gel, 62-70 percent ethyl alcohol, 8 oz pump, 12/case", {"form": "gel", "alcohol": "62-70% ethyl alcohol", "size": "8 oz", "case_pack": 12}, ["SANITIZER,HAND", "hand sanitizer", "hand rub", "alcohol gel"], ["Purell", "GOJO"]),
    ("Hand sanitizer gel, 1 gal refill, 4/case", {"form": "gel", "alcohol": "62-70% ethyl alcohol", "size": "1 gal", "case_pack": 4}, ["SANITIZER,HAND", "hand sanitizer", "hand rub"], ["Purell", "GOJO"]),
    ("Hand sanitizer, 1,000 mL dispenser refill, foam or gel, 4/case", {"form": "foam or gel", "alcohol": "62-70% ethyl alcohol", "size": "1000 mL", "case_pack": 4}, ["SANITIZER,HAND", "hand sanitizer refill"], ["Purell", "GOJO"]),
    ("Hand sanitizing wipes, 120 count canister, 6/case", {"form": "wipes", "count": 120, "case_pack": 6}, ["WIPES,HAND", "sanitizing wipes", "hand wipes"], ["Purell"]),
    ("Hand and body lotion, 1 gal pump, or 18 oz pump, 12/case", {"form": "lotion", "size": "18 oz pump or 1 gal", "case_pack": 12}, ["LOTION,HAND", "hand lotion", "body lotion", "skin lotion"], ["Jergens", "Gold Bond"]),
    ("Shampoo and body wash, 1 gal refill, 4/case", {"form": "liquid", "size": "1 gal", "case_pack": 4}, ["SHAMPOO", "body wash", "shower gel"], ["Dial", "Softsoap"]),
]:
    I("soap-sanitizer", nm, sp, "CS", f"{sp.get('case_pack', 1)}/case", kw, sds=True, brands=br or None)

# ---------------------------------------------------------------- HYGIENE: personal care
for nm, sp, kw, br in [
    ("Toothbrush, adult, medium bristle, individually wrapped, 144/case", {"bristle": "medium", "size": "adult", "case_pack": 144}, ["TOOTHBRUSH", "dental brush"], ["Oral-B", "Colgate"]),
    ("Toothbrush, adult, soft bristle, individually wrapped, 144/case", {"bristle": "soft", "size": "adult", "case_pack": 144}, ["TOOTHBRUSH"], ["Oral-B", "Colgate"]),
    ("Toothpaste, fluoride, 4.6 oz tube, 24/case", {"type": "fluoride", "size": "4.6 oz", "case_pack": 24}, ["DENTIFRICE", "TOOTHPASTE", "toothpaste"], ["Colgate", "Crest"]),
    ("Toothpaste, fluoride, 0.85 oz travel tube, 144/case", {"type": "fluoride", "size": "0.85 oz", "case_pack": 144}, ["DENTIFRICE", "TOOTHPASTE", "travel toothpaste"], ["Colgate", "Crest"]),
    ("Mouthwash, alcohol-free, 1 L bottle, 6/case", {"size": "1 L", "case_pack": 6}, ["MOUTHWASH", "mouth rinse"], ["Listerine", "Scope"]),
    ("Dental floss, waxed, 50 yd, 144/case", {"length_yd": 50, "waxed": True, "case_pack": 144}, ["FLOSS,DENTAL", "dental floss"], ["Oral-B", "Glide"]),
    ("Deodorant stick, antiperspirant, 2.6-2.7 oz, 12/case", {"form": "solid stick", "size": "2.6-2.7 oz", "case_pack": 12}, ["DEODORANT", "antiperspirant"], ["Dial", "Degree", "Secret"]),
    ("Disposable razor, twin blade, 100/case", {"blades": 2, "case_pack": 100}, ["RAZOR,SAFETY", "disposable razor", "shaving razor"], ["Bic", "Gillette"]),
    ("Shaving cream, 11 oz aerosol, 12/case", {"form": "aerosol foam", "size": "11 oz", "case_pack": 12}, ["SHAVING CREAM", "shave cream", "shaving foam"], ["Barbasol", "Gillette"]),
    ("Comb, plastic, 7 in, 12 dozen", {"length_in": 7, "material": "plastic"}, ["COMB", "hair comb"], []),
    ("Lip balm, SPF 15, 12/box", {"spf": 15, "box": 12}, ["LIP BALM", "chapstick"], ["ChapStick", "Carmex"]),
    ("Sunscreen, SPF 30, 8 oz bottle, 12/case", {"spf": 30, "size": "8 oz", "case_pack": 12}, ["SUNSCREEN", "sun lotion"], ["Coppertone", "Banana Boat"]),
    ("Sanitary napkins, maxi pad, 250/case", {"form": "pad", "case_pack": 250}, ["SANITARY NAPKIN", "feminine pads", "maxi pad"], ["Always", "Kotex"]),
    ("Tampons, regular, 500/case", {"form": "tampon", "size": "regular", "case_pack": 500}, ["TAMPON", "feminine hygiene"], ["Tampax", "Playtex"]),
    ("Cotton swabs, 500 count box, 24/case", {"count": 500, "case_pack": 24}, ["SWAB,COTTON", "cotton swab", "Q-tips"], ["Q-tips"]),
    ("Hygiene kit, men's or women's, in bag: toothbrush, toothpaste, soap, comb, razor, shaving cream, deodorant", {"contents": "toothbrush, toothpaste, soap, comb, razor, shaving cream, deodorant", "kit": True}, ["KIT,HYGIENE", "hygiene kit", "toiletry kit", "personal hygiene kit", "comfort kit"], []),
    ("Shower cap, disposable, 100/box", {"count": 100, "material": "polyethylene"}, ["CAP,SHOWER", "shower cap"], []),
    ("Washcloth, disposable, dry, 500/case", {"type": "disposable", "case_pack": 500}, ["WASHCLOTH", "wash cloth disposable"], []),
    ("Nail clipper, stainless steel, 12/box", {"material": "stainless steel", "box": 12}, ["CLIPPER,NAIL", "nail clipper"], []),
    # patient toiletries (added 12-11: hospitals, nursing homes, shelters)
    ("Patient admission kit: toothbrush, toothpaste, mouthwash, comb, lotion, deodorant, in bag, 50/case", {"contents": "toothbrush, toothpaste, mouthwash, comb, lotion, deodorant", "kit": True, "case_pack": 50}, ["KIT,HYGIENE", "admission kit", "patient kit", "toiletry kit", "patient", "hospital"], ["Medline", "Dynarex"]),
    ("Shampoo, travel size, 0.75-1 oz bottle, 288/case", {"size": "0.75-1 oz", "case_pack": 288}, ["SHAMPOO", "travel shampoo", "patient", "hospital"], ["Freshmint", "Medline"]),
    ("Body wash and shampoo, 2 oz travel bottle, 96/case", {"size": "2 oz", "case_pack": 96}, ["SHAMPOO", "body wash", "patient", "hospital"], ["Medline", "McKesson"]),
    ("Body lotion, 2-4 oz bottle, 96/case", {"size": "2-4 oz", "case_pack": 96}, ["LOTION", "patient lotion", "skin care", "patient", "hospital"], ["Medline", "Dynarex"]),
    ("No-rinse bathing wipes, 8 per pack, 30 packs/case", {"type": "no-rinse bathing cloth", "per_pack": 8, "case_pack": 30}, ["WIPES,BATHING", "bath wipes", "patient bathing", "patient", "hospital"], ["Medline", "Sage"]),
    ("Denture cup with lid, 8 oz, 250/case", {"size": "8 oz", "lid": True, "case_pack": 250}, ["CUP,DENTURE", "denture cup", "patient", "hospital"], ["Medline", "Dynarex"]),
    ("Mouthwash, alcohol-free, 4 oz travel bottle, 48/case", {"size": "4 oz", "case_pack": 48}, ["MOUTHWASH", "mouth rinse", "patient", "hospital"], ["Freshmint", "Medline"]),
    ("Deodorant, travel size, 0.5 oz, 144/case", {"form": "solid stick", "size": "0.5 oz", "case_pack": 144}, ["DEODORANT", "travel deodorant", "patient", "hospital"], ["Freshmint", "Dynarex"]),
    ("Disposable underpads, 23 x 36 in, 150/case", {"size_in": "23 x 36", "case_pack": 150}, ["UNDERPAD", "chux", "bed pad", "incontinence pad", "patient", "hospital"], ["Medline", "McKesson"]),
    ("No-rinse perineal cleanser, 8 oz spray, 12/case", {"size": "8 oz", "form": "spray", "case_pack": 12}, ["CLEANSER,SKIN", "perineal wash", "no-rinse cleanser", "patient", "hospital"], ["Medline", "Coloplast"]),
    ("Skin barrier cream, zinc oxide, 4 oz tube, 12/case", {"size": "4 oz", "active": "zinc oxide", "case_pack": 12}, ["CREAM,BARRIER", "barrier cream", "skin protectant", "patient", "hospital"], ["Medline", "Dynarex"]),
    ("Emesis bag, graduated, 36 oz, 48/case", {"capacity_oz": 36, "graduated": True, "case_pack": 48}, ["BAG,EMESIS", "emesis bag", "vomit bag", "patient", "hospital"], ["Medline"]),
    ("Non-skid patient slipper socks, one size, 48 pairs/case", {"type": "slipper sock", "tread": "non-skid", "case_pack": 48}, ["SOCKS,SLIPPER", "non-skid socks", "patient socks", "patient", "hospital"], ["Medline"]),
]:
    I("personal-care", nm, sp, "CS" if "case" in nm else "BX" if "/box" in nm else "KT" if "kit" in nm.lower() else "CS", nm.split(",")[-1].strip() if "/" in nm.split(",")[-1] else "1 each", kw, psc="8520" if any(x in nm for x in ("Toothbrush", "Toothpaste", "Mouthwash", "floss", "Shaving", "razor", "Deodorant")) else "8530",
      sds=any(x in nm for x in ("Mouthwash", "Shaving cream", "Sunscreen")), brands=br or None)

# ---------------------------------------------------------------- BREAKROOM
for nm, sp, kw, br, psc in [
    ("Ground coffee, regular, 1.5 oz portion packs (fraction pack), 42/case", {"roast": "medium", "type": "ground", "portion_oz": 1.5, "case_pack": 42}, ["COFFEE", "coffee fraction pack", "ground coffee"], ["Folgers", "Maxwell House", "Starbucks"], "8955"),
    ("Coffee, 12-oz bag, ground, medium roast, 6/case", {"roast": "medium", "type": "ground", "size_oz": 12, "case_pack": 6}, ["COFFEE", "ground coffee"], ["Folgers", "Maxwell House"], "8955"),
    ("Single-serve coffee pods, medium roast, 24/box", {"type": "single-serve pod", "box": 24}, ["COFFEE", "K-cup", "coffee pods"], ["Keurig", "Green Mountain", "Folgers"], "8955"),
    ("Tea bags, black, 100/box", {"type": "black tea", "bags": 100}, ["TEA", "tea bags"], ["Lipton", "Bigelow"], "8955"),
    ("Hot cocoa mix, individual packets, 50/box", {"type": "cocoa packets", "box": 50}, ["COCOA", "hot chocolate"], ["Swiss Miss"], "8955"),
    ("Coffee creamer, liquid, single-serve cups, 180/box", {"type": "single-serve", "count": 180}, ["CREAMER", "coffee creamer", "half and half cups"], ["Coffee-Mate"], "8925"),
    ("Powdered creamer, non-dairy, 22 oz canister", {"type": "powder", "size_oz": 22}, ["CREAMER", "non-dairy creamer"], ["Coffee-Mate"], "8925"),
    ("Sugar packets, pure cane, 2,000/case", {"type": "granulated sugar", "packet_g": 3.5, "case_pack": 2000}, ["SUGAR", "sugar packets"], ["Domino", "C&H"], "8925"),
    ("Sugar substitute packets, 2,000/case (1,000 pink or yellow)", {"type": "sweetener", "case_pack": 2000}, ["SWEETENER", "sugar substitute", "artificial sweetener"], ["Splenda", "Equal", "Sweet'N Low"], "8925"),
    ("Wood coffee stirrers, 5.5 in, 1,000/box", {"material": "wood", "length_in": 5.5, "box": 1000}, ["STIRRER,COFFEE", "stir sticks", "coffee stirrer"], [], "7350"),
    ("Coffee filters, basket style, 9.75 in, 12-cup, 1,000/case", {"type": "basket", "case_pack": 1000}, ["FILTER,COFFEE", "coffee filter"], ["Mr. Coffee", "Melitta"], "7350"),
    ("Bottled drinking water, 16.9 oz, 24/case", {"size_oz": 16.9, "case_pack": 24}, ["WATER,DRINKING", "bottled water", "water bottle case"], ["Aquafina", "Dasani", "Poland Spring"], "8960"),
    ("Bottled drinking water, 5 gal, for dispenser", {"size_gal": 5}, ["WATER,DRINKING", "cooler water", "5 gallon water"], [], "8960"),
]:
    I("breakroom", nm, sp, "CS" if "case" in nm else "BX" if "box" in nm else "EA", nm.split(",")[-1].strip(), kw, psc=psc, naics="424490" if psc != "7350" else "424130", brands=br or None)

# ---------------------------------------------------------------- COPY PAPER
paper = [
    ("8.5 x 11 in (letter)", "20 lb", "92", "10 reams/case", 5000, "none stated", False),
    ("8.5 x 11 in (letter)", "20 lb", "96", "10 reams/case", 5000, "none stated", False),
    ("8.5 x 11 in (letter)", "20 lb", "92", "10 reams/case", 5000, "30% post-consumer recycled", True),
    ("8.5 x 11 in (letter)", "20 lb", "92", "10 reams/case", 5000, "100% post-consumer recycled", True),
    ("8.5 x 11 in (letter)", "20 lb", "92", "5 reams/case", 2500, "none stated", False),
    ("8.5 x 11 in (letter), 3-hole punched", "20 lb", "92", "10 reams/case", 5000, "none stated", False),
    ("8.5 x 11 in (letter)", "24 lb", "98", "5 reams/case", 2500, "none stated", False),
    ("8.5 x 11 in (letter)", "28 lb", "98", "5 reams/case", 2500, "none stated", False),
    ("8.5 x 11 in (letter)", "32 lb", "100", "5 reams/case", 2500, "none stated", False),
    ("8.5 x 14 in (legal)", "20 lb", "92", "10 reams/case", 5000, "none stated", False),
    ("8.5 x 14 in (legal)", "20 lb", "92", "10 reams/case", 5000, "30% post-consumer recycled", True),
    ("11 x 17 in (ledger/tabloid)", "20 lb", "92", "5 reams/case", 2500, "none stated", False),
    ("11 x 17 in (ledger/tabloid)", "24 lb", "98", "5 reams/case", 2500, "none stated", False),
    ("A4 (210 x 297 mm)", "75-80 gsm", "96", "5 reams/case", 2500, "none stated", False),
]
for sz, wt, br, pk, shts, rc, rec in paper:
    I("copy-paper", f"Copy paper, {sz}, {wt}, {br} bright, {pk}" + (f", {rc}" if rc != "none stated" else ""),
      {"size": sz, "basis_weight": wt, "brightness": int(br), "sheets_per_ream": 500, "case_pack": pk, "sheets_per_case": shts, "color": "white",
       "recycled_content": rc}, "CS", pk, ["PAPER,COPIER", "PAPER,WRITING", "copy paper", "printer paper", "multipurpose paper", "xerographic paper", "ream"],
      epa=True, brands=["HP", "Boise", "Hammermill", "Georgia-Pacific", "International Paper", "Domtar"])
for col, nm in [("assorted pastel", "pastel"), ("canary yellow", "yellow"), ("blue", "blue"), ("green", "green"), ("pink", "pink")]:
    I("copy-paper", f"Colored copy paper, 8.5 x 11 in, 20 lb, {col}, 500 sheets/ream, 10 reams/case" if nm != "pastel" else "Colored copy paper, 8.5 x 11 in, 20 lb, assorted pastel, 500 sheets/ream, 5 reams/pack",
      {"size": "8.5 x 11 in (letter)", "basis_weight": "20 lb", "color": col, "sheets_per_ream": 500}, "CS" if nm != "pastel" else "PK",
      "10 reams/case" if nm != "pastel" else "5 reams/pack", ["PAPER,COPIER", "colored paper", "colored copy paper", "PAPER,COLORED"], epa=True, brands=["Astrobrights", "Hammermill"])
for nm, wt, sz, ct, col in [("Cardstock", "65 lb cover", "8.5 x 11 in", 250, "white"), ("Cardstock", "65 lb cover", "8.5 x 11 in", 250, "assorted colors"),
                            ("Index stock", "90 lb index", "8.5 x 11 in", 250, "white"), ("Cover stock", "110 lb index", "8.5 x 11 in", 250, "white"),
                            ("Cardstock", "65 lb cover", "11 x 17 in", 250, "white")]:
    I("copy-paper", f"{nm}, {sz}, {wt}, {col}, {ct} sheets/pack", {"size": sz, "basis_weight": wt, "color": col, "sheets_per_pack": ct},
      "PK", f"{ct} sheets/pack", ["PAPER,COVER", "cardstock", "card stock", "index stock", "heavy paper"], epa=True, brands=["Neenah", "Georgia-Pacific", "Wausau"])
I("copy-paper", "Laser/inkjet label-free multipurpose paper, 8.5 x 11 in, 20 lb, 92 bright, 8 reams/case, FSC or SFI certified",
  {"size": "8.5 x 11 in (letter)", "basis_weight": "20 lb", "brightness": 92, "certification": "FSC or SFI", "case_pack": "8 reams/case"}, "CS", "8 reams/case", ["PAPER,COPIER", "certified paper", "FSC paper"], epa=True)
I("copy-paper", "Continuous-feed computer paper, 14.875 x 11 in, 20 lb, green bar or white, 2,700 sheets/carton",
  {"size": "14.875 x 11 in", "basis_weight": "20 lb", "sheets": 2700}, "CT", "2,700 sheets/carton", ["PAPER,CONTINUOUS", "computer paper", "tractor feed paper", "fanfold"], epa=True)

# ---------------------------------------------------------------- WRITING
for nm, sp, kw, br, unit, pk in [
    ("Ballpoint pen, stick, medium point 1.0 mm, black ink, 12/dozen", {"type": "stick ballpoint", "point": "medium 1.0 mm", "ink": "black"}, ["PEN,BALL POINT", "ballpoint pen", "ball pen", "stick pen"], ["Bic", "Paper Mate", "Pilot"], "DZ", "12/dozen"),
    ("Ballpoint pen, stick, medium point 1.0 mm, blue ink, 12/dozen", {"type": "stick ballpoint", "point": "medium 1.0 mm", "ink": "blue"}, ["PEN,BALL POINT", "ballpoint pen", "blue pen"], ["Bic", "Paper Mate"], "DZ", "12/dozen"),
    ("Ballpoint pen, stick, medium point 1.0 mm, red ink, 12/dozen", {"type": "stick ballpoint", "point": "medium 1.0 mm", "ink": "red"}, ["PEN,BALL POINT", "red pen"], ["Bic", "Paper Mate"], "DZ", "12/dozen"),
    ("Ballpoint pen, stick, fine point 0.7 mm, black ink, 12/dozen", {"type": "stick ballpoint", "point": "fine 0.7 mm", "ink": "black"}, ["PEN,BALL POINT", "fine point pen"], ["Bic", "Pilot"], "DZ", "12/dozen"),
    ("Ballpoint pen, retractable, medium point 1.0 mm, black ink, 12/dozen", {"type": "retractable ballpoint", "point": "medium 1.0 mm", "ink": "black"}, ["PEN,BALL POINT", "click pen", "retractable pen"], ["Paper Mate", "Pilot", "Bic"], "DZ", "12/dozen"),
    ("Ballpoint pen, retractable, medium point 1.0 mm, blue ink, 12/dozen", {"type": "retractable ballpoint", "point": "medium 1.0 mm", "ink": "blue"}, ["PEN,BALL POINT", "click pen"], ["Paper Mate", "Pilot", "Bic"], "DZ", "12/dozen"),
    ("Gel pen, retractable, 0.7 mm, black ink, 12/dozen", {"type": "retractable gel", "point": "0.7 mm", "ink": "black"}, ["PEN,GEL", "gel pen"], ["Pilot", "Pentel", "Uni-ball"], "DZ", "12/dozen"),
    ("Gel pen, stick, 0.5 mm, blue ink, 12/dozen", {"type": "stick gel", "point": "0.5 mm", "ink": "blue"}, ["PEN,GEL", "gel pen"], ["Pilot", "Uni-ball"], "DZ", "12/dozen"),
    ("Rollerball pen, liquid ink, fine point 0.7 mm, black, 12/dozen", {"type": "stick rollerball", "point": "0.7 mm", "ink": "black"}, ["PEN,ROLLER BALL", "rollerball pen", "roller ball"], ["Pilot", "Uni-ball"], "DZ", "12/dozen"),
    ("Felt-tip marker pen, porous point, fine, black, 12/dozen", {"type": "porous point", "point": "fine", "ink": "black"}, ["PEN,FELT TIP", "felt tip pen", "marker pen"], ["Paper Mate", "Sharpie"], "DZ", "12/dozen"),
    ("Pencil, wood-cased, no. 2 / HB, pre-sharpened, 144/gross", {"lead": "#2 / HB", "sharpened": True}, ["PENCIL,LEAD", "pencil", "#2 pencil", "wood pencil"], ["Ticonderoga", "Paper Mate"], "GR", "144/gross"),
    ("Pencil, wood-cased, no. 2 / HB, 12/dozen, with eraser", {"lead": "#2 / HB", "eraser": True}, ["PENCIL,LEAD", "#2 pencil"], ["Ticonderoga", "Paper Mate"], "DZ", "12/dozen"),
    ("Mechanical pencil, 0.7 mm, 12/dozen", {"lead_mm": 0.7}, ["PENCIL,MECHANICAL", "mechanical pencil", "automatic pencil"], ["Pentel", "Paper Mate", "Bic"], "DZ", "12/dozen"),
    ("Mechanical pencil lead refill, 0.7 mm HB, 12 leads/tube, 12 tubes", {"lead_mm": 0.7, "grade": "HB"}, ["LEAD,PENCIL", "pencil lead", "lead refill"], ["Pentel"], "BX", "12 tubes"),
    ("Highlighter, chisel tip, fluorescent yellow, 12/dozen", {"tip": "chisel", "color": "fluorescent yellow"}, ["MARKER,HIGHLIGHTER", "highlighter", "yellow highlighter"], ["Sharpie", "Bic", "Stabilo"], "DZ", "12/dozen"),
    ("Highlighter, chisel tip, assorted colors, 6/set", {"tip": "chisel", "color": "assorted"}, ["MARKER,HIGHLIGHTER", "highlighter"], ["Sharpie", "Bic"], "ST", "6/set"),
    ("Permanent marker, fine point, black, 12/dozen", {"tip": "fine", "ink": "permanent", "color": "black"}, ["MARKER,PERMANENT", "permanent marker", "Sharpie"], ["Sharpie"], "DZ", "12/dozen"),
    ("Permanent marker, chisel tip, black, 12/dozen", {"tip": "chisel", "ink": "permanent", "color": "black"}, ["MARKER,PERMANENT", "chisel tip marker"], ["Sharpie"], "DZ", "12/dozen"),
    ("Permanent marker, extra fine point, black, 12/dozen", {"tip": "extra fine", "ink": "permanent", "color": "black"}, ["MARKER,PERMANENT", "ultra fine marker"], ["Sharpie"], "DZ", "12/dozen"),
    ("Dry-erase marker, chisel tip, black, low odor, 12/dozen", {"tip": "chisel", "color": "black", "low_odor": True}, ["MARKER,DRY ERASE", "whiteboard marker", "dry erase marker"], ["Expo"], "DZ", "12/dozen"),
    ("Dry-erase marker, bullet tip, assorted colors, 4/set", {"tip": "bullet", "color": "assorted"}, ["MARKER,DRY ERASE", "whiteboard marker"], ["Expo"], "ST", "4/set"),
    ("Whiteboard eraser, felt, magnetic, 5 in", {"material": "felt"}, ["ERASER,BOARD", "whiteboard eraser", "board eraser"], ["Expo"], "EA", "1 each"),
    ("Eraser, block, white vinyl, 20/box", {"material": "vinyl", "color": "white"}, ["ERASER", "pencil eraser", "block eraser"], ["Pink Pearl", "Pentel"], "BX", "20/box"),
    ("Correction tape, 1/5 in x 400 in, 10/pack", {"width_in": 0.2, "length_in": 400}, ["TAPE,CORRECTION", "correction tape", "white-out tape"], ["Bic", "Paper Mate"], "PK", "10/pack"),
    ("Correction fluid, 20 mL bottle, 12/pack", {"size_ml": 20}, ["FLUID,CORRECTION", "white-out", "correction fluid"], ["Bic", "Wite-Out"], "PK", "12/pack"),
    ("Pencil sharpener, electric, desktop, heavy-duty", {"power": "electric"}, ["SHARPENER,PENCIL", "pencil sharpener", "electric sharpener"], ["X-Acto", "Bostitch"], "EA", "1 each"),
    ("Pencil sharpener, manual, handheld, 12/box", {"power": "manual"}, ["SHARPENER,PENCIL", "pencil sharpener"], [], "BX", "12/box"),
]:
    I("writing", nm, sp, unit, pk, kw, ao=any(x in nm for x in ("Ballpoint", "Pencil", "Highlighter", "Permanent", "Gel pen", "Dry-erase", "Correction", "Eraser")), brands=br or None, sds=("Correction fluid" in nm))

# ---------------------------------------------------------------- FILING
for nm, sp, kw, unit, pk in [
    ("File folder, letter size, 1/3-cut assorted tabs, manila, 100/box", {"size": "letter", "cut": "1/3 assorted", "color": "manila", "box": 100}, ["FOLDER,FILE", "file folder", "manila folder", "folder"], "BX", "100/box"),
    ("File folder, letter size, 1/3-cut, reinforced top tab, manila, 100/box", {"size": "letter", "cut": "1/3 assorted", "tab": "reinforced", "box": 100}, ["FOLDER,FILE", "file folder"], "BX", "100/box"),
    ("File folder, legal size, 1/3-cut, manila, 100/box", {"size": "legal", "cut": "1/3 assorted", "box": 100}, ["FOLDER,FILE", "legal file folder"], "BX", "100/box"),
    ("File folder, letter size, colored, 1/3-cut, 100/box", {"size": "letter", "cut": "1/3 assorted", "color": "assorted", "box": 100}, ["FOLDER,FILE", "colored file folder"], "BX", "100/box"),
    ("Hanging file folder, letter size, 1/5-cut tabs and inserts, green, 25/box", {"size": "letter", "tab": "1/5 cut", "color": "standard green", "box": 25}, ["FOLDER,HANGING", "hanging folder", "suspension file"], "BX", "25/box"),
    ("Hanging file folder, legal size, 1/5-cut, green, 25/box", {"size": "legal", "tab": "1/5 cut", "box": 25}, ["FOLDER,HANGING", "hanging folder"], "BX", "25/box"),
    ("Pocket folder, 2-pocket, letter size, assorted colors, 25/box", {"size": "letter", "pockets": 2, "box": 25}, ["FOLDER,POCKET", "pocket folder", "two pocket folder", "presentation folder"], "BX", "25/box"),
    ("Classification folder, letter size, 2 dividers, 2 in expansion, 10/box", {"size": "letter", "dividers": 2, "box": 10}, ["FOLDER,CLASSIFICATION", "classification folder", "red rope"], "BX", "10/box"),
    ("Expanding file, accordion, letter size, 13 pocket, A-Z", {"size": "letter", "pockets": 13}, ["FILE,EXPANDING", "accordion file", "expanding file"], "EA", "1 each"),
    ("Binder, round ring, 1 in, letter size, white, view cover", {"ring_in": 1, "ring": "round", "cover": "clear view", "size": "letter"}, ["BINDER,LOOSELEAF", "3-ring binder", "view binder", "ring binder"], "EA", "1 each"),
    ("Binder, round ring, 1.5 in, letter size, white, view cover", {"ring_in": 1.5, "ring": "round", "cover": "clear view", "size": "letter"}, ["BINDER,LOOSELEAF", "3-ring binder"], "EA", "1 each"),
    ("Binder, round ring, 2 in, letter size, black", {"ring_in": 2, "ring": "round", "cover": "solid", "size": "letter"}, ["BINDER,LOOSELEAF", "3-ring binder"], "EA", "1 each"),
    ("Binder, D-ring, 3 in, letter size, white, view cover", {"ring_in": 3, "ring": "D-ring", "cover": "clear view", "size": "letter"}, ["BINDER,LOOSELEAF", "D-ring binder", "3 inch binder"], "EA", "1 each"),
    ("Binder, D-ring, 1 in, letter size, black, with pockets", {"ring_in": 1, "ring": "D-ring", "size": "letter"}, ["BINDER,LOOSELEAF", "D-ring binder"], "EA", "1 each"),
    ("Sheet protector, letter size, top-loading, clear, 100/box", {"size": "letter", "loading": "top", "box": 100}, ["PROTECTOR,SHEET", "sheet protector", "page protector", "poly sleeve"], "BX", "100/box"),
    ("Index dividers, 5-tab, letter size, white, insertable tabs, 24 sets/box", {"tabs": 5, "size": "letter"}, ["DIVIDER,INDEX", "tab dividers", "index dividers", "5 tab dividers"], "ST", "1 set"),
    ("Index dividers, 8-tab, letter size, insertable, 1 set", {"tabs": 8, "size": "letter"}, ["DIVIDER,INDEX", "tab dividers"], "ST", "1 set"),
    ("Storage box, bankers box, letter/legal, 12 x 15 x 10 in, lift-off lid, 12/case", {"size_in": "12 x 15 x 10", "stack_strength": "medium", "case_pack": 12}, ["BOX,FILE", "bankers box", "storage box", "records carton", "archive box", "file box"], "CS", "12/case"),
    ("Storage box, legal/letter, heavy-duty, 12.25 x 15.75 x 10.75 in, 12/case", {"size_in": "12.25 x 15.75 x 10.75", "case_pack": 12}, ["BOX,FILE", "records storage box"], "CS", "12/case"),
    ("Binder clips with folders, report cover, 3-prong fastener, letter, 25/box", {"size": "letter", "box": 25}, ["COVER,REPORT", "report cover", "prong folder"], "BX", "25/box"),
    ("Clipboard, hardboard, letter size, low-profile clip", {"size": "letter", "material": "hardboard"}, ["CLIPBOARD", "clip board"], "EA", "1 each"),
    ("Clipboard, storage, aluminum or plastic, letter size, with compartment", {"size": "letter", "type": "storage"}, ["CLIPBOARD", "storage clipboard"], "EA", "1 each"),
    ("Binder, letter, 1 in, round-ring, recycled-content, assorted colors", {"ring_in": 1, "ring": "round", "recycled": True}, ["BINDER,LOOSELEAF", "recycled binder"], "EA", "1 each"),
]:
    I("filing", nm, sp, unit, pk, kw, epa=("Binder" in nm or "Hanging" in nm or "Clipboard" in nm or "Storage box" in nm) and ("Binder" in nm or "Clipboard" in nm or "Hanging" in nm),
      ao=("folder" in nm.lower() or "Binder" in nm or "Sheet protector" in nm or "Clipboard" in nm or "dividers" in nm), brands=["Smead", "Pendaflex", "Avery", "Cardinal", "Bankers Box"] if "Storage" in nm or "box" in nm.lower() else ["Smead", "Pendaflex", "Avery", "Cardinal"])

# ---------------------------------------------------------------- LABELS / ENVELOPES
for nm, sp, kw, unit, pk in [
    ("Address labels, 1 x 2.625 in, 30-up, white, laser/inkjet, 3,000/box", {"size_in": "1 x 2.625", "up": 30, "sheets": 100, "labels": 3000, "printer": "laser/inkjet"}, ["LABEL,ADDRESS", "address labels", "mailing labels", "30-up labels"], "BX", "3,000 labels"),
    ("Shipping labels, 2 x 4 in, 10-up, white, laser, 1,000/box", {"size_in": "2 x 4", "up": 10, "labels": 1000}, ["LABEL,SHIPPING", "shipping labels", "10-up"], "BX", "1,000 labels"),
    ("Shipping labels, 3.33 x 4 in, 6-up, white, laser, 600/box", {"size_in": "3.33 x 4", "up": 6, "labels": 600}, ["LABEL,SHIPPING", "shipping labels"], "BX", "600 labels"),
    ("Shipping labels, 8.5 x 5.5 in, 2-up, white, laser, 200/box", {"size_in": "8.5 x 5.5", "up": 2, "labels": 200}, ["LABEL,SHIPPING", "half-sheet labels"], "BX", "200 labels"),
    ("File folder labels, 3-7/16 x 2/3 in, white with color stripe, 1,500/box", {"size_in": "3-7/16 x 2/3", "labels": 1500}, ["LABEL,FILE FOLDER", "file folder labels"], "BX", "1,500 labels"),
    ("Name badge labels, 3.5 x 2.25 in, adhesive, 100/pack", {"size_in": "3.5 x 2.25", "labels": 100}, ["LABEL,NAME BADGE", "name tag", "hello my name is"], "PK", "100 labels"),
    ("Round color-coding labels, 3/4 in, assorted, 1,000/pack", {"size_in": 0.75, "labels": 1000}, ["LABEL,COLOR CODING", "dot labels", "color dots"], "PK", "1,000 labels"),
    ("Thermal direct label roll, 4 x 6 in, 250/roll, 4 rolls/case", {"size_in": "4 x 6", "type": "direct thermal", "labels_per_roll": 250}, ["LABEL,THERMAL", "thermal shipping label", "4x6 label"], "CS", "4 rolls/case"),
    ("Envelope, #10, white wove, 24 lb, 500/box, gummed", {"size": "#10", "size_in": "4.125 x 9.5", "paper": "24 lb white", "flap": "gummed", "box": 500}, ["ENVELOPE,MAIL", "envelope", "#10 envelope", "business envelope"], "BX", "500/box"),
    ("Envelope, #10, white, 24 lb, security tint, self-seal, 500/box", {"size": "#10", "size_in": "4.125 x 9.5", "tint": "security", "flap": "self-seal", "box": 500}, ["ENVELOPE,MAIL", "security envelope", "#10 envelope"], "BX", "500/box"),
    ("Envelope, #10, window, white, 24 lb, security tint, 500/box", {"size": "#10 window", "size_in": "4.125 x 9.5", "window": "yes", "box": 500}, ["ENVELOPE,WINDOW", "window envelope"], "BX", "500/box"),
    ("Envelope, #6-3/4, white, 24 lb, 500/box", {"size": "#6-3/4", "size_in": "3.625 x 6.5", "box": 500}, ["ENVELOPE,MAIL", "#6 envelope", "6 3/4 envelope"], "BX", "500/box"),
    ("Envelope, 9 x 12 in, clasp, manila, 28 lb, 100/box", {"size_in": "9 x 12", "closure": "clasp and gummed", "paper": "28 lb manila", "box": 100}, ["ENVELOPE,CLASP", "clasp envelope", "9x12 envelope", "manila envelope"], "BX", "100/box"),
    ("Envelope, 10 x 13 in, clasp, manila, 28 lb, 100/box", {"size_in": "10 x 13", "closure": "clasp and gummed", "paper": "28 lb manila", "box": 100}, ["ENVELOPE,CLASP", "clasp envelope", "10x13 envelope"], "BX", "100/box"),
    ("Envelope, 9 x 12 in, open end, booklet, white, 28 lb, 100/box", {"size_in": "9 x 12", "style": "booklet open end", "box": 100}, ["ENVELOPE,BOOKLET", "catalog envelope", "open-end envelope"], "BX", "100/box"),
    ("Envelope, interoffice, reusable, string-and-button, 10 x 13 in, 100/box", {"size_in": "10 x 13", "style": "string and button"}, ["ENVELOPE,INTEROFFICE", "inter-office envelope", "reusable envelope"], "BX", "100/box"),
    ("Envelope, #5-1/2 coin, 3 x 5.5 in, brown kraft, 500/box", {"size_in": "3 x 5.5", "style": "coin", "box": 500}, ["ENVELOPE,COIN", "coin envelope"], "BX", "500/box"),
    ("Tyvek-style tear-resistant mailer, 9 x 12 in, white, 100/case", {"size_in": "9 x 12", "material": "tear-resistant synthetic"}, ["ENVELOPE,TYVEK", "tear-proof envelope"], "CS", "100/case"),
]:
    I("labels-envelopes", nm, sp, unit, pk, kw, epa=("Envelope" in nm and "Tyvek" not in nm and "Thermal" not in nm), brands=["Avery", "Quality Park"] if "Envelope" in nm else ["Avery", "Dymo"])

# ---------------------------------------------------------------- DESK SUPPLIES
for nm, sp, kw, unit, pk, flagao in [
    ("Staples, standard full-strip, 1/4 in leg, 5,000/box", {"leg_in": 0.25, "type": "standard full strip", "count": 5000, "sheet_capacity": "up to 20"}, ["STAPLES", "standard staples", "1/4 staples"], "BX", "5,000/box", True),
    ("Staples, standard full-strip, 3/8 in leg, 5,000/box", {"leg_in": 0.375, "type": "standard full strip", "count": 5000, "sheet_capacity": "up to 40"}, ["STAPLES", "3/8 staples"], "BX", "5,000/box", True),
    ("Staples, heavy-duty, 1/2 in leg, 1,000/box", {"leg_in": 0.5, "type": "heavy-duty", "count": 1000}, ["STAPLES,HEAVY DUTY", "heavy duty staples"], "BX", "1,000/box", True),
    ("Staples, 1/4 in, 5,000/box, 5 boxes/pack", {"leg_in": 0.25, "type": "standard full strip", "pack": 5}, ["STAPLES"], "PK", "5 boxes/pack", True),
    ("Stapler, desktop, full-strip, 20-sheet capacity", {"capacity_sheets": 20, "type": "desktop"}, ["STAPLER,DESKTOP", "stapler", "desk stapler"], "EA", "1 each", True),
    ("Stapler, heavy-duty, 60-sheet capacity", {"capacity_sheets": 60, "type": "heavy-duty desktop"}, ["STAPLER,HEAVY DUTY", "stapler"], "EA", "1 each", True),
    ("Stapler, standard desktop, 20-sheet, with staple remover", {"capacity_sheets": 20}, ["STAPLER,DESKTOP"], "EA", "1 each", True),
    ("Staple remover, spring-action", {"type": "spring"}, ["REMOVER,STAPLE", "staple puller"], "EA", "1 each", True),
    ("Paper clips, standard no. 1, smooth, 100/box, 10 boxes/pack", {"size": "#1 standard", "count_per_box": 100}, ["CLIP,PAPER", "paper clips", "gem clips"], "PK", "10 boxes/pack", True),
    ("Paper clips, jumbo, smooth, 100/box, 10 boxes/pack", {"size": "jumbo", "count_per_box": 100}, ["CLIP,PAPER", "jumbo paper clips"], "PK", "10 boxes/pack", True),
    ("Binder clips, small, 3/4 in, 12/box", {"width_in": 0.75, "capacity_in": 0.375}, ["CLIP,BINDER", "binder clips", "bulldog clips"], "BX", "12/box", True),
    ("Binder clips, medium, 1-1/4 in, 12/box", {"width_in": 1.25, "capacity_in": 0.5}, ["CLIP,BINDER", "binder clips"], "BX", "12/box", True),
    ("Binder clips, large, 2 in, 12/box", {"width_in": 2, "capacity_in": 1}, ["CLIP,BINDER", "binder clips"], "BX", "12/box", True),
    ("Rubber bands, assorted sizes, 1 lb bag", {"material": "natural rubber", "weight_lb": 1}, ["BAND,RUBBER", "rubber bands", "elastics"], "LB", "1 lb bag", True),
    ("Rubber bands, size 32, 3 x 1/8 in, 1 lb box", {"size": "#32", "weight_lb": 1}, ["BAND,RUBBER", "rubber bands"], "LB", "1 lb box", True),
    ("Push pins, assorted colors, 100/box", {"count": 100}, ["PIN,PUSH", "push pins", "map pins", "thumb tacks"], "BX", "100/box", True),
    ("Transparent tape, 3/4 in x 1,000 in, 1 in core, 12 rolls/pack", {"width_in": 0.75, "length_in": 1000, "core_in": 1, "finish": "glossy transparent"}, ["TAPE,PRESSURE SENSITIVE", "scotch tape", "clear tape", "transparent tape"], "PK", "12 rolls/pack", True),
    ("Transparent tape, 1/2 in x 1,296 in, 1 in core, 12 rolls/pack", {"width_in": 0.5, "length_in": 1296, "core_in": 1}, ["TAPE,PRESSURE SENSITIVE", "clear tape"], "PK", "12 rolls/pack", True),
    ("Invisible matte tape, 3/4 in x 1,296 in, 3 in core, 12 rolls/pack", {"width_in": 0.75, "length_in": 1296, "core_in": 3, "finish": "matte"}, ["TAPE,PRESSURE SENSITIVE", "invisible tape", "magic tape"], "PK", "12 rolls/pack", True),
    ("Double-sided tape, 1/2 in x 36 yd, 12 rolls/pack", {"width_in": 0.5, "length_yd": 36}, ["TAPE,DOUBLE COATED", "double sided tape"], "PK", "12 rolls/pack", True),
    ("Masking tape, 1 in x 60 yd, general purpose, 12 rolls/pack", {"width_in": 1, "length_yd": 60, "use": "general purpose"}, ["TAPE,MASKING", "masking tape"], "PK", "12 rolls/pack", True),
    ("Tape dispenser, desktop, weighted, for 1 in core", {"core_in": 1, "type": "weighted desktop"}, ["DISPENSER,TAPE", "tape dispenser"], "EA", "1 each", True),
    ("Hole punch, 2-hole, 20-sheet", {"holes": 2, "capacity_sheets": 20}, ["PUNCH,HOLE", "hole punch", "two hole punch"], "EA", "1 each", False),
    ("Hole punch, 3-hole adjustable, 30-sheet", {"holes": 3, "capacity_sheets": 30}, ["PUNCH,HOLE", "three hole punch"], "EA", "1 each", False),
    ("Scissors, 8 in, straight, stainless blade, 12/box", {"length_in": 8, "blade": "stainless"}, ["SCISSORS", "shears", "office scissors"], "BX", "12/box", True),
    ("Letter opener, stainless steel, 12/box", {"material": "stainless steel"}, ["OPENER,LETTER", "letter opener"], "BX", "12/box", False),
    ("Ruler, 12 in, plastic, clear, inch/metric, 12/box", {"length_in": 12, "units": "inch/metric"}, ["RULE,STRAIGHT", "ruler", "12 inch ruler"], "BX", "12/box", False),
    ("Glue stick, 0.74 oz, washable, 12/box", {"size_oz": 0.74, "type": "solid"}, ["ADHESIVE,PASTE", "glue stick"], "BX", "12/box", False),
    ("School glue, white, 4 oz, 12/box", {"size_oz": 4, "type": "liquid, white"}, ["ADHESIVE,LIQUID", "white glue"], "BX", "12/box", False),
    ("Sticky notes, 3 x 3 in, yellow, 100 sheets/pad, 12 pads/pack", {"size_in": "3 x 3", "color": "canary yellow", "sheets_per_pad": 100, "pads": 12}, ["NOTES,ADHESIVE", "sticky notes", "Post-it", "adhesive notes"], "PK", "12 pads/pack", True),
    ("Sticky notes, 3 x 5 in, lined, yellow, 100 sheets/pad, 12 pads/pack", {"size_in": "3 x 5", "ruled": "lined", "sheets_per_pad": 100, "pads": 12}, ["NOTES,ADHESIVE", "sticky notes", "Post-it"], "PK", "12 pads/pack", True),
    ("Page flags / index tabs, 1 in, assorted colors, 4 colors x 50", {"size_in": 1, "colors": 4}, ["FLAG,INDEX", "page flags", "sign here tabs", "index tabs"], "PK", "200 flags", False),
    ("Desk organizer, mesh, 6-compartment", {"material": "metal mesh", "compartments": 6}, ["ORGANIZER,DESK", "desk organizer", "desk caddy"], "EA", "1 each", False),
    ("Pencil cup, mesh or plastic", {"material": "mesh or plastic"}, ["HOLDER,PENCIL", "pencil cup", "pen holder"], "EA", "1 each", False),
    ("Letter tray, stackable, plastic, 2-tier", {"material": "plastic", "tiers": 2}, ["TRAY,PAPER", "letter tray", "paper tray", "desk tray"], "EA", "1 each", False),
    ("Desktop calculator, 12-digit, solar/battery", {"digits": 12, "power": "solar and battery"}, ["CALCULATOR,DESKTOP", "calculator", "adding machine"], "EA", "1 each", True),
    ("Printing calculator, 12-digit, 2-color", {"digits": 12, "printing": "2-color"}, ["CALCULATOR,PRINTING", "adding machine"], "EA", "1 each", False),
    ("Wall calendar, 12-month, 12 x 17 in, 2027", {"size_in": "12 x 17", "year": 2027}, ["CALENDAR,WALL", "wall calendar 2027"], "EA", "1 each", True),
    ("Desk pad calendar, monthly, 22 x 17 in, 2027", {"size_in": "22 x 17", "year": 2027}, ["CALENDAR,DESK", "desk pad calendar 2027"], "EA", "1 each", True),
    ("Weekly/monthly planner, 8.5 x 11 in, 2027", {"size_in": "8.5 x 11", "year": 2027}, ["PLANNER", "appointment book", "weekly planner 2027", "BOOK,APPOINTMENT"], "EA", "1 each", True),
    ("Laminating pouches, letter size, 3 mil, 100/box", {"size": "letter", "thickness_mil": 3, "box": 100}, ["POUCH,LAMINATING", "laminating pouches", "lamination"], "BX", "100/box", False),
    ("Mouse pad, non-skid, black", {"material": "rubber/fabric"}, ["PAD,MOUSE", "mouse pad"], "EA", "1 each", False),
    ("Dry-erase board, 24 x 36 in, aluminum frame, wall-mount", {"size_in": "24 x 36", "frame": "aluminum"}, ["BOARD,DRY ERASE", "whiteboard", "white board"], "EA", "1 each", False),
    ("Dry-erase board, 48 x 72 in, aluminum frame, wall-mount", {"size_in": "48 x 72", "frame": "aluminum"}, ["BOARD,DRY ERASE", "whiteboard"], "EA", "1 each", False),
    ("Cork bulletin board, 24 x 36 in, aluminum frame", {"size_in": "24 x 36", "frame": "aluminum"}, ["BOARD,BULLETIN", "cork board", "bulletin board"], "EA", "1 each", False),
]:
    I("desk-supplies", nm, sp, unit, pk, kw, ao=flagao, brands=["Swingline", "Bostitch"] if ("tapler" in nm or "Staple" in nm) else (["Scotch", "3M"] if "tape" in nm.lower() else (["Post-it", "3M"] if "Sticky" in nm else None)))

# ---------------------------------------------------------------- NOTEBOOKS / FORMS
for nm, sp, kw, unit, pk in [
    ("Legal pad, 8.5 x 11.75 in, legal ruled, canary yellow, 50 sheets, 12/pack", {"size_in": "8.5 x 11.75", "ruling": "legal/wide", "sheets": 50, "color": "canary"}, ["PAD,WRITING", "legal pad", "yellow pad", "writing tablet"], "PK", "12 pads/pack"),
    ("Legal pad, 8.5 x 11 in, college ruled, white, 50 sheets, 12/pack", {"size_in": "8.5 x 11", "ruling": "college", "sheets": 50, "color": "white"}, ["PAD,WRITING", "writing pad", "white pad"], "PK", "12 pads/pack"),
    ("Writing pad, 5 x 8 in, narrow ruled, canary, 50 sheets, 12/pack", {"size_in": "5 x 8", "ruling": "narrow", "sheets": 50}, ["PAD,WRITING", "jr legal pad", "memo pad"], "PK", "12 pads/pack"),
    ("Steno notebook, 6 x 9 in, gregg ruled, 80 sheets", {"size_in": "6 x 9", "ruling": "Gregg", "sheets": 80, "binding": "spiral, top"}, ["NOTEBOOK,STENO", "steno pad", "steno book"], "EA", "1 each"),
    ("Composition book, 9.75 x 7.5 in, wide ruled, 100 sheets, black marble", {"size_in": "9.75 x 7.5", "ruling": "wide", "sheets": 100, "binding": "sewn"}, ["BOOK,COMPOSITION", "composition notebook", "marble notebook"], "EA", "1 each"),
    ("Spiral notebook, 8 x 10.5 in, college ruled, 1 subject, 70 sheets", {"size_in": "8 x 10.5", "ruling": "college", "sheets": 70, "binding": "spiral"}, ["NOTEBOOK,SPIRAL", "spiral notebook", "college ruled notebook"], "EA", "1 each"),
    ("Spiral notebook, 9.5 x 6 in, 3 subject, 150 sheets", {"size_in": "9.5 x 6", "ruling": "college", "sheets": 150, "subjects": 3}, ["NOTEBOOK,SPIRAL", "3 subject notebook"], "EA", "1 each"),
    ("Hardbound record book, 10.375 x 8.25 in, 150 sheets, black, numbered pages", {"size_in": "10.375 x 8.25", "sheets": 150, "cover": "hardbound", "pages": "numbered"}, ["BOOK,RECORD", "log book", "journal", "record book", "ledger"], "EA", "1 each"),
    ("Visitor register / sign-in book, 8.5 x 11 in, 100 sheets", {"size_in": "8.5 x 11", "sheets": 100}, ["BOOK,VISITOR", "visitor log", "sign-in book", "log book"], "EA", "1 each"),
    ("Receipt book, 2-part carbonless, 7 x 2.75 in, 50 sets", {"parts": 2, "sets": 50, "type": "carbonless"}, ["BOOK,RECEIPT", "receipt book", "money receipt"], "EA", "1 each"),
    ("Index cards, 3 x 5 in, ruled, white, 100/pack, 12 packs", {"size_in": "3 x 5", "ruling": "ruled", "count": 100}, ["CARD,INDEX", "index cards", "note cards", "3x5 cards"], "PK", "12 packs"),
    ("Index cards, 4 x 6 in, ruled, white, 100/pack", {"size_in": "4 x 6", "ruling": "ruled", "count": 100}, ["CARD,INDEX", "index cards"], "PK", "100 cards"),
    ("Easel pad, 25 x 30 in, plain white, 30 sheets, 2/case", {"size_in": "25 x 30", "sheets": 30, "ruling": "plain"}, ["PAD,EASEL", "flip chart pad", "easel pad", "chart paper"], "CS", "2 pads/case"),
    ("Easel pad, 27 x 34 in, ruled 1 in grid, 50 sheets", {"size_in": "27 x 34", "sheets": 50, "ruling": "1 in grid"}, ["PAD,EASEL", "flip chart pad"], "EA", "1 each"),
    ("Time cards, weekly, 2-sided, 3.5 x 9 in, 500/box", {"size_in": "3.5 x 9", "box": 500}, ["CARD,TIME", "time cards", "punch cards"], "BX", "500/box"),
    ("Message pad, phone message, 2-part carbonless, 50 sets", {"parts": 2, "sets": 50}, ["PAD,MESSAGE", "phone message pad", "telephone message book"], "EA", "1 each"),
    ("Business card stock, perforated, 2 x 3.5 in, 10-up, white, 2,500 cards", {"size_in": "2 x 3.5", "up": 10, "cards": 2500}, ["CARD,BUSINESS", "business card stock", "printable business cards"], "BX", "2,500 cards"),
    ("Letterhead paper, 8.5 x 11 in, 24 lb, 25% cotton, white, 500 sheets", {"size": "8.5 x 11", "basis_weight": "24 lb", "content": "25% cotton"}, ["PAPER,LETTERHEAD", "bond paper", "resume paper"], "PK", "500 sheets"),
]:
    I("notebooks-forms", nm, sp, unit, pk, kw, epa=("pad" in nm.lower() or "notebook" in nm.lower() or "Letterhead" in nm), ao=("Legal pad" in nm or "Steno" in nm or "Composition" in nm or "Easel" in nm or "Index" in nm), brands=["Ampad", "TOPS", "Mead"] if "pad" in nm.lower() or "ook" in nm else None)

# ---------------------------------------------------------------- TONER
printers_laser = ["HP LaserJet", "Brother", "Canon imageCLASS", "Xerox", "Lexmark", "Ricoh", "Kyocera", "Samsung", "Konica Minolta", "Dell", "Sharp", "OKI"]
for p in printers_laser:
    I("toner", f"Toner cartridge, {p} laser, black, standard yield",
      {"printer_brand": p, "color": "black", "yield_class": "standard", "technology": "laser", "source": "OEM, remanufactured or compatible per solicitation", "model_match": "buyer supplies printer model"},
      "EA", "1 each", ["CARTRIDGE,TONER", "toner", f"{p} toner", "black toner", "laser toner"], brands=[p.split()[0]])
    I("toner", f"Toner cartridge set, {p} laser, cyan, magenta, yellow, standard yield",
      {"printer_brand": p, "color": "cyan, magenta, yellow (3 cartridges)", "yield_class": "standard", "technology": "laser", "source": "OEM, remanufactured or compatible per solicitation", "model_match": "buyer supplies printer model"},
      "ST", "3 cartridges", ["CARTRIDGE,TONER", "color toner", f"{p} color toner"], brands=[p.split()[0]])
for p in ["HP LaserJet", "Brother", "Canon imageCLASS", "Xerox", "Lexmark", "Ricoh"]:
    I("toner", f"Toner cartridge, {p} laser, black, high yield",
      {"printer_brand": p, "color": "black", "yield_class": "high", "technology": "laser", "source": "OEM, remanufactured or compatible per solicitation", "model_match": "buyer supplies printer model"},
      "EA", "1 each", ["CARTRIDGE,TONER", "high yield toner", "XL toner"], brands=[p.split()[0]])
for p in ["Brother", "Lexmark", "Xerox", "Ricoh"]:
    I("toner", f"Drum unit / imaging unit, {p} laser",
      {"printer_brand": p, "component": "drum / imaging unit", "technology": "laser", "model_match": "buyer supplies printer model"},
      "EA", "1 each", ["DRUM,PRINTER", "imaging unit", "drum unit", "photoconductor"], brands=[p])
for p in ["HP", "Canon", "Epson", "Brother"]:
    I("toner", f"Ink cartridge, {p} inkjet, black",
      {"printer_brand": p, "color": "black", "technology": "inkjet", "model_match": "buyer supplies printer model"},
      "EA", "1 each", ["CARTRIDGE,INK", "ink cartridge", "inkjet cartridge", "black ink"], brands=[p])
    I("toner", f"Ink cartridge set, {p} inkjet, cyan, magenta, yellow",
      {"printer_brand": p, "color": "cyan, magenta, yellow", "technology": "inkjet", "model_match": "buyer supplies printer model"},
      "ST", "3 cartridges", ["CARTRIDGE,INK", "color ink", "tri-color ink"], brands=[p])
I("toner", "Waste toner container, laser printer, per printer model", {"component": "waste toner box", "model_match": "buyer supplies printer model"}, "EA", "1 each", ["CONTAINER,WASTE TONER", "waste toner"])
I("toner", "Fuser maintenance kit, laser printer, per printer model", {"component": "fuser / maintenance kit", "model_match": "buyer supplies printer model"}, "KT", "1 kit", ["KIT,MAINTENANCE", "fuser kit", "maintenance kit"])
I("toner", "Ribbon, printer, dot-matrix or ticket printer, per printer model", {"component": "ribbon", "model_match": "buyer supplies printer model"}, "EA", "1 each", ["RIBBON,PRINTER", "printer ribbon", "ribbon cartridge"])
I("toner", "Typewriter / calculator ribbon and ink roller, per model", {"component": "ink roller", "model_match": "buyer supplies model"}, "EA", "1 each", ["RIBBON,INKING", "ink roller", "calculator ink roller"])

# ---------------------------------------------------------------- FURNITURE
for nm, sp, kw in [
    ("Task chair, mesh back, adjustable arms, 5-star base with casters", {"back": "mesh", "arms": "adjustable", "base": "5-star nylon", "casters": "yes", "weight_capacity_lb": 250}, ["CHAIR,SWIVEL", "task chair", "office chair", "desk chair", "mesh chair"]),
    ("Task chair, fabric, high-back, adjustable arms and lumbar", {"back": "high, upholstered", "arms": "adjustable", "lumbar": "adjustable"}, ["CHAIR,SWIVEL", "office chair", "executive chair"]),
    ("Task chair, 24-hour, heavy-duty, 400 lb capacity", {"weight_capacity_lb": 400, "use": "24-hour / heavy-duty"}, ["CHAIR,SWIVEL", "big and tall chair", "24 hour chair", "dispatch chair"]),
    ("Guest chair, stackable, 4-leg, fabric or vinyl seat", {"legs": 4, "stackable": True}, ["CHAIR,SIDE", "guest chair", "visitor chair", "side chair", "stacking chair"]),
    ("Folding chair, steel, padded seat, 300 lb", {"material": "steel", "seat": "padded vinyl", "weight_capacity_lb": 300}, ["CHAIR,FOLDING", "folding chair", "banquet chair"]),
    ("Folding chair, plastic, resin, 4-pack", {"material": "resin", "pack": 4}, ["CHAIR,FOLDING", "plastic folding chair"]),
    ("Folding table, 6 ft x 30 in, plastic top, steel frame", {"size": "72 x 30 in", "top": "blow-molded plastic", "frame": "steel"}, ["TABLE,FOLDING", "folding table", "banquet table", "6 foot table"]),
    ("Folding table, 8 ft x 30 in, plastic top", {"size": "96 x 30 in", "top": "plastic"}, ["TABLE,FOLDING", "folding table"]),
    ("Computer desk, 60 x 30 in, laminate top, steel legs", {"size": "60 x 30 in", "top": "laminate"}, ["DESK,OFFICE", "office desk", "computer desk", "workstation"]),
    ("Standing desk converter, sit-stand riser, 32 in", {"width_in": 32, "type": "desktop sit-stand riser"}, ["DESK,STANDING", "sit stand riser", "standing desk"]),
    ("File cabinet, vertical, 4-drawer, letter, steel, with lock", {"drawers": 4, "size": "letter", "material": "steel", "lock": "yes"}, ["CABINET,FILE", "file cabinet", "filing cabinet"]),
    ("File cabinet, vertical, 2-drawer, legal/letter, steel", {"drawers": 2, "size": "legal/letter", "material": "steel"}, ["CABINET,FILE", "file cabinet"]),
    ("Lateral file cabinet, 3-drawer, 36 in wide, steel", {"drawers": 3, "width_in": 36, "material": "steel"}, ["CABINET,FILE,LATERAL", "lateral file"]),
    ("Storage cabinet, steel, 36 x 18 x 72 in, 2-door, 4 shelves", {"size_in": "36 x 18 x 72", "doors": 2, "shelves": 4, "material": "steel"}, ["CABINET,STORAGE", "supply cabinet", "storage cabinet", "metal cabinet"]),
    ("Bookcase, 5-shelf, 36 x 12 x 72 in, laminate or steel", {"size_in": "36 x 12 x 72", "shelves": 5}, ["BOOKCASE", "shelving", "bookshelf"]),
    ("Steel shelving unit, 5-shelf, 36 x 18 x 72 in, boltless", {"size_in": "36 x 18 x 72", "shelves": 5, "capacity_lb_per_shelf": 800, "material": "steel"}, ["SHELVING,STEEL", "industrial shelving", "wire shelving unit"]),
    ("Computer monitor arm / keyboard tray, under-desk", {"type": "keyboard tray", "mount": "under-desk"}, ["TRAY,KEYBOARD", "keyboard tray"]),
    ("Footrest, adjustable, under-desk", {"type": "adjustable"}, ["FOOTREST", "foot rest"]),
]:
    I("furniture", nm, sp, "EA", "1 each", kw, psc="7110", brands=["Hon", "Steelcase", "Flash Furniture", "Lorell"] if "Chair" in nm or "chair" in nm else None)

# ---------------------------------------------------------------- BOXES
for dims, ect, cs in [("6 x 6 x 6", "32 ECT", 25), ("8 x 6 x 4", "32 ECT", 25), ("8 x 8 x 8", "32 ECT", 25), ("10 x 8 x 6", "32 ECT", 25),
                      ("12 x 9 x 6", "32 ECT", 25), ("12 x 12 x 12", "32 ECT", 25), ("14 x 10 x 8", "32 ECT", 25), ("16 x 12 x 12", "32 ECT", 25),
                      ("18 x 18 x 18", "32 ECT", 20), ("20 x 16 x 12", "32 ECT", 20), ("24 x 18 x 18", "32 ECT", 10), ("24 x 24 x 24", "44 ECT", 10),
                      ("18 x 18 x 24", "44 ECT", 10), ("48 x 40 x 36 (pallet carton)", "275 lb burst", 5)]:
    I("boxes", f"Corrugated shipping box, regular slotted (RSC), {dims} in, {ect}, {cs}/bundle",
      {"style": "RSC", "inside_dims_in": dims, "board": "single wall C-flute" if "ECT" in ect and "44" not in ect and "275" not in ect else "double wall or heavy single wall", "strength": ect, "color": "kraft", "bundle": cs},
      "BD", f"{cs}/bundle", ["BOX,SHIPPING", "carton", "cardboard box", "corrugated box", "RSC", "shipping carton", "moving box"], psc="8115", epa=False)
for nm, sp in [("Corrugated file box, 15 x 12 x 10 in, record storage, 12/bundle", {"inside_dims_in": "15 x 12 x 10"}),
               ("Corrugated mailer box, 9 x 6 x 3 in, tuck-top, white, 25/bundle", {"inside_dims_in": "9 x 6 x 3", "style": "die-cut mailer"}),
               ("Corrugated literature mailer, 12.125 x 9.25 x 2 in, 50/bundle", {"inside_dims_in": "12.125 x 9.25 x 2", "style": "die-cut literature mailer"}),
               ("Mailing tube, 3 x 36 in, kraft, with end caps, 24/case", {"diameter_in": 3, "length_in": 36}),
               ("Mailing tube, 2 x 24 in, kraft, with end caps, 50/case", {"diameter_in": 2, "length_in": 24}),
               ("Box, wardrobe/moving box, 24 x 20 x 46 in, with hanging bar", {"inside_dims_in": "24 x 20 x 46"}),
               ("Box, 4 cubic ft heavy-duty moving, 18 x 18 x 24 in, double wall", {"inside_dims_in": "18 x 18 x 24", "wall": "double"})]:
    I("boxes", nm, sp, "BD" if "/bundle" in nm else "CS" if "/case" in nm else "EA", nm.split(",")[-1].strip() if "/" in nm.split(",")[-1] else "1 each", ["BOX,SHIPPING", "carton", "mailer", "mailing tube" if "tube" in nm else "storage box"], psc="8115")

# ---------------------------------------------------------------- TAPE / WRAP
for nm, sp, kw in [
    ("Carton sealing tape, 2 in x 110 yd, 2.0 mil, clear acrylic, 36 rolls/case", {"width_in": 2, "length_yd": 110, "thickness_mil": 2.0, "color": "clear", "adhesive": "acrylic", "case_pack": 36}, ["TAPE,PACKAGING", "packing tape", "box tape", "carton tape", "shipping tape"]),
    ("Carton sealing tape, 2 in x 110 yd, 2.0 mil, tan, 36 rolls/case", {"width_in": 2, "length_yd": 110, "thickness_mil": 2.0, "color": "tan", "adhesive": "acrylic", "case_pack": 36}, ["TAPE,PACKAGING", "packing tape", "brown tape"]),
    ("Carton sealing tape, 2 in x 55 yd, 1.6 mil, clear, 36 rolls/case", {"width_in": 2, "length_yd": 55, "thickness_mil": 1.6, "color": "clear", "case_pack": 36}, ["TAPE,PACKAGING", "packing tape"]),
    ("Carton sealing tape, 3 in x 110 yd, 2.0 mil, clear, 24 rolls/case", {"width_in": 3, "length_yd": 110, "thickness_mil": 2.0, "color": "clear", "case_pack": 24}, ["TAPE,PACKAGING", "3 inch tape"]),
    ("Carton sealing tape, hot melt, 2 in x 110 yd, 2.6 mil, clear, 36 rolls/case", {"width_in": 2, "length_yd": 110, "thickness_mil": 2.6, "adhesive": "hot melt", "case_pack": 36}, ["TAPE,PACKAGING", "hot melt tape"]),
    ("Printed 'FRAGILE' carton tape, 2 in x 110 yd, 36 rolls/case", {"width_in": 2, "length_yd": 110, "print": "fragile"}, ["TAPE,PACKAGING", "fragile tape"]),
    ("Tape dispenser, hand-held, for 2 in tape, 6 pack", {"width_in": 2, "type": "hand-held pistol grip"}, ["DISPENSER,TAPE", "tape gun", "tape dispenser"]),
    ("Duct tape, 2 in x 60 yd, 9 mil, silver, 24 rolls/case", {"width_in": 2, "length_yd": 60, "thickness_mil": 9, "color": "silver", "case_pack": 24}, ["TAPE,PRESSURE SENSITIVE", "duct tape", "gaffer tape", "cloth tape"]),
    ("Filament strapping tape, 3/4 in x 60 yd, 24 rolls/case", {"width_in": 0.75, "length_yd": 60, "case_pack": 24}, ["TAPE,FILAMENT", "strapping tape", "fiberglass tape"]),
    ("Stretch film, hand wrap, 18 in x 1,500 ft, 80 gauge, clear, 4 rolls/case", {"width_in": 18, "length_ft": 1500, "gauge": 80, "color": "clear", "case_pack": 4, "type": "hand"}, ["WRAP,STRETCH", "stretch wrap", "pallet wrap", "shrink wrap"]),
    ("Stretch film, hand wrap, 15 in x 1,000 ft, 80 gauge, clear, 4 rolls/case", {"width_in": 15, "length_ft": 1000, "gauge": 80, "case_pack": 4}, ["WRAP,STRETCH", "stretch wrap", "pallet wrap"]),
    ("Stretch film, machine wrap, 20 in x 5,000 ft, 80 gauge, clear, 4 rolls/case", {"width_in": 20, "length_ft": 5000, "gauge": 80, "type": "machine", "case_pack": 4}, ["WRAP,STRETCH", "machine stretch film"]),
    ("Stretch film, hand wrap, 18 in x 1,500 ft, 63 gauge, 4 rolls/case", {"width_in": 18, "length_ft": 1500, "gauge": 63, "case_pack": 4}, ["WRAP,STRETCH", "light duty stretch wrap"]),
    ("Handheld stretch wrap dispenser, 18 in, pallet wrap", {"width_in": 18}, ["DISPENSER,STRETCH WRAP", "pallet wrap handle"]),
    ("Polypropylene strapping, 1/2 in x 7,200 ft, 16 x 6 core, black, 1 coil", {"width_in": 0.5, "length_ft": 7200, "core_in": "16 x 6", "material": "polypropylene", "color": "black"}, ["STRAPPING,PLASTIC", "poly strapping", "banding", "PP strap"]),
    ("Steel strapping seals and tool kit, hand strapping, 1/2 in", {"width_in": 0.5, "type": "plastic strapping tool and buckles"}, ["STRAPPING,TOOL", "strapping tool", "strapping kit"]),
]:
    I("tape-wrap", nm, sp, "CS" if "case" in nm else "EA", nm.split(",")[-1].strip() if "/case" in nm else "1 each", kw, psc="8135", brands=["3M", "Scotch", "Duck"] if "tape" in nm.lower() else None)

# ---------------------------------------------------------------- MAILERS / BAGS
for sz, mil, q in [("4 x 6 in", 2, 1000), ("6 x 9 in", 2, 1000), ("9 x 12 in", 2, 1000), ("12 x 15 in", 2, 500), ("12 x 18 in", 2, 500), ("18 x 24 in", 2, 500), ("24 x 36 in", 2, 250), ("12 x 15 in", 4, 500), ("24 x 24 in", 4, 250)]:
    I("mailers-bags", f"Poly bag, flat open-top, {sz}, {mil} mil, clear, {q}/case",
      {"size_in": sz.replace(" in", ""), "thickness_mil": mil, "material": "LDPE", "closure": "open-top", "color": "clear", "case_pack": q}, "CS", f"{q}/case",
      ["BAG,PLASTIC", "poly bag", "plastic bag", "flat poly bag", "polyethylene bag"], psc="8105", brands=None)
for sz, mil, q in [("4 x 6 in", 2, 1000), ("6 x 9 in", 2, 1000), ("9 x 12 in", 2, 1000), ("12 x 15 in", 4, 500)]:
    I("mailers-bags", f"Reclosable zip-top bag, {sz}, {mil} mil, clear, {q}/case",
      {"size_in": sz.replace(" in", ""), "thickness_mil": mil, "closure": "zip-top reclosable", "case_pack": q}, "CS", f"{q}/case", ["BAG,PLASTIC", "zip bag", "zipper bag", "reclosable bag", "minigrip"], psc="8105")
for no, sz in [("#0", "6 x 10 in"), ("#2", "8.5 x 12 in"), ("#4", "9.5 x 14.5 in"), ("#5", "10.5 x 16 in"), ("#6", "12.5 x 19 in"), ("#7", "14.25 x 20 in")]:
    I("mailers-bags", f"Bubble mailer, self-seal, {no}, {sz}, kraft or white, 25/case" if no in ("#0", "#2") else f"Bubble mailer, self-seal, {no}, {sz}, 25/case",
      {"size_no": no, "size_in": sz, "lining": "bubble", "closure": "self-seal strip"}, "CS", "25/case", ["MAILER,PADDED", "padded mailer", "bubble mailer", "jiffy mailer"], psc="8105")
for sz, q in [("10 x 13 in", 100), ("12 x 15.5 in", 100), ("14.5 x 19 in", 100), ("19 x 24 in", 100)]:
    I("mailers-bags", f"Poly mailer, self-seal, {sz}, 2.5 mil, white, {q}/case",
      {"size_in": sz.replace(" in", ""), "thickness_mil": 2.5, "closure": "self-seal", "color": "white", "case_pack": q}, "CS", f"{q}/case", ["MAILER,POLY", "poly mailer", "shipping bag", "flyer bag"], psc="8105")
I("mailers-bags", "Document-enclosed envelope, packing list, 4.5 x 6 in, clear, 1,000/case",
  {"size_in": "4.5 x 6", "type": "pressure-sensitive pouch", "case_pack": 1000}, "CS", "1,000/case", ["ENVELOPE,PACKING LIST", "packing list envelope", "invoice enclosed envelope"], psc="8105")
I("mailers-bags", "Burlap or poly-woven sandbag, 14 x 26 in, empty, 100/bale",
  {"size_in": "14 x 26", "material": "polypropylene woven", "case_pack": 100}, "BE", "100/bale", ["BAG,SAND", "sandbag", "empty sand bag"], psc="8105")

# ---------------------------------------------------------------- CUSHIONING
for nm, sp, kw in [
    ("Bubble wrap, 12 in x 175 ft, 3/16 in bubble, perforated roll", {"width_in": 12, "length_ft": 175, "bubble_in": "3/16", "perforation": "12 in"}, ["CUSHIONING,BUBBLE", "bubble wrap"]),
    ("Bubble wrap, 24 in x 175 ft, 5/16 in bubble, perforated roll", {"width_in": 24, "length_ft": 175, "bubble_in": "5/16"}, ["CUSHIONING,BUBBLE", "bubble wrap", "large bubble"]),
    ("Bubble wrap, 48 in x 250 ft, 3/16 in bubble, perforated roll", {"width_in": 48, "length_ft": 250, "bubble_in": "3/16"}, ["CUSHIONING,BUBBLE", "bubble wrap"]),
    ("Foam wrap roll, 12 in x 175 ft, 1/16 in", {"width_in": 12, "length_ft": 175, "thickness_in": "1/16"}, ["CUSHIONING,FOAM", "foam wrap", "foam roll", "packing foam"]),
    ("Kraft wrapping paper, 30 in x 900 ft, 40 lb, roll", {"width_in": 30, "length_ft": 900, "basis_weight": "40 lb"}, ["PAPER,WRAPPING", "kraft paper", "brown paper roll"]),
    ("Newsprint packing paper, 24 x 36 in, unprinted, 25 lb bundle", {"size_in": "24 x 36", "weight_lb": 25}, ["PAPER,PACKING", "packing paper", "newsprint"]),
    ("Void-fill paper, 15 in x 1,200 ft, 50 lb, kraft roll", {"width_in": 15, "length_ft": 1200}, ["CUSHIONING,PAPER", "void fill paper", "crinkle paper"]),
    ("Packing peanuts, loose-fill, 14 cu ft bag", {"volume_cu_ft": 14, "material": "polystyrene or starch"}, ["CUSHIONING,LOOSE FILL", "packing peanuts", "loose fill"]),
    ("Air pillows, 4 x 8 in, 1 pack", {"size_in": "4 x 8", "type": "inflated pillow film"}, ["CUSHIONING,AIR", "air pillows"]),
    ("Corrugated cardboard sheets, 24 x 36 in, single face, 25/bundle", {"size_in": "24 x 36", "bundle": 25}, ["SHEET,CORRUGATED", "cardboard pad", "corrugated pad"]),
    ("Edge protectors, cardboard, 3 x 3 x 36 in, 100/bundle", {"size_in": "3 x 3 x 36", "bundle": 100}, ["PROTECTOR,EDGE", "corner board", "edge board"]),
    ("Anti-static bag, 6 x 8 in, 100/pack", {"size_in": "6 x 8", "pack": 100}, ["BAG,ANTISTATIC", "static shielding bag", "ESD bag"]),
]:
    I("cushioning", nm, sp, "RL" if "roll" in nm else "BD" if "bundle" in nm else "EA", nm.split(",")[-1].strip(), kw, psc="8135", epa=("paper" in nm.lower() and "Void" not in nm and False))

# ---------------------------------------------------------------- GLOVES
for sz in ("S", "M", "L", "XL", "XXL"):
    I("gloves", f"Nitrile disposable glove, powder-free, industrial, 4 mil, blue, size {sz}, 100/box, 10 boxes/case",
      {"material": "nitrile", "powder": "powder-free", "thickness_mil": 4, "length_in": 9.5, "color": "blue", "size": sz, "grade": "industrial / general purpose", "box": 100, "case_pack": 1000},
      "CS", "10 boxes/case", ["GLOVES,NITRILE", "nitrile gloves", "disposable gloves", "blue gloves", "PF gloves", "latex-free gloves"], psc="8415", brands=["Ansell", "Kimberly-Clark", "SHOWA", "Microflex"], ao=False)
for sz in ("M", "L", "XL", "XXL"):
    I("gloves", f"Nitrile disposable glove, powder-free, industrial, 6 mil, black, size {sz}, 100/box, 10 boxes/case",
      {"material": "nitrile", "powder": "powder-free", "thickness_mil": 6, "length_in": 9.5, "color": "black", "size": sz, "grade": "heavy-duty industrial", "box": 100, "case_pack": 1000},
      "CS", "10 boxes/case", ["GLOVES,NITRILE", "black nitrile gloves", "mechanic gloves disposable"], psc="8415", brands=["Ansell", "Microflex"])
for sz in ("L", "XL", "XXL"):
    I("gloves", f"Nitrile disposable glove, powder-free, latex-free, 8 mil, blue, 9.5 in, size {sz}, 50/box",
      {"material": "nitrile", "powder": "powder-free", "latex_free": True, "thickness_mil": 8, "length_in": 9.5, "color": "blue", "size": sz, "box": 50},
      "BX", "50/box", ["GLOVES,NITRILE", "heavy nitrile glove", "8 mil nitrile"], psc="8415", brands=["SHOWA", "Greenwich"])
for sz in ("S", "M", "L", "XL"):
    I("gloves", f"Vinyl disposable glove, powder-free, 4-5 mil, clear, size {sz}, 100/box, 10 boxes/case",
      {"material": "vinyl", "powder": "powder-free", "thickness_mil": "4-5", "color": "clear", "size": sz, "box": 100, "case_pack": 1000},
      "CS", "10 boxes/case", ["GLOVES,VINYL", "vinyl gloves", "clear gloves", "food service gloves"], psc="8415", brands=["Ansell", "Kimberly-Clark"])
I("gloves", "Poly food-handling glove, embossed, one size fits most, 500/box, 10 boxes/case",
  {"material": "polyethylene", "size": "one size", "box": 500, "case_pack": 5000}, "CS", "10 boxes/case", ["GLOVES,POLYETHYLENE", "poly gloves", "deli gloves", "food handler gloves"], psc="8415")
for nm, sp, kw in [
    ("Chemical-resistant glove, nitrile, unlined, 15 mil, 13 in, green, size 9/L, pair", {"material": "nitrile", "thickness_mil": 15, "length_in": 13, "lining": "unlined", "color": "green", "use": "chemical splash, ANSI/ISEA 105", "size": "L"}, ["GLOVES,CHEMICAL", "chemical gloves", "nitrile gauntlet"]),
    ("Chemical-resistant glove, PVC-coated, interlock cotton lined, 12 in, size L, pair", {"material": "PVC coated", "length_in": 12, "lining": "cotton interlock", "size": "L"}, ["GLOVES,CHEMICAL", "PVC gloves", "chemical glove"]),
    ("Neoprene glove, 18 mil, flock-lined, 12 in, size L, pair", {"material": "neoprene", "thickness_mil": 18, "length_in": 12, "lining": "flock", "size": "L"}, ["GLOVES,CHEMICAL", "neoprene gloves"]),
    ("Household rubber glove, latex, flock-lined, 12 in, yellow, size L, 12 pairs/dozen", {"material": "natural rubber latex", "lining": "flock", "color": "yellow", "size": "L", "length_in": 12}, ["GLOVES,RUBBER", "dishwashing gloves", "janitor gloves"]),
    ("Leather palm work glove, canvas back, knit wrist, size L, pair", {"material": "leather palm / cotton canvas back", "cuff": "knit wrist", "size": "L"}, ["GLOVES,LEATHER", "work gloves", "leather palm gloves"]),
    ("Leather work glove, cowhide driver, unlined, size L, pair", {"material": "cowhide", "style": "driver", "lining": "unlined", "size": "L"}, ["GLOVES,LEATHER", "driver gloves", "leather gloves"]),
    ("Leather work glove, cowhide driver, unlined, size XL, pair", {"material": "cowhide", "style": "driver", "lining": "unlined", "size": "XL"}, ["GLOVES,LEATHER", "driver gloves"]),
    ("Welding glove, split cowhide, 14 in gauntlet, size L, pair", {"material": "split cowhide", "length_in": 14, "lining": "cotton", "size": "L"}, ["GLOVES,WELDERS", "welding gloves", "welders gloves"]),
    ("Cut-resistant glove, HPPE knit, polyurethane-coated palm, ANSI A2, size L, pair", {"material": "HPPE/steel-free knit, PU coated palm", "cut_level": "ANSI A2", "size": "L"}, ["GLOVES,CUT RESISTANT", "cut resistant gloves", "level 2 cut"]),
    ("Cut-resistant glove, HPPE knit, nitrile-coated palm, ANSI A4, size L, pair", {"material": "HPPE knit, nitrile coated palm", "cut_level": "ANSI A4", "size": "L"}, ["GLOVES,CUT RESISTANT", "level 4 cut gloves"]),
    ("Cut-resistant glove, ANSI A5, size XL, pair", {"cut_level": "ANSI A5", "size": "XL"}, ["GLOVES,CUT RESISTANT", "cut gloves"]),
    ("Coated work glove, nitrile-coated nylon, palm-dipped, size L, pair", {"material": "nylon knit, nitrile palm coating", "size": "L"}, ["GLOVES,COATED", "nitrile coated gloves", "palm dipped gloves"]),
    ("Coated work glove, nitrile-coated nylon, palm-dipped, size XL, pair", {"material": "nylon knit, nitrile palm coating", "size": "XL"}, ["GLOVES,COATED", "nitrile coated gloves"]),
    ("Cotton string-knit glove, 7-oz, hemmed cuff, one size, 12 pairs/dozen", {"material": "cotton/polyester", "weight_oz": 7, "size": "one size"}, ["GLOVES,COTTON", "string knit gloves", "cotton gloves"]),
    ("Cotton canvas work glove, knit wrist, size L, pair", {"material": "cotton canvas", "cuff": "knit wrist", "size": "L"}, ["GLOVES,CANVAS", "canvas gloves"]),
    ("Insulated cold-weather glove, waterproof, size L, pair", {"insulation": "thermal", "waterproof": True, "size": "L"}, ["GLOVES,COLD WEATHER", "winter work gloves"]),
    ("Mechanic's glove, synthetic leather palm, hook-and-loop wrist, size L, pair", {"material": "synthetic leather palm", "closure": "hook-and-loop", "size": "L"}, ["GLOVES,MECHANIC", "mechanics gloves"]),
    ("Heat-resistant glove, aramid, 14 in, size L, pair", {"material": "aramid", "length_in": 14, "size": "L"}, ["GLOVES,HEAT RESISTANT", "oven gloves", "heat gloves"]),
]:
    I("gloves", nm, sp, "PR", "1 pair" if nm.endswith("pair") else nm.split(",")[-1].strip(), kw, psc="8415", ao=("Leather" in nm or "Cotton" in nm or "Household" in nm or "Cotton canvas" in nm or "string" in nm), brands=["Ansell", "SHOWA", "MCR", "Memphis", "Wells Lamont"])

# ---------------------------------------------------------------- EYE / EAR
for nm, sp, kw in [
    ("Safety glasses, clear lens, anti-scratch, ANSI Z87.1", {"lens": "clear", "coating": "anti-scratch", "standard": "ANSI Z87.1"}, ["GLASSES,INDUSTRIAL", "safety glasses", "safety spectacles", "clear safety glasses"]),
    ("Safety glasses, gray tinted lens, anti-scratch, ANSI Z87.1", {"lens": "gray", "coating": "anti-scratch", "standard": "ANSI Z87.1"}, ["GLASSES,INDUSTRIAL", "sunglasses safety", "tinted safety glasses"]),
    ("Safety glasses, clear lens, anti-fog, ANSI Z87.1+", {"lens": "clear", "coating": "anti-fog", "standard": "ANSI Z87.1+"}, ["GLASSES,INDUSTRIAL", "anti-fog safety glasses"]),
    ("Safety glasses, amber/indoor-outdoor mirror lens, ANSI Z87.1", {"lens": "I/O mirror", "standard": "ANSI Z87.1"}, ["GLASSES,INDUSTRIAL", "mirror safety glasses"]),
    ("Over-the-glasses safety eyewear (OTG), clear, ANSI Z87.1", {"lens": "clear", "style": "fits over prescription", "standard": "ANSI Z87.1"}, ["GLASSES,INDUSTRIAL", "OTG safety glasses", "over glasses"]),
    ("Safety goggles, indirect vent, clear, anti-fog, ANSI Z87.1+", {"vent": "indirect", "lens": "clear", "coating": "anti-fog", "standard": "ANSI Z87.1+"}, ["GOGGLES,INDUSTRIAL", "safety goggles", "chemical splash goggles"]),
    ("Safety goggles, direct vent, clear, ANSI Z87.1", {"vent": "direct", "lens": "clear", "standard": "ANSI Z87.1"}, ["GOGGLES,INDUSTRIAL", "safety goggles", "dust goggles"]),
    ("Face shield, 8 in x 15.5 in, clear polycarbonate, with ratchet headgear", {"window": "8 x 15.5 in", "material": "polycarbonate", "headgear": "ratchet"}, ["FACE SHIELD", "faceshield", "grinding shield"]),
    ("Replacement face shield window, 8 x 15.5 in, clear", {"window": "8 x 15.5 in"}, ["FACE SHIELD", "replacement visor"]),
    ("Welding helmet, auto-darkening, shade 9-13", {"shade": "9-13", "type": "auto-darkening"}, ["HELMET,WELDER'S", "welding helmet", "auto darkening"]),
    ("Eye wash station, portable, 16 oz bottle, wall-mount", {"type": "eyewash bottle", "volume": "16 oz"}, ["EYEWASH", "eye wash", "eyewash station"]),
    ("Eyewash solution, sterile saline, 4 oz bottle", {"type": "sterile saline", "volume": "4 oz"}, ["EYEWASH,SOLUTION", "eye wash", "saline eye wash"]),
    ("Foam earplugs, disposable, uncorded, NRR 32, 200 pairs/box", {"type": "foam", "cord": "uncorded", "NRR_dB": 32, "box": 200}, ["EARPLUGS", "ear plugs", "foam ear plugs", "hearing protection"]),
    ("Foam earplugs, disposable, corded, NRR 29, 100 pairs/box", {"type": "foam", "cord": "corded", "NRR_dB": 29, "box": 100}, ["EARPLUGS", "corded ear plugs"]),
    ("Reusable earplugs, banded, NRR 24, pair", {"type": "banded semi-insert", "NRR_dB": 24}, ["EARPLUGS", "banded ear plugs", "reusable earplugs"]),
    ("Earmuffs, passive, headband, NRR 25-30", {"type": "over-the-head", "NRR_dB": "25-30"}, ["EARMUFF", "ear muffs", "hearing muffs", "ear defenders"]),
    ("Earmuffs, passive, folding, NRR 22-25", {"type": "folding", "NRR_dB": "22-25"}, ["EARMUFF", "folding ear muffs"]),
    ("Electronic earmuffs, sound-amplifying, NRR 22-25", {"type": "electronic", "NRR_dB": "22-25"}, ["EARMUFF", "electronic ear muffs"]),
]:
    I("eye-ear", nm, sp, "BX" if "/box" in nm else "PR" if ("glasses" in nm.lower() and "Replacement" not in nm) else "EA", nm.split(",")[-1].strip() if "/box" in nm else "1 each", kw, psc="4240",
      brands=["3M", "Honeywell", "Uvex", "Pyramex", "Howard Leight", "Peltor"], sds=("saline" in nm.lower() and False))

# ---------------------------------------------------------------- HEAD / HI-VIS
for nm, sp, kw in [
    ("Hard hat, Type I Class E, 4-point ratchet suspension, white", {"standard": "ANSI Z89.1 Type I Class E", "suspension": "4-point ratchet", "color": "white"}, ["HELMET,SAFETY", "hard hat", "safety helmet", "hardhat"]),
    ("Hard hat, Type I Class E, 4-point ratchet suspension, yellow", {"standard": "ANSI Z89.1 Type I Class E", "suspension": "4-point ratchet", "color": "yellow"}, ["HELMET,SAFETY", "hard hat"]),
    ("Hard hat, Type I Class E, 4-point ratchet suspension, orange", {"standard": "ANSI Z89.1 Type I Class E", "suspension": "4-point ratchet", "color": "orange"}, ["HELMET,SAFETY", "hard hat"]),
    ("Hard hat, Type I Class C, vented, 6-point suspension, blue", {"standard": "ANSI Z89.1 Type I Class C", "vented": True, "suspension": "6-point", "color": "blue"}, ["HELMET,SAFETY", "vented hard hat"]),
    ("Bump cap, lightweight, with ratchet, black", {"standard": "EN 812 (bump protection, not impact-rated)", "color": "black"}, ["CAP,BUMP", "bump cap"]),
    ("Hard hat liner, winter, flame-resistant", {"type": "winter liner"}, ["LINER,HARD HAT", "hard hat liner"]),
    ("Safety vest, hi-vis, ANSI Class 2, mesh, zipper, yellow/lime, size L/XL", {"standard": "ANSI/ISEA 107 Class 2", "color": "fluorescent yellow-green", "fabric": "mesh", "closure": "zipper", "size": "L/XL"}, ["VEST,HIGH VISIBILITY", "safety vest", "hi vis vest", "reflective vest", "construction vest"]),
    ("Safety vest, hi-vis, ANSI Class 2, mesh, hook-and-loop, orange, size 2XL/3XL", {"standard": "ANSI/ISEA 107 Class 2", "color": "fluorescent orange", "fabric": "mesh", "closure": "hook-and-loop", "size": "2XL/3XL"}, ["VEST,HIGH VISIBILITY", "safety vest", "orange safety vest"]),
    ("Safety vest, hi-vis, ANSI Class 2, solid, with pockets, yellow/lime, size L/XL", {"standard": "ANSI/ISEA 107 Class 2", "fabric": "solid", "pockets": "yes", "size": "L/XL"}, ["VEST,HIGH VISIBILITY", "safety vest"]),
    ("Safety vest, hi-vis, ANSI Class 3, with sleeves, yellow/lime, size L/XL", {"standard": "ANSI/ISEA 107 Class 3", "sleeves": "yes", "size": "L/XL"}, ["VEST,HIGH VISIBILITY", "class 3 vest"]),
    ("Hi-vis T-shirt, ANSI Class 2, short sleeve, yellow/lime, size L", {"standard": "ANSI/ISEA 107 Class 2", "sleeve": "short", "size": "L"}, ["SHIRT,HIGH VISIBILITY", "hi vis t shirt", "reflective shirt"]),
    ("Hi-vis jacket, ANSI Class 3, waterproof, with hood, yellow/lime, size L", {"standard": "ANSI/ISEA 107 Class 3", "waterproof": True, "size": "L"}, ["JACKET,HIGH VISIBILITY", "rain jacket hi vis"]),
    ("Hi-vis rain suit, 2-piece, ANSI Class 3, size L", {"standard": "ANSI/ISEA 107 Class 3", "pieces": 2, "size": "L"}, ["RAINSUIT", "rain gear hi vis"]),
    ("Knee pads, gel or foam, adjustable straps, pair", {"material": "gel/foam", "straps": "adjustable"}, ["PAD,KNEE", "knee pads"]),
    ("Safety lanyard / belt, reflective, 1.5 in", {"width_in": 1.5, "type": "reflective strap"}, ["BELT,REFLECTIVE", "reflective belt"]),
]:
    I("head-hivis", nm, sp, "EA", "1 each", kw, psc="4240" if "Hard" in nm or "Bump" in nm or "liner" in nm else "8415", brands=["MSA", "3M", "Honeywell", "ML Kishigo", "Occunomix"])

# ---------------------------------------------------------------- RESPIRATORY / APPAREL
for nm, sp, kw, unit, pk, sd in [
    ("Dust mask, disposable, nuisance dust, 2-strap, 50/box", {"filter": "nuisance dust (not NIOSH approved)", "straps": 2, "box": 50}, ["MASK,DUST", "dust mask", "nuisance dust mask"], "BX", "50/box", False),
    ("N95 particulate respirator, cup style, with exhalation valve, 20/box", {"class": "NIOSH N95", "style": "cup", "valve": "yes", "box": 20}, ["RESPIRATOR,N95", "N95", "particulate respirator", "N95 mask"], "BX", "20/box", False),
    ("N95 particulate respirator, cup style, no valve, 20/box", {"class": "NIOSH N95", "style": "cup", "valve": "no", "box": 20}, ["RESPIRATOR,N95", "N95 mask"], "BX", "20/box", False),
    ("N95 particulate respirator, flat-fold, 50/box", {"class": "NIOSH N95", "style": "flat-fold", "box": 50}, ["RESPIRATOR,N95", "flat fold N95"], "BX", "50/box", False),
    ("Half-mask elastomeric respirator, 2-cartridge, size M", {"type": "half-mask, reusable", "size": "M", "cartridges": 2}, ["RESPIRATOR,HALF MASK", "half face respirator"], "EA", "1 each", False),
    ("Half-mask elastomeric respirator, 2-cartridge, size L", {"type": "half-mask, reusable", "size": "L", "cartridges": 2}, ["RESPIRATOR,HALF MASK", "half face respirator"], "EA", "1 each", False),
    ("Cartridge, organic vapor / P100 combination, pair", {"type": "OV/P100", "pair": True}, ["CARTRIDGE,RESPIRATOR", "OV cartridge", "P100 filter"], "PR", "1 pair", False),
    ("Cartridge, P100 particulate filter, pair", {"type": "P100", "pair": True}, ["FILTER,RESPIRATOR", "P100 filter", "HEPA filter respirator"], "PR", "1 pair", False),
    ("Disposable coverall, SMS fabric, zipper front, hood, white, size L, 25/case", {"material": "SMS polypropylene", "hood": "yes", "size": "L", "case_pack": 25}, ["COVERALL,DISPOSABLE", "disposable coverall", "paint suit", "bunny suit"], "CS", "25/case", False),
    ("Disposable coverall, SMS fabric, zipper front, hood, white, size XL, 25/case", {"material": "SMS polypropylene", "hood": "yes", "size": "XL", "case_pack": 25}, ["COVERALL,DISPOSABLE", "disposable coverall"], "CS", "25/case", False),
    ("Disposable shoe covers, non-skid, polypropylene, 150 pairs/case", {"material": "polypropylene", "case_pack": 150}, ["COVER,SHOE", "shoe covers", "booties"], "CS", "150 pairs/case", False),
    ("Disposable sleeves, polyethylene, 18 in, 200/case", {"length_in": 18, "case_pack": 200}, ["SLEEVE,PROTECTIVE", "arm sleeves", "disposable sleeves"], "CS", "200/case", False),
    ("Disposable apron, polyethylene, 28 x 46 in, 1 mil, 100/case", {"size_in": "28 x 46", "thickness_mil": 1, "case_pack": 100}, ["APRON,DISPOSABLE", "poly apron", "disposable apron"], "CS", "100/case", False),
    ("Hairnet, bouffant cap, disposable, 21 in, 1,000/case", {"size_in": 21, "case_pack": 1000}, ["CAP,BOUFFANT", "hair net", "bouffant", "hair cover"], "CS", "1,000/case", False),
]:
    I("respiratory", nm, sp, unit, pk, kw, psc="4240" if "respirator" in nm.lower() or "mask" in nm.lower() or "Cartridge" in nm else "8415", brands=["3M", "Honeywell", "Moldex"] if "N95" in nm or "respirator" in nm.lower() or "Cartridge" in nm or "Dust" in nm else None)

# ---------------------------------------------------------------- SITE SAFETY
for nm, sp, kw, sds in [
    ("Traffic cone, 18 in, orange, PVC, reflective collar", {"height_in": 18, "color": "orange", "collar": "reflective"}, ["CONE,TRAFFIC", "safety cone", "traffic cone"], False),
    ("Traffic cone, 28 in, orange, PVC, 2 reflective collars", {"height_in": 28, "color": "orange", "collar": "2 reflective"}, ["CONE,TRAFFIC", "traffic cone"], False),
    ("Barricade tape, 3 in x 1,000 ft, 'CAUTION', yellow", {"width_in": 3, "length_ft": 1000, "message": "CAUTION", "color": "yellow"}, ["TAPE,BARRICADE", "caution tape", "barrier tape"], False),
    ("Barricade tape, 3 in x 1,000 ft, 'DANGER', red", {"width_in": 3, "length_ft": 1000, "message": "DANGER", "color": "red"}, ["TAPE,BARRICADE", "danger tape"], False),
    ("Floor marking tape, 2 in x 108 ft, yellow vinyl", {"width_in": 2, "length_ft": 108, "color": "yellow"}, ["TAPE,MARKING", "floor tape", "safety tape", "aisle marking tape"], False),
    ("Anti-slip safety tape, 2 in x 60 ft, black grit", {"width_in": 2, "length_ft": 60, "color": "black"}, ["TAPE,ANTISKID", "grip tape", "non-slip tape"], False),
    ("Universal spill kit, 20 gal capacity, in bag", {"capacity_gal": 20, "absorbs": "oil, water, coolant, mild chemicals"}, ["KIT,SPILL", "spill kit", "spill response kit"], True),
    ("Absorbent pads, universal, 15 x 19 in, 100/bale", {"size_in": "15 x 19", "pack": 100}, ["PAD,ABSORBENT", "sorbent pad", "absorbent pad"], True),
    ("Absorbent pads, oil-only, 15 x 19 in, 100/bale", {"size_in": "15 x 19", "pack": 100, "absorbs": "oil only"}, ["PAD,ABSORBENT", "oil pad"], True),
    ("Absorbent sock/boom, 3 in x 4 ft, 12/case", {"size": "3 in x 4 ft", "case_pack": 12}, ["BOOM,ABSORBENT", "absorbent sock", "spill sock"], True),
    ("Fire extinguisher, ABC dry chemical, 5 lb, wall bracket", {"class": "ABC", "agent": "dry chemical", "weight_lb": 5, "rating": "3-A:40-B:C approx.", "bracket": "included"}, ["EXTINGUISHER,FIRE", "fire extinguisher", "ABC extinguisher"], False),
    ("Fire extinguisher, ABC dry chemical, 10 lb, wall bracket", {"class": "ABC", "agent": "dry chemical", "weight_lb": 10, "bracket": "included"}, ["EXTINGUISHER,FIRE", "fire extinguisher"], False),
    ("Fire extinguisher, CO2, 10 lb, class BC", {"class": "BC", "agent": "CO2", "weight_lb": 10}, ["EXTINGUISHER,FIRE", "CO2 extinguisher"], False),
    ("Fire extinguisher cabinet, surface-mount, for 10 lb", {"fits_lb": 10}, ["CABINET,EXTINGUISHER", "extinguisher cabinet"], False),
    ("Exit sign, LED, universal mount, red letters, battery backup", {"light": "LED", "color": "red", "backup": "battery", "housing": "thermoplastic"}, ["SIGN,EXIT", "exit sign", "emergency exit light"], False),
    ("Emergency light, twin-head LED, battery backup, wall-mount", {"light": "LED", "heads": 2, "backup": "battery"}, ["LIGHT,EMERGENCY", "emergency lights", "bug eyes"], False),
    ("Safety sign, aluminum, 'EXIT', 10 x 14 in", {"size_in": "10 x 14", "material": "aluminum"}, ["SIGN,EXIT", "exit sign"], False),
    ("Wet floor sign, A-frame, 'CAUTION WET FLOOR', English/Spanish, yellow", {"height_in": 25, "language": "English/Spanish"}, ["SIGN,CAUTION", "wet floor sign"], False),
    ("Lockout tagout kit, padlocks and hasp, basic", {"contents": "padlocks, hasp, tags"}, ["KIT,LOCKOUT", "LOTO kit", "lock out tag out"], False),
]:
    I("site-safety", nm, sp, "EA" if "/bale" not in nm and "/case" not in nm else "BL" if "bale" in nm else "CS", nm.split(",")[-1].strip() if ("/bale" in nm or "/case" in nm) else "1 each", kw,
      psc="4210" if "extinguisher" in nm.lower() and "cabinet" not in nm.lower() else "9905" if ("sign" in nm.lower() or "tape" in nm.lower()) else "4240" if "spill" in nm.lower() or "Absorbent" in nm or "sock" in nm else "6230" if "light" in nm.lower() else "4240",
      sds=sds, brands=["Brady", "Kidde", "Amerex", "Oil-Dri"] if "xtinguisher" in nm else None)

# ---------------------------------------------------------------- MEDICAL: exam gloves
for mat, mil, col, pk in [("nitrile", "3.5-4", "blue", "100/box"), ("vinyl", "4-5", "clear", "100/box"), ("latex", "5", "natural", "100/box")]:
    for sz in ("S", "M", "L", "XL"):
        if mat == "latex" and sz in ("XL",): continue
        I("exam-gloves", f"Exam glove, {mat}, powder-free, {mil} mil, {col}, non-sterile, size {sz}, {pk}",
          {"material": mat, "powder": "powder-free", "thickness_mil": mil, "color": col, "size": sz, "sterile": False, "grade": "medical exam (FDA 510(k) cleared)", "box": 100, "case_pack": "10 boxes/case"},
          "BX", pk, ["GLOVES,EXAMINATION", "GLOVES,SURGICAL" if False else "exam gloves", f"{mat} exam gloves", "medical gloves"], psc="6515", brands=["Medline", "Ansell", "Cardinal Health", "Kimberly-Clark"])

# ---------------------------------------------------------------- MEDICAL: first aid
for nm, sp, kw in [
    ("First aid kit, ANSI/ISEA Z308.1 Class A, 25 person, plastic case", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 25, "case": "plastic"}, ["KIT,FIRST AID", "first aid kit", "FIRST AID KIT,GENERAL"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class B, 50 person, metal cabinet", {"standard": "ANSI/ISEA Z308.1 Class B", "persons": 50, "case": "metal cabinet"}, ["KIT,FIRST AID", "first aid cabinet", "first aid station"]),
    ("First aid kit, personal/vehicle, 10 person, soft case", {"persons": 10, "case": "soft"}, ["KIT,FIRST AID", "vehicle first aid kit", "travel first aid kit"]),
    ("First aid refill pack, ANSI Class A, 25 person", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 25}, ["REFILL,FIRST AID", "first aid refill"]),
    ("Adhesive bandage strips, 1 x 3 in, fabric, 100/box", {"size_in": "1 x 3", "material": "fabric", "box": 100}, ["BANDAGE,ADHESIVE", "band aids", "adhesive bandage", "plasters"]),
    ("Adhesive bandage strips, 3/4 x 3 in, plastic, 100/box", {"size_in": "0.75 x 3", "material": "plastic", "box": 100}, ["BANDAGE,ADHESIVE", "band aids"]),
    ("Gauze pad, sterile, 4 x 4 in, 2/pack, 25 packs/box", {"size_in": "4 x 4", "sterile": True, "ply": 12, "box": 25}, ["GAUZE,PAD", "gauze pad", "gauze sponge"]),
    ("Gauze sponge, non-sterile, 4 x 4 in, 12-ply, 200/pack", {"size_in": "4 x 4", "sterile": False, "ply": 12, "pack": 200}, ["GAUZE,PAD", "gauze sponge non sterile"]),
    ("Medical tape, paper, 1 in x 10 yd, 12 rolls/box", {"width_in": 1, "length_yd": 10, "material": "paper", "box": 12}, ["TAPE,SURGICAL", "paper tape", "medical tape", "micropore"]),
    ("Elastic bandage, 3 in x 5 yd, with clips", {"width_in": 3, "length_yd": 5}, ["BANDAGE,ELASTIC", "ace wrap", "elastic wrap"]),
    ("Elastic bandage, 4 in x 5 yd, with clips", {"width_in": 4, "length_yd": 5}, ["BANDAGE,ELASTIC", "ace wrap"]),
    ("Triangular bandage, 40 x 40 x 56 in, muslin", {"size_in": "40 x 40 x 56", "material": "muslin"}, ["BANDAGE,TRIANGULAR", "sling bandage"]),
    ("Alcohol prep pads, 70% isopropyl, 200/box", {"alcohol": "70% isopropyl", "box": 200}, ["PAD,ALCOHOL", "alcohol wipes", "alcohol swab", "prep pad"]),
    ("Antiseptic towelette, BZK, 100/box", {"agent": "benzalkonium chloride", "box": 100}, ["WIPE,ANTISEPTIC", "BZK wipes", "antiseptic wipes"]),
    ("Antibiotic ointment, triple, 0.9 g packets, 144/box", {"packet_g": 0.9, "box": 144}, ["OINTMENT,ANTIBIOTIC", "triple antibiotic ointment", "first aid cream"]),
    ("Burn gel packets, 3.5 g, 25/box", {"packet_g": 3.5, "box": 25}, ["GEL,BURN", "burn gel", "burn relief"]),
    ("Instant cold pack, 5 x 6 in, 24/case", {"size_in": "5 x 6", "case_pack": 24}, ["PACK,COLD", "ice pack", "instant ice pack", "cold pack"]),
    ("CPR face shield / pocket mask with one-way valve", {"type": "pocket mask", "valve": "one-way"}, ["MASK,CPR", "CPR mask", "rescue breathing"]),
    ("Face mask, procedure, ear loop, ASTM Level 1, 50/box", {"standard": "ASTM F2100 Level 1", "closure": "ear loop", "box": 50}, ["MASK,SURGICAL", "face mask", "procedure mask", "surgical mask"]),
    ("Sharps container, 5 qt, wall-mount, red", {"capacity_qt": 5, "color": "red"}, ["CONTAINER,SHARPS", "sharps container", "needle disposal"]),
    ("Digital thermometer, oral/axillary, 10/box", {"type": "digital", "box": 10}, ["THERMOMETER,CLINICAL", "digital thermometer"]),
    ("Tongue depressors, wood, non-sterile, 500/box", {"material": "wood", "box": 500}, ["DEPRESSOR,TONGUE", "tongue blade"]),
    ("Cotton-tipped applicators, 6 in, non-sterile, 1,000/box", {"length_in": 6, "box": 1000}, ["APPLICATOR,COTTON TIPPED", "swab sticks"]),
]:
    I("first-aid", nm, sp, "BX" if "/box" in nm else "KT" if "kit" in nm.lower() or "refill" in nm.lower() else "EA", nm.split(",")[-1].strip() if "/box" in nm else "1 each", kw, psc="6545" if "kit" in nm.lower() or "Refill" in nm or "refill" in nm else "6510" if "andage" in nm or "auze" in nm or "tape" in nm.lower() else "6515", naics="423450", sds=any(x in nm for x in ("Alcohol", "ointment", "Antiseptic", "Burn gel")),
      brands=["Johnson & Johnson", "Medline", "First Aid Only", "Zee Medical"] if "kit" in nm.lower() or "bandage" in nm.lower() else None)

# ---------------------------------------------------------------- DISPOSABLE BATTERIES
for sz, qty in [("AA", 4), ("AA", 8), ("AA", 24), ("AA", 48), ("AAA", 4), ("AAA", 8), ("AAA", 24), ("C", 8), ("D", 8), ("9V", 4), ("9V", 12)]:
    I("alkaline-lithium", f"Alkaline battery, {sz}, 1.5 V, {qty}/pack" if sz != "9V" else f"Alkaline battery, 9V, {qty}/pack",
      {"chemistry": "alkaline", "size": sz, "voltage_v": 9 if sz == "9V" else 1.5, "pack": qty}, "PK", f"{qty}/pack",
      ["BATTERY,NONRECHARGEABLE", f"{sz} battery", "alkaline battery", "dry cell battery"] + (["double A"] if sz == "AA" else ["triple A"] if sz == "AAA" else []), psc="6135", sds=True, ao=sz in ("AA", "AAA", "C", "D", "9V"), brands=["Duracell", "Energizer", "Rayovac", "Panasonic"])
for nm, sp, kw in [
    ("Lithium battery, AA, 1.5 V, 8/pack", {"chemistry": "lithium iron disulfide", "size": "AA", "voltage_v": 1.5, "pack": 8}, ["BATTERY,NONRECHARGEABLE", "lithium AA", "AA lithium"]),
    ("Lithium battery, AAA, 1.5 V, 8/pack", {"chemistry": "lithium iron disulfide", "size": "AAA", "voltage_v": 1.5, "pack": 8}, ["BATTERY,NONRECHARGEABLE", "lithium AAA"]),
    ("Lithium coin cell, CR2032, 3 V, 4/pack", {"chemistry": "lithium manganese dioxide", "size": "CR2032", "voltage_v": 3, "pack": 4}, ["BATTERY,NONRECHARGEABLE", "coin cell", "button cell", "CR2032"]),
    ("Lithium coin cell, CR2025, 3 V, 4/pack", {"chemistry": "lithium manganese dioxide", "size": "CR2025", "voltage_v": 3, "pack": 4}, ["BATTERY,NONRECHARGEABLE", "coin cell", "CR2025"]),
    ("Lithium coin cell, CR2016, 3 V, 4/pack", {"chemistry": "lithium manganese dioxide", "size": "CR2016", "voltage_v": 3, "pack": 4}, ["BATTERY,NONRECHARGEABLE", "coin cell", "CR2016"]),
    ("Lithium battery, CR123A, 3 V, 2/pack", {"chemistry": "lithium manganese dioxide", "size": "CR123A", "voltage_v": 3, "pack": 2}, ["BATTERY,NONRECHARGEABLE", "CR123A", "123 battery", "camera battery"]),
    ("Lithium battery, 9V, 1/pack", {"chemistry": "lithium", "size": "9V", "voltage_v": 9, "use": "smoke alarms"}, ["BATTERY,NONRECHARGEABLE", "9V lithium", "smoke alarm battery"]),
    ("Alkaline battery, 6 V lantern, spring terminal", {"chemistry": "alkaline", "size": "lantern 6V (908 type)", "voltage_v": 6}, ["BATTERY,NONRECHARGEABLE", "lantern battery", "6V battery"]),
    ("Alkaline battery, A23, 12 V, 2/pack", {"chemistry": "alkaline", "size": "A23", "voltage_v": 12}, ["BATTERY,NONRECHARGEABLE", "A23", "remote battery"]),
    ("Alkaline button cell, LR44 / A76, 1.5 V, 2/pack", {"chemistry": "alkaline", "size": "LR44", "voltage_v": 1.5}, ["BATTERY,NONRECHARGEABLE", "LR44", "button cell"]),
    ("Zinc-air hearing aid battery, size 312, 60/box", {"chemistry": "zinc-air", "size": "312", "box": 60}, ["BATTERY,NONRECHARGEABLE", "hearing aid battery"]),
]:
    I("alkaline-lithium", nm, sp, "PK", nm.split(",")[-1].strip(), kw, psc="6135", sds=True, brands=["Duracell", "Energizer", "Rayovac", "Panasonic"])

# ---------------------------------------------------------------- RECHARGEABLE
for nm, sp, kw in [
    ("Rechargeable battery, NiMH, AA, 2,000 mAh+, 4/pack", {"chemistry": "NiMH", "size": "AA", "capacity_mAh": "2000+", "pack": 4}, ["BATTERY,STORAGE", "rechargeable AA", "NiMH AA"]),
    ("Rechargeable battery, NiMH, AAA, 750 mAh+, 4/pack", {"chemistry": "NiMH", "size": "AAA", "capacity_mAh": "750+", "pack": 4}, ["BATTERY,STORAGE", "rechargeable AAA", "NiMH AAA"]),
    ("Rechargeable battery, NiMH, C, 4,000 mAh+, 2/pack", {"chemistry": "NiMH", "size": "C", "pack": 2}, ["BATTERY,STORAGE", "rechargeable C"]),
    ("Rechargeable battery, NiMH, D, 8,000 mAh+, 2/pack", {"chemistry": "NiMH", "size": "D", "pack": 2}, ["BATTERY,STORAGE", "rechargeable D"]),
    ("Battery charger, NiMH/NiCd, 4-bay AA/AAA", {"bays": 4, "fits": "AA, AAA"}, ["CHARGER,BATTERY", "battery charger", "AA charger"]),
    ("Sealed lead-acid battery, 12 V, 7 Ah, F1 terminal", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 12, "capacity_Ah": 7, "terminal": "F1"}, ["BATTERY,STORAGE", "SLA battery", "UPS battery", "alarm battery", "12V 7Ah"]),
    ("Sealed lead-acid battery, 12 V, 7 Ah, F2 terminal", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 12, "capacity_Ah": 7, "terminal": "F2"}, ["BATTERY,STORAGE", "SLA battery", "UPS battery"]),
    ("Sealed lead-acid battery, 12 V, 9 Ah, F2 terminal", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 12, "capacity_Ah": 9, "terminal": "F2"}, ["BATTERY,STORAGE", "SLA battery", "UPS battery", "12V 9Ah"]),
    ("Sealed lead-acid battery, 12 V, 18 Ah, F2 terminal", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 12, "capacity_Ah": 18, "terminal": "F2"}, ["BATTERY,STORAGE", "SLA battery", "UPS battery", "12V 18Ah"]),
    ("Sealed lead-acid battery, 6 V, 12 Ah", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 6, "capacity_Ah": 12}, ["BATTERY,STORAGE", "SLA battery", "6V 12Ah"]),
    ("Sealed lead-acid battery, 12 V, 35 Ah, deep cycle", {"chemistry": "sealed lead-acid (AGM)", "voltage_v": 12, "capacity_Ah": 35}, ["BATTERY,STORAGE", "deep cycle battery"]),
    ("Automotive battery, 12 V, group 24F or 35, wet cell, per vehicle model", {"voltage_v": 12, "type": "wet cell starting battery", "group": "buyer specifies"}, ["BATTERY,STORAGE", "car battery", "vehicle battery", "automotive battery"]),
]:
    I("rechargeable", nm, sp, "EA" if "pack" not in nm else "PK", nm.split(",")[-1].strip() if "pack" in nm else "1 each", kw,
      psc="6130" if "Charger" in nm or "charger" in nm else "6140", sds="harger" not in nm, brands=["Duracell", "Energizer", "Panasonic", "Eneloop"] if "NiMH" in nm else ["APC", "Interstate", "CSB", "Power-Sonic"] if "lead" in nm else None)

# ---------------------------------------------------------------- LED LAMPS
for nm, sp in [
    ("LED lamp, A19, 60 W equivalent, 800 lumens, 9-10 W, 2700 K, E26, dimmable", {"shape": "A19", "watt_equiv": 60, "lumens": 800, "watts": "9-10", "cct_K": 2700, "base": "E26", "dimmable": True}),
    ("LED lamp, A19, 60 W equivalent, 800 lumens, 9-10 W, 3000 K, E26", {"shape": "A19", "watt_equiv": 60, "lumens": 800, "watts": "9-10", "cct_K": 3000, "base": "E26"}),
    ("LED lamp, A19, 60 W equivalent, 800 lumens, 9-10 W, 4000 K, E26", {"shape": "A19", "watt_equiv": 60, "lumens": 800, "watts": "9-10", "cct_K": 4000, "base": "E26"}),
    ("LED lamp, A19, 60 W equivalent, 800 lumens, 9-10 W, 5000 K, E26", {"shape": "A19", "watt_equiv": 60, "lumens": 800, "watts": "9-10", "cct_K": 5000, "base": "E26"}),
    ("LED lamp, A19, 75 W equivalent, 1,100 lumens, 11-12 W, 4000 K, E26", {"shape": "A19", "watt_equiv": 75, "lumens": 1100, "watts": "11-12", "cct_K": 4000, "base": "E26"}),
    ("LED lamp, A19, 100 W equivalent, 1,600 lumens, 14-16 W, 5000 K, E26", {"shape": "A19", "watt_equiv": 100, "lumens": 1600, "watts": "14-16", "cct_K": 5000, "base": "E26"}),
    ("LED lamp, A21, 150 W equivalent, 2,600 lumens, 5000 K, E26", {"shape": "A21", "watt_equiv": 150, "lumens": 2600, "cct_K": 5000, "base": "E26"}),
    ("LED lamp, BR30 reflector, 65 W equivalent, 650 lumens, 3000 K, E26, dimmable", {"shape": "BR30", "watt_equiv": 65, "lumens": 650, "cct_K": 3000, "base": "E26", "dimmable": True}),
    ("LED lamp, BR40 reflector, 90 W equivalent, 1,000 lumens, 5000 K, E26", {"shape": "BR40", "watt_equiv": 90, "lumens": 1000, "cct_K": 5000, "base": "E26"}),
    ("LED lamp, PAR38 flood, 90 W equivalent, 1,200 lumens, 4000 K, E26, wet location", {"shape": "PAR38", "watt_equiv": 90, "lumens": 1200, "cct_K": 4000, "base": "E26", "location": "wet rated"}),
    ("LED lamp, PAR30 short neck, 75 W equivalent, 3000 K, E26", {"shape": "PAR30", "watt_equiv": 75, "cct_K": 3000, "base": "E26"}),
    ("LED lamp, MR16, 50 W equivalent, 500 lumens, 12 V, GU5.3, 3000 K", {"shape": "MR16", "watt_equiv": 50, "lumens": 500, "voltage_V": 12, "base": "GU5.3", "cct_K": 3000}),
    ("LED lamp, GU10, 50 W equivalent, 400 lumens, 120 V, 3000 K", {"shape": "GU10", "watt_equiv": 50, "lumens": 400, "base": "GU10", "cct_K": 3000}),
    ("LED lamp, candelabra B11, 40 W equivalent, 350 lumens, E12, 2700 K", {"shape": "B11 / candle", "watt_equiv": 40, "lumens": 350, "base": "E12", "cct_K": 2700}),
    ("LED lamp, globe G25, 40 W equivalent, 450 lumens, E26, 2700 K", {"shape": "G25", "watt_equiv": 40, "lumens": 450, "base": "E26", "cct_K": 2700}),
    ("LED lamp, A15 appliance / ceiling fan, 40 W equivalent, E26", {"shape": "A15", "watt_equiv": 40, "base": "E26"}),
    ("LED lamp, T8 tube, 4 ft, 15-18 W, 4000 K, type A (plug and play, works with existing ballast)", {"shape": "T8 linear 4 ft", "watts": "15-18", "cct_K": 4000, "type": "A (ballast compatible)", "base": "G13"}),
    ("LED lamp, T8 tube, 4 ft, 15-18 W, 5000 K, type B (direct wire, ballast bypass)", {"shape": "T8 linear 4 ft", "watts": "15-18", "cct_K": 5000, "type": "B (ballast bypass)", "base": "G13"}),
    ("LED lamp, T8 tube, 4 ft, 15-18 W, 4000 K, type B (direct wire, ballast bypass)", {"shape": "T8 linear 4 ft", "watts": "15-18", "cct_K": 4000, "type": "B (ballast bypass)", "base": "G13"}),
    ("LED lamp, T8 tube, 4 ft, 15-18 W, 5000 K, type A+B hybrid", {"shape": "T8 linear 4 ft", "watts": "15-18", "cct_K": 5000, "type": "hybrid A+B", "base": "G13"}),
    ("LED lamp, T8 tube, 2 ft, 8-10 W, 4000 K, type B", {"shape": "T8 linear 2 ft", "watts": "8-10", "cct_K": 4000, "type": "B", "base": "G13"}),
    ("LED lamp, T5 tube, 4 ft, 14-18 W, 4000 K", {"shape": "T5 linear 4 ft", "watts": "14-18", "cct_K": 4000, "base": "G5"}),
    ("LED lamp, high-bay lamp, 100 W, 5000 K, E39 mogul base", {"shape": "high-bay", "watts": 100, "cct_K": 5000, "base": "E39"}),
    ("LED lamp, corn type retrofit, 54-80 W, 5000 K, E26/E39", {"shape": "corn / retrofit", "watts": "54-80", "cct_K": 5000, "base": "E26/E39"}),
    ("LED lamp, A19 emergency (battery backup), 9 W, E26, 5000 K", {"shape": "A19", "watts": 9, "cct_K": 5000, "base": "E26", "feature": "battery backup"}),
    ("LED lamp, 2-pin or 4-pin PL-L / CFL replacement, 4-pin, 18-26 W, 4000 K", {"shape": "PL-L plug-in", "pins": 4, "cct_K": 4000}),
    ("Fluorescent lamp, T8, 4 ft, 32 W, 4100 K, medium bi-pin", {"shape": "T8 linear 4 ft", "watts": 32, "cct_K": 4100, "base": "medium bi-pin G13", "type": "fluorescent", "note": "mercury-containing, universal waste"}),
    ("Fluorescent lamp, T12, 4 ft, 40 W, cool white", {"shape": "T12 linear 4 ft", "watts": 40, "cct": "cool white", "type": "fluorescent", "note": "legacy, limited availability"}),
    ("Incandescent / halogen A19, 43 W (60 W equivalent), E26", {"shape": "A19", "watts": 43, "base": "E26", "type": "halogen"}),
]:
    ns = nm
    I("led-lamps", ns, sp, "EA" if "tube" not in nm and "Fluor" not in nm else "CS" if ("T8" in nm or "T12" in nm or "Fluorescent" in nm) else "EA", "per lamp, packs vary",
      ["LAMP,ELECTRIC", "LED bulb", "light bulb", "LED lamp", "lamp", "bulb"] + (["LAMP,FLUORESCENT", "fluorescent tube", "linear LED tube"] if ("T8" in nm or "T12" in nm or "T5" in nm) else []),
      psc="6240", naics="423610", brands=["GE", "Philips", "Sylvania", "Feit", "Cree"])

# ---------------------------------------------------------------- FIXTURES / FLASHLIGHTS
for nm, sp, kw, psc in [
    ("LED flat panel, 2 x 4 ft, 40 W, 4000 K, 0-10V dimming, recessed", {"size_ft": "2 x 4", "watts": 40, "cct_K": 4000, "mount": "recessed grid"}, ["FIXTURE,LIGHTING", "LED troffer", "LED panel", "drop ceiling light"], "6210"),
    ("LED flat panel, 2 x 2 ft, 30-40 W, 4000 K, recessed", {"size_ft": "2 x 2", "watts": "30-40", "cct_K": 4000}, ["FIXTURE,LIGHTING", "LED panel"], "6210"),
    ("LED wraparound / strip fixture, 4 ft, 40 W, 4000 K", {"length_ft": 4, "watts": 40, "cct_K": 4000}, ["FIXTURE,LIGHTING", "LED strip light", "shop light"], "6210"),
    ("LED shop light, 4 ft, linkable, 40 W, 5000 K", {"length_ft": 4, "watts": 40, "cct_K": 5000, "linkable": True}, ["FIXTURE,LIGHTING", "shop light"], "6210"),
    ("LED high-bay fixture, 150 W, 5000 K, 0-10V dimming", {"watts": 150, "cct_K": 5000, "lumens": "approx. 20,000"}, ["FIXTURE,LIGHTING", "high bay", "warehouse light"], "6210"),
    ("LED wall pack, 30 W, 5000 K, photocell", {"watts": 30, "cct_K": 5000, "photocell": True}, ["FIXTURE,LIGHTING", "wall pack", "security light", "outdoor wall light"], "6210"),
    ("LED flood light, 50 W, 5000 K, outdoor", {"watts": 50, "cct_K": 5000}, ["FIXTURE,LIGHTING", "flood light"], "6210"),
    ("LED area light, 100 W, 5000 K, arm mount", {"watts": 100, "cct_K": 5000, "mount": "arm"}, ["FIXTURE,LIGHTING", "parking lot light", "shoebox light"], "6210"),
    ("Flashlight, LED, handheld, 2-D cell, aluminum, 300 lumens", {"light": "LED", "lumens": 300, "power": "2 D cells"}, ["FLASHLIGHT", "flashlight", "torch"], "6230"),
    ("Flashlight, LED, handheld, 3-AA, 200 lumens", {"light": "LED", "lumens": 200, "power": "3 AA cells"}, ["FLASHLIGHT", "flashlight"], "6230"),
    ("Flashlight, LED, rechargeable, tactical, 1,000 lumens", {"light": "LED", "lumens": 1000, "power": "rechargeable"}, ["FLASHLIGHT", "tactical flashlight", "rechargeable flashlight"], "6230"),
    ("Headlamp, LED, 3-AAA, 250 lumens", {"light": "LED", "lumens": 250, "power": "3 AAA cells"}, ["FLASHLIGHT,HEAD", "headlamp", "head lamp"], "6230"),
    ("Lantern, LED, battery-powered, 500 lumens", {"light": "LED", "lumens": 500}, ["LANTERN,ELECTRIC", "camp lantern", "LED lantern"], "6230"),
    ("Work light, LED, portable, 20 W, with stand or hanger", {"watts": 20, "style": "portable work light"}, ["LIGHT,WORK", "work light", "job site light"], "6230"),
]:
    I("fixtures", nm, sp, "EA", "1 each", kw, psc=psc, brands=["Maglite", "Streamlight", "Energizer", "Lithonia", "Cree", "Philips"] if psc == "6230" else ["Lithonia", "Philips", "Cree", "GE"], sds=False)

# ---------------------------------------------------------------- CORDS / POWER
for nm, sp, kw in [
    ("Extension cord, 16/3 SJTW, 25 ft, 3-prong, orange, indoor/outdoor", {"gauge": "16/3", "length_ft": 25, "jacket": "SJTW", "rating_A": 13}, ["CORD,EXTENSION", "extension cord", "power cord"]),
    ("Extension cord, 14/3 SJTW, 50 ft, 3-prong, orange, indoor/outdoor", {"gauge": "14/3", "length_ft": 50, "jacket": "SJTW", "rating_A": 15}, ["CORD,EXTENSION", "extension cord"]),
    ("Extension cord, 12/3 SJTW, 100 ft, 3-prong, orange, heavy-duty", {"gauge": "12/3", "length_ft": 100, "jacket": "SJTW", "rating_A": 15}, ["CORD,EXTENSION", "heavy duty extension cord"]),
    ("Extension cord, 16/3, 6 ft, indoor, white", {"gauge": "16/3", "length_ft": 6, "use": "indoor"}, ["CORD,EXTENSION", "short extension cord"]),
    ("Power strip, 6-outlet, 6 ft cord, 15 A, 900-1,080 joules surge protection", {"outlets": 6, "cord_ft": 6, "surge_joules": "900-1080"}, ["POWER STRIP", "surge protector", "power bar", "surge suppressor"]),
    ("Power strip, 12-outlet, 8 ft cord, 15 A, surge protected", {"outlets": 12, "cord_ft": 8, "surge_joules": "up to 2000"}, ["POWER STRIP", "surge protector"]),
    ("Power strip, 6-outlet, 25 ft cord, metal housing, workshop", {"outlets": 6, "cord_ft": 25, "housing": "metal"}, ["POWER STRIP", "workshop power strip"]),
    ("Power cord, replacement, 3-prong, 6 ft, 18/3 (computer/monitor)", {"gauge": "18/3", "length_ft": 6, "ends": "NEMA 5-15P to C13"}, ["CORD,POWER", "computer power cord", "IEC cord"]),
    ("Outlet adapter, 3-prong to 2-prong, grounding", {"type": "grounding adapter"}, ["ADAPTER,ELECTRICAL", "cheater plug"]),
    ("Timer, plug-in, 24-hour mechanical, grounded", {"type": "mechanical 24-hour"}, ["TIMER,PLUG IN", "outlet timer"]),
    ("Cord reel, retractable, 12/3 x 50 ft, 4-outlet", {"gauge": "12/3", "length_ft": 50, "outlets": 4}, ["REEL,CORD", "cord reel"]),
    ("Cord cover / cable protector, 5-channel, 36 in", {"channels": 5, "length_in": 36}, ["PROTECTOR,CABLE", "cord cover", "cable cover", "floor cord cover"]),
]:
    I("cords-power", nm, sp, "EA", "1 each", kw, psc="6150", brands=["Southwire", "Coleman Cable", "Belkin", "Tripp Lite", "APC"] if "Power strip" in nm else ["Southwire", "Coleman Cable"])

# ---------------------------------------------------------------- WRENCHES / SOCKETS
for nm, sp, kw in [
    ("Combination wrench set, SAE, 8-piece, 3/8 to 3/4 in, polished", {"drive": "n/a", "standard": "SAE", "pieces": 8, "range": "3/8-3/4 in"}, ["WRENCH SET", "combination wrench set", "SAE wrench set", "box and open end"]),
    ("Combination wrench set, SAE, 14-piece, 1/4 to 1 in", {"standard": "SAE", "pieces": 14, "range": "1/4-1 in"}, ["WRENCH SET", "combination wrench set"]),
    ("Combination wrench set, metric, 12-piece, 8 to 19 mm", {"standard": "metric", "pieces": 12, "range": "8-19 mm"}, ["WRENCH SET", "metric wrench set"]),
    ("Combination wrench set, metric, 14-piece, 6 to 19 mm", {"standard": "metric", "pieces": 14, "range": "6-19 mm"}, ["WRENCH SET", "metric wrench set"]),
    ("Adjustable wrench, 6 in, chrome", {"length_in": 6, "capacity_in": 0.75}, ["WRENCH,ADJUSTABLE", "crescent wrench", "adjustable wrench"]),
    ("Adjustable wrench, 10 in, chrome", {"length_in": 10, "capacity_in": 1.125}, ["WRENCH,ADJUSTABLE", "crescent wrench"]),
    ("Adjustable wrench, 12 in, chrome", {"length_in": 12, "capacity_in": 1.375}, ["WRENCH,ADJUSTABLE", "crescent wrench"]),
    ("Pipe wrench, 14 in, cast iron or aluminum, straight", {"length_in": 14, "capacity_in": 2}, ["WRENCH,PIPE", "pipe wrench", "Stillson"]),
    ("Pipe wrench, 18 in, cast iron or aluminum, straight", {"length_in": 18, "capacity_in": 2.5}, ["WRENCH,PIPE", "pipe wrench"]),
    ("Socket set, 1/4 in drive, SAE and metric, 40-piece", {"drive_in": 0.25, "pieces": 40, "standard": "SAE and metric"}, ["SOCKET SET", "socket wrench set", "ratchet set"]),
    ("Socket set, 3/8 in drive, SAE and metric, 70-piece", {"drive_in": 0.375, "pieces": 70, "standard": "SAE and metric"}, ["SOCKET SET", "socket wrench set", "mechanics set"]),
    ("Socket set, 1/2 in drive, SAE and metric, 40-piece", {"drive_in": 0.5, "pieces": 40, "standard": "SAE and metric"}, ["SOCKET SET", "socket wrench set"]),
    ("Ratchet, 3/8 in drive, 72-tooth, quick release", {"drive_in": 0.375, "teeth": 72}, ["WRENCH,RATCHET", "ratchet handle", "socket ratchet"]),
    ("Ratchet, 1/2 in drive, 72-tooth, 10 in", {"drive_in": 0.5, "teeth": 72}, ["WRENCH,RATCHET", "ratchet"]),
    ("Hex key (Allen) wrench set, SAE, 9-piece, L-shaped", {"standard": "SAE", "pieces": 9, "range": "1/16-3/8 in"}, ["WRENCH,HEX", "allen wrench set", "hex key set", "allen keys"]),
    ("Hex key (Allen) wrench set, metric, 9-piece, L-shaped", {"standard": "metric", "pieces": 9, "range": "1.5-10 mm"}, ["WRENCH,HEX", "allen wrench set", "hex key set"]),
    ("Torque wrench, 1/2 in drive, click-type, 20-150 ft-lb", {"drive_in": 0.5, "range_ft_lb": "20-150", "type": "click"}, ["WRENCH,TORQUE", "torque wrench"]),
    ("Torque wrench, 3/8 in drive, click-type, 20-100 ft-lb", {"drive_in": 0.375, "range_ft_lb": "20-100", "type": "click"}, ["WRENCH,TORQUE", "torque wrench"]),
]:
    I("wrenches-sockets", nm, sp, "EA" if "set" not in nm.lower() else "ST", "1 each" if "set" not in nm.lower() else "1 set", kw, psc="5120", brands=["Stanley", "Craftsman", "Husky", "Crescent", "Channellock"])

# ---------------------------------------------------------------- SCREWDRIVERS / PLIERS
for nm, sp, kw in [
    ("Screwdriver set, Phillips and slotted, 6-piece, cushion grip", {"pieces": 6, "types": "Phillips, slotted"}, ["SCREWDRIVER SET", "screwdriver set"]),
    ("Screwdriver, Phillips, no. 2 x 4 in", {"tip": "Phillips #2", "blade_in": 4}, ["SCREWDRIVER,CROSS TIP", "phillips screwdriver"]),
    ("Screwdriver, Phillips, no. 2 x 6 in", {"tip": "Phillips #2", "blade_in": 6}, ["SCREWDRIVER,CROSS TIP", "phillips screwdriver"]),
    ("Screwdriver, slotted, 1/4 in x 6 in", {"tip": "slotted 1/4 in", "blade_in": 6}, ["SCREWDRIVER,FLAT TIP", "flathead screwdriver", "slotted screwdriver"]),
    ("Screwdriver, slotted, 3/16 in x 4 in", {"tip": "slotted 3/16 in", "blade_in": 4}, ["SCREWDRIVER,FLAT TIP", "flathead screwdriver"]),
    ("Precision screwdriver set, 6-piece, eyeglass/electronics", {"pieces": 6}, ["SCREWDRIVER SET,PRECISION", "jeweler's screwdrivers"]),
    ("Multi-bit screwdriver / 11-in-1", {"bits": "11 in 1"}, ["SCREWDRIVER,MULTI", "multi bit screwdriver"]),
    ("Nut driver set, SAE, 7-piece, hollow shaft", {"pieces": 7, "standard": "SAE"}, ["NUT DRIVER SET", "nutdriver set"]),
    ("Torx / star driver set, 8-piece, T10 to T40", {"pieces": 8, "range": "T10-T40"}, ["SCREWDRIVER,TORX", "torx set", "star bit set"]),
    ("Slip-joint pliers, 8 in", {"length_in": 8, "type": "slip-joint"}, ["PLIERS,SLIP JOINT", "slip joint pliers", "combination pliers"]),
    ("Needle-nose pliers, 6 in, side cutter", {"length_in": 6, "type": "needle-nose, cutting"}, ["PLIERS,NEEDLE NOSE", "needle nose pliers", "long nose pliers"]),
    ("Linesman pliers, 9 in", {"length_in": 9, "type": "linesman"}, ["PLIERS,LINEMAN", "lineman pliers", "side cutters"]),
    ("Diagonal cutting pliers, 7 in", {"length_in": 7, "type": "diagonal cutter"}, ["PLIERS,DIAGONAL", "dikes", "wire cutters", "diagonal cutters"]),
    ("Groove-joint pliers (tongue and groove), 10 in", {"length_in": 10, "type": "groove-joint"}, ["PLIERS,GROOVE JOINT", "channel locks", "water pump pliers", "tongue and groove"]),
    ("Groove-joint pliers (tongue and groove), 12 in", {"length_in": 12, "type": "groove-joint"}, ["PLIERS,GROOVE JOINT", "channel locks"]),
    ("Locking pliers, curved jaw, 10 in", {"length_in": 10, "type": "locking, curved jaw"}, ["PLIERS,LOCKING", "vise grips", "vice grips"]),
    ("Wire stripper / crimper, 8 in, 10-22 AWG", {"length_in": 8, "capacity_AWG": "10-22"}, ["STRIPPER,WIRE", "wire stripper", "crimper"]),
    ("Snips, aviation, straight-cut, 10 in", {"length_in": 10, "cut": "straight"}, ["SNIPS,TINNERS", "tin snips", "aviation snips"]),
    ("Bolt cutter, 24 in, center-cut", {"length_in": 24, "capacity_in": 0.3125}, ["CUTTER,BOLT", "bolt cutters"]),
    ("Retaining ring pliers set, 4-piece", {"pieces": 4}, ["PLIERS,RETAINING RING", "snap ring pliers"]),
]:
    I("screwdrivers-pliers", nm, sp, "EA" if "set" not in nm.lower() else "ST", "1 each" if "set" not in nm.lower() else "1 set", kw, psc="5120", brands=["Klein", "Stanley", "Channellock", "Irwin", "Craftsman", "Husky"])

# ---------------------------------------------------------------- HAMMERS
for nm, sp, kw in [
    ("Claw hammer, 16 oz, curved claw, fiberglass handle", {"weight_oz": 16, "claw": "curved", "handle": "fiberglass"}, ["HAMMER,HAND", "claw hammer", "carpenter's hammer"]),
    ("Claw hammer, 20 oz, rip claw, steel handle", {"weight_oz": 20, "claw": "rip", "handle": "steel"}, ["HAMMER,HAND", "framing hammer"]),
    ("Ball-peen hammer, 16 oz, hickory or fiberglass handle", {"weight_oz": 16, "type": "ball-peen"}, ["HAMMER,BALL PEEN", "ball peen hammer", "machinist hammer"]),
    ("Rubber mallet, 16 oz, white non-marring", {"weight_oz": 16, "head": "rubber"}, ["MALLET,RUBBER", "rubber mallet", "dead blow"]),
    ("Dead-blow hammer, 2 lb, shot-filled", {"weight_lb": 2, "type": "dead blow"}, ["HAMMER,DEAD BLOW", "dead blow hammer"]),
    ("Sledge hammer, 4 lb, 16 in handle (drilling hammer)", {"weight_lb": 4, "handle_in": 16}, ["HAMMER,SLEDGE", "sledge hammer", "drilling hammer", "club hammer"]),
    ("Sledge hammer, 8 lb, 36 in fiberglass handle", {"weight_lb": 8, "handle_in": 36}, ["HAMMER,SLEDGE", "sledge hammer"]),
    ("Brick hammer, 20 oz", {"weight_oz": 20}, ["HAMMER,BRICK", "mason's hammer"]),
    ("Pry bar, 12 in, flat, forged steel", {"length_in": 12, "type": "flat pry bar"}, ["BAR,PRY", "pry bar", "flat bar", "wonder bar"]),
    ("Wrecking bar / crowbar, 24 in, steel", {"length_in": 24}, ["BAR,WRECKING", "crowbar", "wrecking bar"]),
    ("Cold chisel, 3/4 in x 7 in", {"width_in": 0.75, "length_in": 7}, ["CHISEL,COLD", "cold chisel"]),
    ("Center punch, automatic, spring-loaded", {"type": "automatic"}, ["PUNCH,CENTER", "center punch"]),
]:
    I("hammers-striking", nm, sp, "EA", "1 each", kw, psc="5120", brands=["Estwing", "Stanley", "Vaughan", "Craftsman", "Husky"])

# ---------------------------------------------------------------- MEASURING / CUTTING
for nm, sp, kw in [
    ("Tape measure, 25 ft x 1 in, locking, inch/fractional", {"length_ft": 25, "width_in": 1, "units": "inch"}, ["TAPE,MEASURING", "tape measure", "measuring tape"]),
    ("Tape measure, 16 ft x 3/4 in", {"length_ft": 16, "width_in": 0.75}, ["TAPE,MEASURING", "tape measure"]),
    ("Tape measure, 100 ft, open reel, fiberglass", {"length_ft": 100, "material": "fiberglass"}, ["TAPE,MEASURING", "long tape", "surveyor tape"]),
    ("Level, torpedo, 9 in, 3-vial, magnetic", {"length_in": 9, "vials": 3, "magnetic": True}, ["LEVEL,SPIRIT", "torpedo level", "spirit level"]),
    ("Level, box beam, 24 in, 3-vial", {"length_in": 24, "vials": 3}, ["LEVEL,SPIRIT", "level"]),
    ("Level, box beam, 48 in, 3-vial", {"length_in": 48, "vials": 3}, ["LEVEL,SPIRIT", "level"]),
    ("Combination square, 12 in, steel", {"length_in": 12}, ["SQUARE,COMBINATION", "combination square", "try square"]),
    ("Framing square, 16 x 24 in, steel or aluminum", {"size_in": "16 x 24"}, ["SQUARE,FRAMING", "rafter square", "carpenter's square"]),
    ("Utility knife, retractable, 3-position, 18 mm blade", {"blade_mm": 18, "type": "retractable"}, ["KNIFE,UTILITY", "box cutter", "utility knife"]),
    ("Utility knife blades, heavy-duty, 100/dispenser", {"blade": "heavy-duty trapezoid", "pack": 100}, ["BLADE,KNIFE", "utility knife blades", "razor blades"]),
    ("Utility knife, fixed blade, with 5 blades", {"type": "fixed blade"}, ["KNIFE,UTILITY", "utility knife"]),
    ("Snap-off blade knife, 18 mm, with 10 blades", {"blade_mm": 18, "pack": 10}, ["KNIFE,SNAP OFF", "snap off knife"]),
    ("Hacksaw, 12 in adjustable frame, with blade", {"blade_in": 12, "type": "adjustable frame"}, ["SAW,HACK", "hacksaw"]),
    ("Hacksaw blades, 12 in, 24 TPI, bi-metal, 2/pack", {"length_in": 12, "tpi": 24, "pack": 2}, ["BLADE,HACKSAW", "hacksaw blades"]),
    ("Hand saw, 15 in, 11 PPI, crosscut", {"length_in": 15, "ppi": 11}, ["SAW,HAND", "hand saw", "wood saw"]),
    ("Pull saw / Japanese saw, 9.5 in, double edge", {"length_in": 9.5}, ["SAW,HAND", "pull saw"]),
    ("Putty knife, 3 in, flexible, with plastic handle", {"width_in": 3}, ["KNIFE,PUTTY", "putty knife", "scraper"]),
    ("Scraper, razor blade, 4 in, with 5 blades", {"width_in": 4}, ["SCRAPER,RAZOR", "razor scraper"]),
    ("Wood chisel set, 4-piece, 1/4 to 1 in", {"pieces": 4, "range_in": "1/4-1"}, ["CHISEL SET", "wood chisel"]),
    ("Hand plane, block, 6-1/2 in", {"length_in": 6.5}, ["PLANE,BLOCK", "block plane"]),
    ("Metal file set, 5-piece, 8 in", {"pieces": 5, "length_in": 8}, ["FILE SET", "file set", "metal files"]),
    ("Caulk gun, 10 oz, ratchet drive", {"capacity_oz": 10}, ["GUN,CAULKING", "caulk gun", "caulking gun"]),
    ("Stud finder, electronic, with AC detection", {"type": "electronic"}, ["FINDER,STUD", "stud finder"]),
]:
    I("measuring-cutting", nm, sp, "EA" if "blades" not in nm else "BX", "1 each" if "blades" not in nm else "100/dispenser" if "100" in nm else "pack", kw, psc="5210" if "ape measure" in nm or "Level" in nm or "square" in nm.lower() else "5110" if any(x in nm for x in ("knife", "saw", "Hacksaw", "chisel", "Utility", "plane", "blades", "Snap-off", "Putty")) else "5120",
      naics="423710", brands=["Stanley", "Lufkin", "Irwin", "Olfa", "Starrett", "Klein", "Milwaukee"])

# ---------------------------------------------------------------- TOOL SETS
for nm, sp, kw in [
    ("Household tool kit, 39-piece, in case", {"pieces": 39, "case": "plastic"}, ["TOOL KIT", "household tool kit", "home tool set"]),
    ("Mechanic's tool set, 150-piece, SAE and metric, in case", {"pieces": 150, "standard": "SAE and metric"}, ["TOOL KIT,GENERAL MECHANIC", "mechanics tool set", "tool kit"]),
    ("Mechanic's tool set, 200+ piece, SAE and metric, with hard case", {"pieces": "200+", "standard": "SAE and metric"}, ["TOOL KIT,GENERAL MECHANIC", "mechanics tool set"]),
    ("Electrician's tool kit, 25-piece, insulated, in pouch", {"pieces": 25, "insulated": True}, ["TOOL KIT,ELECTRICIAN", "electrician tool kit"]),
    ("Plumber's tool kit, basic, 12-piece", {"pieces": 12}, ["TOOL KIT,PLUMBER", "plumbing tool kit"]),
    ("Tool box, portable, 19 in, plastic, with tray", {"length_in": 19, "material": "plastic", "tray": "yes"}, ["BOX,TOOL", "tool box", "toolbox"]),
    ("Tool box, portable, 22 in, steel, 2-drawer", {"length_in": 22, "material": "steel"}, ["BOX,TOOL", "tool box"]),
    ("Tool bag, 14 in, 10-pocket, canvas or polyester", {"length_in": 14, "pockets": 10}, ["BAG,TOOL", "tool bag", "tool tote"]),
    ("Tool belt, 10-pocket, nylon or leather with suspenders", {"pockets": 10}, ["BELT,TOOL", "tool belt", "tool pouch"]),
    ("Rolling tool chest, 26 in, 5-drawer, steel", {"width_in": 26, "drawers": 5}, ["CHEST,TOOL", "tool chest", "rolling toolbox"]),
    ("Tool chest, 5-drawer, ball bearing slides, 26 in, with cabinet", {"width_in": 26, "drawers": 5}, ["CABINET,TOOL", "tool cabinet"]),
    ("Utility cart, 3-shelf, plastic, 500 lb capacity", {"shelves": 3, "capacity_lb": 500}, ["CART,UTILITY", "utility cart", "service cart"]),
]:
    I("tool-sets", nm, sp, "EA" if "kit" not in nm.lower() and "set" not in nm.lower() else "KT", "1 each", kw, psc="5180" if ("kit" in nm.lower() or "set" in nm.lower()) else "5140" if ("box" in nm.lower() or "bag" in nm.lower() or "belt" in nm.lower() or "chest" in nm.lower() or "cabinet" in nm.lower()) else "3990", naics="423710", brands=["Stanley", "Craftsman", "Husky", "Kobalt", "Waterloo"])

# ---------------------------------------------------------------- SHOP CONSUMABLES / LADDERS
for nm, sp, kw, sds in [
    ("Penetrating oil, aerosol, 11 oz, 12/case", {"form": "aerosol", "size_oz": 11, "case_pack": 12}, ["OIL,PENETRATING", "WD-40", "penetrating lubricant", "rust loosener"], True),
    ("Multi-purpose lubricant, aerosol, 11 oz, 12/case", {"form": "aerosol", "size_oz": 11, "case_pack": 12}, ["LUBRICANT", "WD-40", "lube spray"], True),
    ("White lithium grease, aerosol, 10 oz, 12/case", {"form": "aerosol", "size_oz": 10, "case_pack": 12}, ["GREASE,LITHIUM", "white lithium", "lithium grease"], True),
    ("Grease gun, pistol grip, 14 oz cartridge", {"capacity_oz": 14}, ["GUN,GREASE", "grease gun"], False),
    ("General-purpose grease, 14 oz cartridge, 10/case", {"size_oz": 14, "case_pack": 10, "type": "NLGI #2"}, ["GREASE,GENERAL PURPOSE", "grease cartridge", "chassis grease"], True),
    ("Machine oil, light, 4 oz or 8 oz oiler", {"viscosity": "light", "container": "oiler"}, ["OIL,LUBRICATING", "3-in-1 oil", "machine oil"], True),
    ("PTFE thread seal tape, 1/2 in x 520 in, white, 12/pack", {"width_in": 0.5, "length_in": 520, "material": "PTFE"}, ["TAPE,PTFE", "teflon tape", "plumber's tape", "pipe thread tape"], False),
    ("Pipe thread sealant, paste, 1/4 pint", {"size": "1/4 pint", "type": "paste"}, ["SEALANT,PIPE", "pipe dope", "thread sealant"], True),
    ("Cable ties, nylon, 8 in, 50 lb, black, 100/bag", {"length_in": 8, "tensile_lb": 50, "color": "black", "pack": 100}, ["TIE,CABLE", "zip ties", "cable tie", "wire tie"], False),
    ("Cable ties, nylon, 14 in, 50 lb, natural, 100/bag", {"length_in": 14, "tensile_lb": 50, "pack": 100}, ["TIE,CABLE", "zip ties"], False),
    ("Cable ties, UV-resistant nylon, 11 in, 50 lb, black, 100/bag", {"length_in": 11, "tensile_lb": 50, "uv": True, "pack": 100}, ["TIE,CABLE", "outdoor zip ties", "UV zip ties"], False),
    ("Sandpaper sheets, assorted grits 60-220, 9 x 11 in, 25/pack", {"size_in": "9 x 11", "grits": "60-220", "pack": 25}, ["SANDPAPER", "abrasive sheet", "sanding sheets", "emery paper"], False),
    ("Sanding block, rubber, 3 x 5 in", {"size_in": "3 x 5"}, ["BLOCK,SANDING", "sanding block"], False),
    ("Drill bit set, high-speed steel, 1/16 to 1/2 in, 29-piece", {"pieces": 29, "range_in": "1/16-1/2", "material": "HSS"}, ["DRILL SET", "drill bit set", "twist drill set"], False),
    ("Masonry drill bit set, carbide tip, 5-piece", {"pieces": 5, "tip": "carbide"}, ["DRILL SET,MASONRY", "masonry bits"], False),
    ("Screw/bolt assortment kit, zinc-plated, 500-1,000 piece", {"pieces": "500-1000", "finish": "zinc"}, ["ASSORTMENT,FASTENER", "screw assortment", "hardware assortment"], False),
    ("Wood screws, #8 x 1-1/2 in, Phillips flat head, zinc, 1 lb box", {"size": "#8 x 1.5 in", "head": "flat Phillips", "finish": "zinc", "pack": "1 lb"}, ["SCREW,WOOD", "wood screws"], False),
    ("Drywall screws, #6 x 1-5/8 in, coarse thread, 1 lb box", {"size": "#6 x 1.625 in", "thread": "coarse", "pack": "1 lb"}, ["SCREW,DRYWALL", "drywall screws", "sheetrock screws"], False),
    ("Hex cap screws, 3/8-16 x 1 in, grade 5, zinc, 50/box", {"size": "3/8-16 x 1 in", "grade": 5, "finish": "zinc", "pack": 50}, ["SCREW,CAP,HEXAGON HEAD", "hex bolts", "cap screws", "bolts"], False),
    ("Hex nuts, 3/8-16, zinc, 100/box", {"size": "3/8-16", "finish": "zinc", "pack": 100}, ["NUT,PLAIN,HEXAGON", "hex nuts", "nuts"], False),
    ("Flat washers, 3/8 in, zinc, 100/box", {"size": "3/8 in", "finish": "zinc", "pack": 100}, ["WASHER,FLAT", "flat washers"], False),
    ("Padlock, keyed, 1.5 in body, laminated steel, 2/pack", {"body_in": 1.5, "type": "keyed alike optional", "pack": 2}, ["PADLOCK", "padlock", "lock"], False),
    ("Step ladder, fiberglass, 6 ft, Type IA, 300 lb", {"height_ft": 6, "material": "fiberglass", "rating": "Type IA 300 lb"}, ["LADDER,STEP", "step ladder", "stepladder"], False),
    ("Step ladder, fiberglass, 8 ft, Type IA, 300 lb", {"height_ft": 8, "material": "fiberglass", "rating": "Type IA 300 lb"}, ["LADDER,STEP", "step ladder"], False),
    ("Extension ladder, fiberglass, 24 ft, Type IA, 300 lb", {"length_ft": 24, "material": "fiberglass", "rating": "Type IA 300 lb"}, ["LADDER,EXTENSION", "extension ladder"], False),
    ("Step stool, 2-step, steel or plastic, 300 lb", {"steps": 2, "rating": "300 lb"}, ["STOOL,STEP", "step stool"], False),
    ("Platform ladder / rolling ladder, 5-step, steel", {"steps": 5, "type": "rolling platform"}, ["LADDER,PLATFORM", "rolling ladder", "warehouse ladder"], False),
    ("Duct tape, 2 in x 60 yd, silver, 9 mil, 24/case", {"width_in": 2, "length_yd": 60, "thickness_mil": 9}, ["TAPE,PRESSURE SENSITIVE", "duct tape"], False),
    ("Electrical tape, 3/4 in x 66 ft, black, 10/pack", {"width_in": 0.75, "length_ft": 66, "color": "black", "material": "vinyl"}, ["TAPE,ELECTRICAL", "electrical tape", "friction tape"], False),
    ("Wire nuts, assorted, 100/pack", {"pack": 100, "type": "twist-on connectors"}, ["CONNECTOR,WIRE", "wire nuts", "wire connectors"], False),
    ("Work gloves, leather palm, size L, 12 pair/dozen", {"size": "L"}, ["GLOVES,LEATHER", "work gloves"], False),
    ("Utility bucket, 5 gal, HDPE, with handle", {"capacity_gal": 5, "material": "HDPE"}, ["BUCKET,UTILITY", "5 gallon bucket"], False),
    ("Heavy-duty extension / drop light, LED, 25 ft cord", {"cord_ft": 25}, ["LIGHT,DROP", "drop light", "trouble light"], False),
    ("Wheelbarrow, 6 cu ft, steel tray", {"capacity_cu_ft": 6, "tray": "steel"}, ["WHEELBARROW", "wheel barrow"], False),
    ("Hand truck, 600 lb, 2-wheel, steel", {"capacity_lb": 600, "wheels": 2}, ["TRUCK,HAND", "hand truck", "dolly", "sack truck"], False),
    ("Garden hose, 5/8 in x 50 ft, rubber/vinyl, brass fittings", {"diameter_in": 0.625, "length_ft": 50}, ["HOSE,WATER", "garden hose", "water hose"], False),
    ("Hose nozzle, adjustable spray, metal", {"type": "adjustable", "material": "metal"}, ["NOZZLE,HOSE", "hose nozzle"], False),
]:
    psc = "5120"
    if "Penetrating" in nm or "lubricant" in nm.lower() or "grease" in nm.lower() or "oil" in nm.lower(): psc = "9150"
    if "ladder" in nm.lower() or "Step stool" in nm: psc = "5440"
    if "screws" in nm.lower() or "Hex" in nm or "washers" in nm.lower() or "assortment" in nm.lower(): psc = "5305" if "screws" in nm.lower() or "Hex cap" in nm else "5310" if "nuts" in nm or "washers" in nm.lower() else "5305"
    if "Padlock" in nm: psc = "5340"
    if "tape" in nm.lower(): psc = "5970" if "Electrical" in nm else "7510" if False else "9330" if False else "8135" if "Duct" in nm else "4720" if False else "5330" if "PTFE" in nm else psc
    if "Cable ties" in nm: psc = "5975"
    if "Wire nuts" in nm: psc = "5940"
    if "Sandpaper" in nm or "Sanding" in nm: psc = "5350"
    if "Drill" in nm: psc = "5133"
    if "hose" in nm.lower(): psc = "4720"
    if "Hand truck" in nm or "Wheelbarrow" in nm: psc = "3920"
    I("shop-consumables", nm, sp, "EA" if "/" not in nm.split(",")[-1] else "CS" if "case" in nm else "BX" if "box" in nm else "PK", nm.split(",")[-1].strip() if "/" in nm.split(",")[-1] else "1 each", kw, psc=psc, naics="423710", sds=sds,
      brands=["WD-40", "3M", "Loctite", "Werner", "Louisville", "Master Lock"] if sds or "ladder" in nm.lower() or "Padlock" in nm else None)

# ---------------------------------------------------------------- FOOD SERVICE
for nm, sp, kw in [
    ("Hot cup, paper, 8 oz, white, 1,000/case", {"size_oz": 8, "material": "paper, PE lined", "case_pack": 1000}, ["CUP,DISPOSABLE", "paper cup", "coffee cup", "hot cup"]),
    ("Hot cup, paper, 12 oz, white, 1,000/case", {"size_oz": 12, "material": "paper, PE lined", "case_pack": 1000}, ["CUP,DISPOSABLE", "paper cup", "coffee cup"]),
    ("Hot cup, paper, 16 oz, white, 1,000/case", {"size_oz": 16, "material": "paper, PE lined", "case_pack": 1000}, ["CUP,DISPOSABLE", "paper cup", "coffee cup"]),
    ("Hot cup lid, dome, fits 12-24 oz, black, 1,000/case", {"fits_oz": "12-24", "case_pack": 1000}, ["LID,CUP", "cup lid", "coffee lid"]),
    ("Foam cup, 8 oz, white, 1,000/case", {"size_oz": 8, "material": "polystyrene foam", "case_pack": 1000}, ["CUP,FOAM", "styrofoam cup", "foam cup"]),
    ("Foam cup, 16 oz, white, 500/case", {"size_oz": 16, "material": "polystyrene foam", "case_pack": 500}, ["CUP,FOAM", "styrofoam cup"]),
    ("Cold cup, plastic, 16 oz, clear, 1,000/case", {"size_oz": 16, "material": "PET or PP", "case_pack": 1000}, ["CUP,PLASTIC", "plastic cup", "cold cup"]),
    ("Water cup, paper, 5 oz, 5,000/case", {"size_oz": 5, "material": "paper", "case_pack": 5000}, ["CUP,PAPER", "dixie cup", "water cup", "dispenser cup"]),
    ("Paper plate, 9 in, white, uncoated, 500/case", {"diameter_in": 9, "material": "paper", "case_pack": 500}, ["PLATE,DISPOSABLE", "paper plates", "dinner plate"]),
    ("Paper plate, 6 in, white, 1,000/case", {"diameter_in": 6, "material": "paper", "case_pack": 1000}, ["PLATE,DISPOSABLE", "paper plates", "dessert plate"]),
    ("Paper plate, heavy-duty, 10.25 in, 3-compartment, 500/case", {"diameter_in": 10.25, "compartments": 3, "case_pack": 500}, ["PLATE,DISPOSABLE", "compartment plate"]),
    ("Foam plate, 9 in, white, 500/case", {"diameter_in": 9, "material": "foam", "case_pack": 500}, ["PLATE,FOAM", "styrofoam plate"]),
    ("Paper bowl, 12 oz, white, 1,000/case", {"size_oz": 12, "material": "paper", "case_pack": 1000}, ["BOWL,DISPOSABLE", "paper bowl", "soup bowl"]),
    ("Plastic cutlery, medium weight, forks, white, 1,000/box", {"item": "fork", "weight": "medium", "material": "polypropylene", "box": 1000}, ["FORK,DISPOSABLE", "plastic forks", "disposable forks"]),
    ("Plastic cutlery, medium weight, knives, white, 1,000/box", {"item": "knife", "weight": "medium", "material": "polypropylene", "box": 1000}, ["KNIFE,DISPOSABLE", "plastic knives"]),
    ("Plastic cutlery, medium weight, spoons, white, 1,000/box", {"item": "spoon", "weight": "medium", "material": "polypropylene", "box": 1000}, ["SPOON,DISPOSABLE", "plastic spoons"]),
    ("Plastic cutlery kit, wrapped, fork/knife/spoon/napkin, 250/case", {"contents": "fork, knife, spoon, napkin", "case_pack": 250}, ["CUTLERY KIT", "wrapped cutlery", "cutlery packet"]),
    ("Drinking straws, wrapped, 7.75 in, 10,000/case", {"length_in": 7.75, "wrapped": True, "case_pack": 10000}, ["STRAW,DRINKING", "drinking straws"]),
    ("Takeout container, foam hinged, 9 x 9 x 3 in, 200/case", {"size_in": "9 x 9 x 3", "material": "foam", "case_pack": 200}, ["CONTAINER,FOOD", "clamshell", "takeout box", "to go container"]),
    ("Takeout container, plastic clamshell, 8 x 8 in, 3-compartment, 200/case", {"size_in": "8 x 8", "compartments": 3, "case_pack": 200}, ["CONTAINER,FOOD", "clamshell"]),
    ("Deli container with lid, 16 oz, round, clear, 240/case", {"size_oz": 16, "shape": "round", "case_pack": 240}, ["CONTAINER,DELI", "deli cup", "soup container"]),
    ("Aluminum foil, 18 in x 500 ft, heavy-duty, roll", {"width_in": 18, "length_ft": 500, "gauge": "heavy-duty"}, ["FOIL,ALUMINUM", "aluminum foil", "tin foil"]),
    ("Plastic food wrap, 18 in x 2,000 ft, cutter box", {"width_in": 18, "length_ft": 2000}, ["WRAP,FOOD", "cling wrap", "plastic wrap", "saran wrap"]),
    ("Food storage bags, 1 gal, zip-top, 250/case", {"size_gal": 1, "closure": "zip-top", "case_pack": 250}, ["BAG,FOOD", "ziploc", "storage bag", "zip bag"]),
    ("Steam table pan, aluminum, half-size, 2.5 in deep, 100/case", {"size": "half", "depth_in": 2.5, "case_pack": 100}, ["PAN,STEAM TABLE", "disposable pan", "foil pan", "chafing pan"]),
    ("Hairnet, disposable, nylon, 24 in, 1,000/case", {"size_in": 24, "case_pack": 1000}, ["NET,HAIR", "hair net", "hairnet"]),
    ("Disposable apron, polyethylene, 1 mil, 24 x 42 in, 1,000/case", {"size_in": "24 x 42", "case_pack": 1000}, ["APRON,DISPOSABLE", "poly apron"]),
    ("Disposable table cover, plastic, 54 x 108 in, 24/case", {"size_in": "54 x 108", "case_pack": 24}, ["TABLECLOTH,DISPOSABLE", "table cover", "plastic tablecloth"]),
    ("Food service gloves, poly, large, 500/box, 10 boxes/case", {"material": "polyethylene", "size": "L", "box": 500}, ["GLOVES,POLYETHYLENE", "poly gloves", "food gloves"]),
    ("Sanitizing test strips, quaternary, 100/vial", {"type": "quat test strips", "pack": 100}, ["TEST STRIP", "sanitizer test strips"]),
    ("Dish detergent, hand dish liquid, 1 gal, 4/case", {"form": "liquid", "size": "1 gal", "case_pack": 4}, ["DETERGENT,DISH", "dish soap", "dish liquid"]),
    ("Pots and pans detergent, sink, 1 gal, 4/case", {"form": "liquid", "size": "1 gal", "case_pack": 4}, ["DETERGENT,POT AND PAN", "pot and pan soap"]),
    ("Sanitizer, no-rinse, food-contact, quat, 1 gal, 4/case", {"form": "concentrate", "size": "1 gal", "case_pack": 4, "use": "food-contact surfaces"}, ["SANITIZER,FOOD CONTACT", "no-rinse sanitizer"]),
]:
    I("disposables" if any(x in nm for x in ("cup", "Cup", "plate", "Plate", "bowl", "cutlery", "Cutlery", "straws", "Foam", "Paper")) else "food-wraps", nm, sp, "CS" if "case" in nm else "BX" if "box" in nm else "RL" if "roll" in nm else "EA",
      nm.split(",")[-1].strip() if "/" in nm.split(",")[-1] else "1 each", kw, psc="7350", naics="424130", sds=any(x in nm for x in ("Dish", "Pots", "Sanitizer", "Sanitizing")), brands=["Dixie", "Solo", "Reynolds", "Ziploc", "Hefty", "Genpak"] if "Foil" not in nm else ["Reynolds"])

# ---------------------------------------------------------------- ANIMAL
for nm, sp, kw, psc in [
    ("Working dog food, adult maintenance, dry, 40 lb bag, chicken-based", {"life_stage": "adult", "form": "dry kibble", "bag_lb": 40, "protein_min_pct": "26 approx."}, ["DOG FOOD", "dog food dry", "kibble", "K9 food", "working dog food"], "8710"),
    ("Working dog food, high-performance, dry, 40 lb bag, 30/20 formula", {"life_stage": "adult", "form": "dry kibble", "bag_lb": 40, "formula": "30% protein / 20% fat"}, ["DOG FOOD", "performance dog food", "K9 food", "sporting dog food"], "8710"),
    ("Dog food, puppy, dry, 40 lb bag", {"life_stage": "puppy", "form": "dry kibble", "bag_lb": 40}, ["DOG FOOD", "puppy food"], "8710"),
    ("Dog food, adult, grain-free, dry, 30 lb bag", {"life_stage": "adult", "form": "dry kibble", "bag_lb": 30, "grain": "free"}, ["DOG FOOD", "grain free dog food"], "8710"),
    ("Dog food, canned, adult, 13 oz, 12/case", {"life_stage": "adult", "form": "canned", "size_oz": 13, "case_pack": 12}, ["DOG FOOD", "canned dog food", "wet dog food"], "8710"),
    ("Dog treats, biscuit, medium, 10 lb box", {"type": "baked biscuit", "size": "medium", "box_lb": 10}, ["DOG TREATS", "dog biscuits", "training treats", "dog bones"], "8710"),
    ("Dog treats, training, soft, 16 oz bag", {"type": "soft training treat", "size_oz": 16}, ["DOG TREATS", "training treats", "reward treats"], "8710"),
    ("Dog chew, rawhide or alternative, large, 10/pack", {"type": "chew", "size": "large", "pack": 10}, ["DOG CHEW", "rawhide", "chew bone"], "8710"),
    ("Dog bowl, stainless steel, 2 qt, non-skid", {"material": "stainless steel", "capacity_qt": 2}, ["BOWL,DOG", "dog dish", "feeding bowl", "water bowl"], "4240"),
    ("Dog bowl, stainless steel, 5 qt, heavy", {"material": "stainless steel", "capacity_qt": 5}, ["BOWL,DOG", "dog dish"], "4240"),
    ("Dog leash, nylon, 6 ft x 1 in, with clip", {"length_ft": 6, "width_in": 1, "material": "nylon"}, ["LEASH,DOG", "dog leash", "lead"], "4240"),
    ("Dog collar, nylon, adjustable, 1 in x 18-26 in", {"width_in": 1, "length_in": "18-26", "material": "nylon"}, ["COLLAR,DOG", "dog collar"], "4240"),
    ("Dog waste bags, 15 bags/roll, 1,000/case", {"count": 1000, "material": "polyethylene"}, ["BAG,PET WASTE", "poop bags", "dog waste bag", "pet waste bag"], "8105"),
    ("Kennel cleaner/disinfectant, concentrate, 1 gal, 4/case, EPA-registered", {"form": "concentrate", "size": "1 gal", "case_pack": 4}, ["DISINFECTANT,KENNEL", "kennel cleaner", "animal disinfectant"], "7930"),
    ("Water bucket, flat-back, 5 gal, kennel", {"capacity_gal": 5, "type": "flat back, clip-on"}, ["BUCKET,ANIMAL", "kennel bucket", "pail"], "4240"),
]:
    I("dog-food" if psc == "8710" else "kennel", nm, sp, "BG" if "lb bag" in nm else "CS" if "case" in nm else "EA", nm.split(",")[-1].strip() if "/" in nm.split(",")[-1] else "1 each", kw, psc=psc, naics="424590" if psc == "8710" else "424990",
      sds="Kennel cleaner" in nm, brands=["Purina", "Pedigree", "Hill's", "Royal Canin", "Blue Buffalo"] if psc == "8710" else None)


# ---------------------------------------------------------------- RESTROOM: receptacles, accessories, sanitizer stations, feminine hygiene units
# Generic item types only (size, material, capacity). No brands, no part numbers, no prices.
for nm, sp, kw in [
    ("Restroom step-on receptacle, 12 gal, round, stainless steel", {"capacity_gal": 12, "shape": "round", "material": "stainless steel", "lid": "foot pedal"}, ["CAN,WASTE", "step can", "restroom trash can", "pedal receptacle"]),
    ("Restroom step-on receptacle, 23 gal, rectangular, stainless steel", {"capacity_gal": 23, "shape": "rectangular", "material": "stainless steel", "lid": "foot pedal"}, ["CAN,WASTE", "step can", "restroom trash can"]),
    ("Restroom step-on receptacle, 7 gal, round, plastic, white", {"capacity_gal": 7, "shape": "round", "material": "plastic", "lid": "foot pedal"}, ["CAN,WASTE", "step can", "small restroom can"]),
    ("Open-top waste receptacle, 14 gal, round, plastic, gray", {"capacity_gal": 14, "shape": "round", "material": "plastic", "lid": "open top"}, ["CAN,WASTE", "wastebasket", "open top can"]),
    ("Open-top waste receptacle, 23 gal, rectangular, plastic, gray", {"capacity_gal": 23, "shape": "rectangular", "material": "plastic", "lid": "open top"}, ["CAN,WASTE", "slim receptacle", "hallway can"]),
    ("Swing-top waste receptacle, 35 gal, round, plastic, gray", {"capacity_gal": 35, "shape": "round", "material": "plastic", "lid": "swing top"}, ["CAN,WASTE", "swing top can", "lobby trash can"]),
    ("Swing-top waste receptacle, 15 gal, square, stainless steel", {"capacity_gal": 15, "shape": "square", "material": "stainless steel", "lid": "swing top"}, ["CAN,WASTE", "swing top can", "stainless trash can"]),
    ("Towel waste receptacle, 12 gal, semi-recessed, wall-mount, stainless steel", {"capacity_gal": 12, "mount": "semi-recessed wall", "material": "stainless steel"}, ["CAN,WASTE", "towel disposal", "recessed trash"]),
    ("Free-standing towel waste receptacle, 18 gal, stainless steel, open top", {"capacity_gal": 18, "mount": "floor", "material": "stainless steel", "lid": "open top"}, ["CAN,WASTE", "towel disposal", "restroom receptacle"]),
    ("Touchless sensor receptacle, 13 gal, rectangular, stainless steel, battery", {"capacity_gal": 13, "shape": "rectangular", "material": "stainless steel", "operation": "touchless sensor, battery"}, ["CAN,WASTE", "touchless trash can", "sensor can"]),
    ("Recycling receptacle, 23 gal, slim, blue, paper slot lid", {"capacity_gal": 23, "shape": "slim rectangular", "color": "blue", "lid": "paper slot"}, ["CAN,WASTE", "recycling bin", "paper recycling"]),
    ("Recycling receptacle, 32 gal, round, blue, bottle and can opening lid", {"capacity_gal": 32, "shape": "round", "color": "blue", "lid": "bottle and can opening"}, ["CAN,WASTE", "recycling bin", "bottle can recycling"]),
    ("Flat or dome lid for 32 gal round receptacle, gray", {"fits_gal": 32, "shape": "round", "type": "lid"}, ["LID,CAN", "trash can lid", "container lid"]),
    ("Desk-side recycling bin, 28 qt, rectangular, blue", {"capacity_qt": 28, "shape": "rectangular", "color": "blue"}, ["BASKET,WASTE", "recycling basket", "desk recycling"]),
]:
    I("restroom-receptacles", nm, sp, "EA", "1 each", kw)

for nm, sp, kw, sds in [
    ("Toilet bowl brush and holder set, plastic, 12/case", {"material": "plastic", "case_pack": 12}, ["BRUSH,TOILET", "toilet brush", "bowl brush", "brush and holder"], False),
    ("Toilet plunger, rubber cup, 6 in cup, 18 in handle, 6/case", {"cup_in": 6, "handle_in": 18, "case_pack": 6}, ["PLUNGER", "toilet plunger", "force cup"], False),
    ("Baby changing station, horizontal, wall-mount, plastic", {"orientation": "horizontal", "mount": "wall", "material": "plastic"}, ["BABY CHANGING STATION", "diaper changing station", "changing table"], False),
    ("Baby changing station liners, 500/case", {"type": "liner", "case_pack": 500}, ["LINER,CHANGING STATION", "changing station liner", "bed liner"], False),
    ("Urinal screen, deodorizing, 12/case", {"type": "urinal screen", "case_pack": 12}, ["SCREEN,URINAL", "urinal screen", "urinal deodorizer"], True),
    ("Urinal block, deodorant, 3 lb pail", {"type": "urinal block", "size_lb": 3}, ["BLOCK,URINAL", "urinal cake", "urinal block"], True),
    ("Metered air freshener dispenser, wall-mount, battery", {"type": "metered aerosol", "mount": "wall", "power": "battery"}, ["DISPENSER,AIR FRESHENER", "odor control", "air freshener dispenser"], False),
    ("Metered air freshener refill cans, 3 oz, 12/case", {"type": "refill", "size_oz": 3, "case_pack": 12}, ["AIR FRESHENER", "metered refill", "air freshener refill"], True),
    ("Restroom partition-mount coat hook, stainless steel, each", {"material": "stainless steel", "mount": "partition or wall"}, ["HOOK,COAT", "restroom hook", "stall hook"], False),
    ("Restroom sign set, men, women and all-gender, adhesive, 3 each", {"type": "sign", "set": "men, women, all-gender", "mount": "adhesive"}, ["SIGN,RESTROOM", "restroom sign"], False),
    ("Wall-mount paper towel and trash combination unit, stainless steel, recessed", {"type": "combination", "material": "stainless steel", "mount": "recessed wall"}, ["TOWEL AND WASTE UNIT", "recessed towel dispenser and waste"], False),
]:
    I("restroom-accessories", nm, sp, "EA" if "case" not in nm and "pail" not in nm else "CS" if "case" in nm else "EA", "1 each" if "/case" not in nm else nm.split(",")[-1].strip(), kw, sds=sds)

SS = "stainless steel"
for L in (18, 24, 30, 36, 42, 48):
    I("grab-bars", "Grab bar, %d in, 1-1/2 in diameter, stainless steel, satin finish, concealed flange" % L,
      {"length_in": L, "diameter_in": "1-1/2", "wall_clearance_in": "1-1/2", "material": SS, "finish": "satin", "flange": "concealed"}, "EA", "1 each",
      ["BAR,GRAB", "grab bar", "safety grab bar", "%d inch grab bar" % L, "stainless grab bar"])
for nm, sp, kw in [
    ("Grab bar, 36 in, 1-1/4 in diameter, stainless steel, peened grip, concealed flange", {"length_in": 36, "diameter_in": "1-1/4", "wall_clearance_in": "1-1/2", "material": SS, "finish": "peened (textured)", "flange": "concealed"}, ["BAR,GRAB", "peened grab bar", "textured grab bar"]),
    ("Grab bar, 42 in, 1-1/2 in diameter, stainless steel, matte black finish", {"length_in": 42, "diameter_in": "1-1/2", "wall_clearance_in": "1-1/2", "material": SS, "finish": "matte black", "flange": "concealed"}, ["BAR,GRAB", "black grab bar", "matte black grab bar"]),
    ("Grab bar, two-wall L-shape, 30 x 54 in, 1-1/2 in diameter, stainless steel, satin finish", {"shape": "two-wall L", "size_in": "30 x 54", "diameter_in": "1-1/2", "material": SS, "finish": "satin"}, ["BAR,GRAB", "L-shaped grab bar", "corner grab bar", "shower grab bar"]),
    ("Grab bar, swing-up, 30 in, 1-1/4 in diameter, stainless steel, wall-mount", {"shape": "swing-up", "length_in": 30, "diameter_in": "1-1/4", "material": SS}, ["BAR,GRAB", "swing up grab bar", "folding grab bar"]),
]:
    I("grab-bars", nm, sp, "EA", "1 each", kw)
for nm, sp, kw in [
    ("Hand dryer, high-speed, surface-mount, 120 V, white cover", {"type": "high-speed", "mount": "surface", "voltage": "120 V", "finish": "white", "operation": "sensor"}, ["DRYER,HAND", "hand dryer", "high speed hand dryer", "electric hand dryer"]),
    ("Hand dryer, high-speed, surface-mount, 208-277 V, brushed stainless steel cover", {"type": "high-speed", "mount": "surface", "voltage": "208-277 V", "finish": "brushed stainless steel", "operation": "sensor"}, ["DRYER,HAND", "stainless hand dryer", "high speed hand dryer"]),
    ("Hand dryer, low-profile, projects 4 in or less, surface-mount, 120 V, stainless steel", {"type": "low-profile", "projection_in": "4 or less", "mount": "surface", "voltage": "120 V", "finish": SS, "operation": "sensor"}, ["DRYER,HAND", "low profile hand dryer", "slim hand dryer"]),
    ("Hand dryer, standard, cast-iron cover, surface-mount, 120 V, white", {"type": "standard", "mount": "surface", "voltage": "120 V", "finish": "white enamel", "operation": "sensor"}, ["DRYER,HAND", "standard hand dryer", "cast iron hand dryer"]),
    ("Hand dryer recess kit, stainless steel, for high-speed dryers", {"type": "recess kit", "material": SS}, ["KIT,RECESS", "hand dryer recess kit", "dryer recess"]),
    ("Hand dryer wall guard, stainless steel, below-dryer splash panel", {"type": "wall guard", "material": SS}, ["GUARD,WALL", "hand dryer wall guard", "splash guard"]),
]:
    I("hand-dryers", nm, sp, "EA", "1 each", kw)
for nm, sp, kw in [
    ("Restroom mirror, 18 x 24 in, stainless steel channel frame", {"size_in": "18 x 24", "frame": "stainless steel channel", "glass": "1/4 in tempered or plate"}, ["MIRROR,GLASS", "restroom mirror", "framed mirror"]),
    ("Restroom mirror, 18 x 36 in, stainless steel channel frame", {"size_in": "18 x 36", "frame": "stainless steel channel"}, ["MIRROR,GLASS", "restroom mirror", "tall mirror"]),
    ("Restroom mirror, 24 x 36 in, stainless steel channel frame", {"size_in": "24 x 36", "frame": "stainless steel channel"}, ["MIRROR,GLASS", "restroom mirror", "large mirror"]),
    ("Restroom mirror with shelf, 18 x 24 in, stainless steel frame and 5 in shelf", {"size_in": "18 x 24", "frame": "stainless steel", "shelf_in": 5}, ["MIRROR,GLASS", "mirror with shelf"]),
    ("Tilt mirror, 18 x 30 in, stainless steel frame, fixed forward tilt", {"size_in": "18 x 30", "frame": "stainless steel", "type": "fixed tilt"}, ["MIRROR,GLASS", "tilt mirror", "angled mirror"]),
    ("Utility shelf, 18 in, stainless steel, wall-mount", {"length_in": 18, "material": SS, "mount": "wall"}, ["SHELF", "restroom shelf", "stainless shelf"]),
    ("Double robe hook, stainless steel, satin finish, wall or partition mount", {"material": SS, "finish": "satin", "mount": "wall or partition"}, ["HOOK,ROBE", "double hook", "coat hook"]),
    ("Toilet partition door latch, slide bolt, surface-mount, stainless steel", {"part": "door latch", "type": "slide bolt", "material": SS}, ["LATCH,DOOR", "partition latch", "stall latch", "toilet partition hardware"]),
    ("Toilet partition hinge set, wrap-around, self-closing, stainless steel", {"part": "hinge set", "type": "wrap-around, self-closing", "material": SS}, ["HINGE,DOOR", "partition hinge", "stall hinge"]),
    ("Toilet partition door stop and keeper, stainless steel", {"part": "stop and keeper", "material": SS}, ["STOP,DOOR", "partition keeper", "stall door stop"]),
    ("Toilet partition hook and bumper, stainless steel", {"part": "hook and bumper", "material": SS}, ["HOOK,COAT", "stall hook", "door bumper"]),
]:
    I("mirrors-hardware", nm, sp, "EA", "1 each", kw)
for nm, sp, kw in [
    ("Restroom sign, men, raised characters and Grade 2 braille, 6 x 8 in, acrylic", {"text": "Men", "tactile": "raised characters, Grade 2 braille", "size_in": "6 x 8", "material": "acrylic"}, ["SIGN,RESTROOM", "men restroom sign", "braille sign"]),
    ("Restroom sign, women, raised characters and Grade 2 braille, 6 x 8 in, acrylic", {"text": "Women", "tactile": "raised characters, Grade 2 braille", "size_in": "6 x 8", "material": "acrylic"}, ["SIGN,RESTROOM", "women restroom sign", "braille sign"]),
    ("Restroom sign, all-gender, raised characters and Grade 2 braille, 6 x 8 in, acrylic", {"text": "All-gender restroom", "tactile": "raised characters, Grade 2 braille", "size_in": "6 x 8", "material": "acrylic"}, ["SIGN,RESTROOM", "all gender restroom sign", "unisex sign"]),
    ("Restroom sign, family restroom, raised characters and Grade 2 braille, 6 x 8 in, acrylic", {"text": "Family restroom", "tactile": "raised characters, Grade 2 braille", "size_in": "6 x 8", "material": "acrylic"}, ["SIGN,RESTROOM", "family restroom sign"]),
    ("Restroom sign, International Symbol of Accessibility, raised characters and Grade 2 braille, 6 x 8 in", {"text": "Accessible restroom", "symbol": "International Symbol of Accessibility", "tactile": "raised characters, Grade 2 braille", "size_in": "6 x 8"}, ["SIGN,RESTROOM", "accessible restroom sign", "wheelchair symbol sign"]),
    ("Room number sign, raised numerals and Grade 2 braille, 6 x 6 in, custom number", {"text": "room number (custom)", "tactile": "raised numerals, Grade 2 braille", "size_in": "6 x 6"}, ["SIGN,ROOM", "room number sign", "door sign"]),
]:
    I("restroom-signs", nm, sp, "EA", "1 each", kw)
for nm, sp, kw in [
    ("Baby changing station, vertical, wall-mount, plastic", {"orientation": "vertical", "mount": "wall", "material": "plastic"}, ["BABY CHANGING STATION", "vertical changing station"]),
    ("Baby changing station, horizontal, recessed, stainless steel", {"orientation": "horizontal", "mount": "recessed", "material": SS}, ["BABY CHANGING STATION", "stainless changing station", "recessed changing station"]),
]:
    I("restroom-accessories", nm, sp, "EA", "1 each", kw)

for nm, sp, kw, sds in [
    ("Hand sanitizer station, floor-standing, manual pump, powder-coated steel, for 1,000 mL cartridge", {"mount": "floor", "operation": "manual pump", "material": "powder-coated steel", "capacity": "1000 mL"}, ["SANITIZER STATION", "sanitizer stand", "hand hygiene station"], False),
    ("Hand sanitizer station, floor-standing, touchless, with drip tray and 1,000 mL dispenser", {"mount": "floor", "operation": "touchless", "capacity": "1000 mL", "drip_tray": True}, ["SANITIZER STATION", "touchless sanitizer stand"], False),
    ("Hand sanitizer station, wall-mount, manual, with lockable cover", {"mount": "wall", "operation": "manual", "lock": True}, ["SANITIZER STATION", "wall sanitizer dispenser"], False),
    ("Drip tray for wall-mount sanitizer dispenser, clear, 12/case", {"type": "drip tray", "color": "clear", "case_pack": 12}, ["DRIP TRAY", "dispenser drip tray", "sanitizer tray"], False),
    ("Wall-mount station for disinfecting wipe canister, 6 x 8 in canister", {"mount": "wall", "fits": "6 x 8 in canister"}, ["WIPE STATION", "wipes holder", "canister bracket"], False),
    ("Hand sanitizer, 1,000 mL station refill cartridge, foam or gel, 8/case", {"form": "foam or gel", "size": "1000 mL", "case_pack": 8}, ["SANITIZER,HAND", "station refill"], True),
    ("Floor stand pole for wall dispensers, 42 in, steel, with base", {"height_in": 42, "material": "steel", "type": "floor stand"}, ["STAND,DISPENSER", "dispenser floor stand"], False),
    ("Table-top sanitizer pump bottle, 8 oz, refillable, 12/case", {"size_oz": 8, "form": "pump bottle", "case_pack": 12}, ["SANITIZER,HAND", "tabletop sanitizer"], True),
]:
    I("sanitizer-stations", nm, sp, "EA" if "case" not in nm else "CS", "1 each" if "/case" not in nm else nm.split(",")[-1].strip(), kw, sds=sds)

for nm, sp, kw in [
    ("Sanitary napkin receptacle, foot-pedal, 4 gal, plastic, with liner", {"capacity_gal": 4, "lid": "foot pedal", "material": "plastic"}, ["RECEPTACLE,SANITARY NAPKIN", "feminine hygiene disposal", "sanitary napkin disposal"]),
    ("Sanitary napkin receptacle, swing-lid, 1.5 gal, stainless steel, wall or stall mount", {"capacity_gal": 1.5, "lid": "swing", "material": "stainless steel"}, ["RECEPTACLE,SANITARY NAPKIN", "stall disposal unit"]),
    ("Sanitary napkin receptacle liners, 500/case", {"type": "liner", "case_pack": 500}, ["LINER,SANITARY", "receptacle liner", "feminine disposal liner"]),
    ("Sanitary napkin disposal bags, wax paper, 500/case", {"type": "disposal bag", "material": "wax paper", "case_pack": 500}, ["BAG,SANITARY DISPOSAL", "feminine disposal bag", "wax bag"]),
    ("Feminine hygiene product dispenser, wall-mount, for pads and tampons, coin-free", {"mount": "wall", "vend": "coin-free", "supplies": "pads and tampons"}, ["DISPENSER,FEMININE HYGIENE", "pad and tampon dispenser", "feminine hygiene vendor"]),
    ("Sanitary napkins, maxi pad, individually wrapped, 250/case, for dispensers", {"form": "pad", "wrap": "individual", "case_pack": 250}, ["SANITARY NAPKIN", "feminine pads", "dispenser pads"]),
    ("Tampons, regular, individually wrapped, 500/case, for dispensers", {"form": "tampon", "size": "regular", "wrap": "individual", "case_pack": 500}, ["TAMPON", "feminine hygiene", "dispenser tampons"]),
    ("Panty liners, individually wrapped, 500/case", {"form": "panty liner", "wrap": "individual", "case_pack": 500}, ["PANTY LINER", "feminine hygiene"]),
]:
    _m = re.search(r"(\d[\d,]*)/case", nm)
    I("feminine-hygiene", nm, sp, "CS" if _m else "EA", (_m.group(1) + "/case") if _m else "1 each", kw)


# ---------------------------------------------------------------- SAFETY & PPE (Safety & PPE Supply site): signs, floor marking, spill and eyewash, cut-resistant gloves, first aid kits
# Generic item types only (size, material, standard named by its public designation). No brands, no part numbers, no prices.
_SIGN_SIZES = "10 x 14 in"
for hdr, msgs in [
    ("DANGER", ["High Voltage", "Keep Out, Authorized Personnel Only", "Confined Space, Do Not Enter Without Permit", "Do Not Operate, Equipment Locked Out"]),
    ("WARNING", ["Forklift Traffic", "Hearing Protection Required", "Hazardous Chemicals, Wear Protective Equipment", "Overhead Hazard, Hard Hat Area"]),
    ("CAUTION", ["Watch Your Step", "Low Overhead Clearance", "Slippery When Wet", "Caution, Moving Equipment"]),
    ("NOTICE", ["Authorized Visitors Check In", "Area Under Video Surveillance", "Emergency Contact Numbers"]),
]:
    for msg in msgs:
        I("safety-signs", f"Safety sign, '{hdr}', {msg}, aluminum, {_SIGN_SIZES}",
          {"signal_word": hdr, "message": msg, "material": "aluminum, .040 in", "size_in": "10 x 14", "format": "ANSI Z535 style, with symbol", "mount": "screw holes"},
          "EA", "1 each", ["SIGN,SAFETY", f"{hdr.lower()} sign", f"{msg.lower()} sign", "OSHA sign", "ANSI sign"], psc="9905")
for nm, sp, kw in [
    ("Safety sign, 'DANGER', High Voltage, rigid plastic, 7 x 10 in", {"signal_word": "DANGER", "material": "rigid plastic", "size_in": "7 x 10"}, ["SIGN,SAFETY", "danger high voltage", "electrical sign"]),
    ("Safety sign, 'WARNING', Forklift Traffic, adhesive vinyl, 10 x 14 in", {"signal_word": "WARNING", "material": "adhesive vinyl", "size_in": "10 x 14"}, ["SIGN,SAFETY", "forklift sign"]),
    ("Safety sign, 'CAUTION', Wet Floor, rigid plastic, 7 x 10 in, wall or door", {"signal_word": "CAUTION", "material": "rigid plastic", "size_in": "7 x 10"}, ["SIGN,SAFETY", "wet floor wall sign"]),
    ("Safety sign, 'Hard Hat Required', PPE mandatory action, aluminum, 10 x 14 in", {"type": "mandatory action", "message": "Hard Hat Required", "material": "aluminum"}, ["SIGN,SAFETY", "hard hat required", "PPE sign"]),
    ("Safety sign, 'Safety Glasses Required', PPE mandatory action, aluminum, 10 x 14 in", {"type": "mandatory action", "message": "Safety Glasses Required", "material": "aluminum"}, ["SIGN,SAFETY", "eye protection required", "PPE sign"]),
    ("Safety sign, 'Eyewash Station', green safety instruction, aluminum, 10 x 14 in", {"type": "safety instruction", "message": "Eyewash Station", "color": "green", "material": "aluminum"}, ["SIGN,SAFETY", "eyewash sign"]),
    ("Safety sign, 'First Aid', green safety instruction, aluminum, 10 x 14 in", {"type": "safety instruction", "message": "First Aid", "color": "green", "material": "aluminum"}, ["SIGN,SAFETY", "first aid sign"]),
    ("Safety sign, 'Fire Extinguisher', red fire equipment, adhesive vinyl, 6 x 8 in", {"type": "fire equipment", "message": "Fire Extinguisher", "material": "adhesive vinyl"}, ["SIGN,FIRE", "fire extinguisher sign"]),
    ("Safety sign, 'No Smoking', prohibition symbol, aluminum, 10 x 14 in", {"type": "prohibition", "message": "No Smoking", "material": "aluminum"}, ["SIGN,SAFETY", "no smoking sign"]),
    ("Exit sign, photoluminescent, 'EXIT', rigid plastic, 7 x 10 in, no power", {"type": "exit", "light": "photoluminescent", "material": "rigid plastic"}, ["SIGN,EXIT", "glow exit sign"]),
    ("Exit directional arrow sign, photoluminescent, adhesive, 10 x 3.5 in", {"type": "directional", "light": "photoluminescent", "material": "adhesive"}, ["SIGN,EXIT", "exit arrow"]),
    ("Hazard communication label kit, rolls of GHS pictogram labels, 4 in, 500 labels", {"type": "labels", "size_in": 4, "count": 500, "format": "GHS pictograms"}, ["LABEL,HAZARD", "GHS labels", "chemical labels"]),
    ("Lockout tag, 'DANGER, DO NOT OPERATE', polyester, with cable tie, 25/pack", {"type": "tag", "message": "DANGER, DO NOT OPERATE", "pack": 25}, ["TAG,LOCKOUT", "lockout tag", "do not operate tag"]),
    ("Safety sign mounting kit, stainless screws and anchors, 25 sets", {"type": "hardware", "pack": 25}, ["SIGN HARDWARE", "sign mounting"]),
    ("Blank sign holder bracket, 10 x 14 in, free-standing floor stand, yellow", {"type": "floor stand", "fits_in": "10 x 14"}, ["STAND,SIGN", "sign stand"]),
    ("Floor stand safety cone sign, 'CAUTION, WET FLOOR', English/Spanish, folding, 25 in", {"signal_word": "CAUTION", "height_in": 25, "language": "English/Spanish"}, ["SIGN,CAUTION", "wet floor sign", "A-frame sign"]),
]:
    I("safety-signs", nm, sp, "PK" if "/pack" in nm else "EA", nm.split(",")[-1].strip() if "/pack" in nm else "1 each", kw, psc="9905")

for nm, sp, kw in [
    ("Floor marking tape, 2 in x 108 ft, white vinyl", {"width_in": 2, "length_ft": 108, "color": "white", "material": "vinyl"}, ["TAPE,MARKING", "floor tape", "aisle tape"]),
    ("Floor marking tape, 2 in x 108 ft, red vinyl", {"width_in": 2, "length_ft": 108, "color": "red", "material": "vinyl"}, ["TAPE,MARKING", "floor tape", "aisle tape"]),
    ("Floor marking tape, 2 in x 108 ft, blue vinyl", {"width_in": 2, "length_ft": 108, "color": "blue", "material": "vinyl"}, ["TAPE,MARKING", "floor tape"]),
    ("Floor marking tape, 2 in x 108 ft, green vinyl", {"width_in": 2, "length_ft": 108, "color": "green", "material": "vinyl"}, ["TAPE,MARKING", "floor tape"]),
    ("Floor marking tape, 2 in x 108 ft, black vinyl", {"width_in": 2, "length_ft": 108, "color": "black", "material": "vinyl"}, ["TAPE,MARKING", "floor tape"]),
    ("Floor marking tape, 3 in x 108 ft, yellow vinyl", {"width_in": 3, "length_ft": 108, "color": "yellow", "material": "vinyl"}, ["TAPE,MARKING", "floor tape", "wide aisle tape"]),
    ("Hazard stripe tape, 2 in x 108 ft, black and yellow, vinyl", {"width_in": 2, "length_ft": 108, "color": "black/yellow stripe", "material": "vinyl"}, ["TAPE,HAZARD", "hazard tape", "stripe tape", "caution tape floor"]),
    ("Hazard stripe tape, 2 in x 108 ft, red and white, vinyl", {"width_in": 2, "length_ft": 108, "color": "red/white stripe", "material": "vinyl"}, ["TAPE,HAZARD", "fire equipment tape", "stripe tape"]),
    ("Anti-slip safety tape, 2 in x 60 ft, yellow grit", {"width_in": 2, "length_ft": 60, "color": "yellow", "surface": "grit"}, ["TAPE,ANTISLIP", "grip tape", "non slip tape", "stair tape"]),
    ("Anti-slip stair tread tape, 6 in x 24 in, black grit, 50/case", {"size_in": "6 x 24", "color": "black", "case_pack": 50}, ["TAPE,ANTISLIP", "stair treads", "non slip strips"]),
    ("Glow-in-the-dark egress tape, 1 in x 30 ft, photoluminescent", {"width_in": 1, "length_ft": 30, "light": "photoluminescent"}, ["TAPE,PHOTOLUMINESCENT", "glow tape", "egress marking"]),
    ("Floor marking shapes, adhesive vinyl, corners, T's and dots, yellow, 100/pack", {"type": "shapes", "color": "yellow", "pack": 100}, ["MARKER,FLOOR", "floor corners", "floor dots"]),
    ("Floor marking tape dispenser applicator, for 2 in rolls", {"type": "applicator", "fits_in": 2}, ["DISPENSER,TAPE", "floor tape applicator"]),
    ("Barricade tape, 3 in x 1,000 ft, 'CAUTION', yellow, 12 rolls/case", {"width_in": 3, "length_ft": 1000, "message": "CAUTION", "case_pack": 12}, ["TAPE,BARRICADE", "caution tape"]),
    ("Barricade tape, 3 in x 1,000 ft, 'DO NOT ENTER', red/white, 12 rolls/case", {"width_in": 3, "length_ft": 1000, "message": "DO NOT ENTER", "case_pack": 12}, ["TAPE,BARRICADE", "do not enter tape"]),
    ("Retractable belt stanchion, 7 ft belt, steel post, black, with base", {"belt_ft": 7, "material": "steel", "color": "black"}, ["STANCHION", "crowd control", "belt barrier", "queue post"]),
    ("Chain stanchion post, 40 in, plastic, yellow, with 6 ft chain and base", {"height_in": 40, "material": "plastic", "color": "yellow", "chain_ft": 6}, ["STANCHION", "chain post", "plastic chain barrier"]),
    ("Traffic cone, 36 in, orange, PVC, 2 reflective collars, 10 lb base", {"height_in": 36, "base_lb": 10, "collars": 2}, ["CONE,TRAFFIC", "traffic cone", "safety cone", "road cone"]),
    ("Folding barricade, 'DANGER', plastic, 8 ft, with reflective stripes", {"length_ft": 8, "material": "plastic", "message": "DANGER"}, ["BARRICADE", "plastic barricade", "pedestrian barricade"]),
    ("Cable protector, 5-channel, 3 ft section, yellow lid, rubber", {"channels": 5, "length_ft": 3, "material": "rubber"}, ["PROTECTOR,CABLE", "cord cover", "cable ramp"]),
    ("Wheel chock, urethane, 8 x 6 x 4 in, with rope handle", {"material": "urethane", "size_in": "8 x 6 x 4"}, ["CHOCK,WHEEL", "wheel chock", "dock chock"]),
    ("Corner guard, high-visibility, 4 ft, yellow/black, adhesive back", {"length_ft": 4, "color": "yellow/black", "mount": "adhesive"}, ["GUARD,CORNER", "wall guard", "post guard"]),
]:
    I("floor-marking", nm, sp, "CS" if "/case" in nm else "PK" if "/pack" in nm else "EA", nm.split(",")[-1].strip() if "/case" in nm or "/pack" in nm else "1 each", kw, psc="9905" if "tape" in nm.lower() or "marking" in nm.lower() else "4240")

for nm, sp, kw, sds in [
    ("Spill kit, universal, 5 gal bucket, absorbs 3 gal, with pads, socks and disposal bag", {"container": "5 gal bucket", "absorbs_gal": 3, "type": "universal"}, ["KIT,SPILL", "spill kit", "spill response"], True),
    ("Spill kit, universal, 20 gal wheeled bin, absorbs 15 gal", {"container": "20 gal wheeled bin", "absorbs_gal": 15, "type": "universal"}, ["KIT,SPILL", "spill kit", "spill response"], True),
    ("Spill kit, universal, 65 gal overpack drum, absorbs 55 gal", {"container": "65 gal overpack", "absorbs_gal": 55, "type": "universal"}, ["KIT,SPILL", "spill kit", "drum spill kit"], True),
    ("Spill kit, oil-only, 20 gal, absorbs 15 gal, with pads and socks", {"container": "20 gal", "absorbs_gal": 15, "type": "oil-only"}, ["KIT,SPILL", "oil spill kit", "hydrocarbon kit"], True),
    ("Spill kit, hazmat/chemical, 20 gal, absorbs 15 gal, with PPE", {"container": "20 gal", "absorbs_gal": 15, "type": "chemical/hazmat", "ppe": "included"}, ["KIT,SPILL", "chemical spill kit", "hazmat spill"], True),
    ("Spill kit refill, universal, pads, socks and disposal bags, 20 gal", {"type": "refill", "absorbs_gal": 15}, ["REFILL,SPILL", "spill kit refill"], True),
    ("Absorbent mat roll, universal, 30 in x 150 ft, medium weight", {"width_in": 30, "length_ft": 150, "type": "universal"}, ["MAT,ABSORBENT", "absorbent roll", "sorbent mat"], True),
    ("Absorbent mat roll, oil-only, 30 in x 150 ft, medium weight", {"width_in": 30, "length_ft": 150, "type": "oil-only"}, ["MAT,ABSORBENT", "oil absorbent roll"], True),
    ("Absorbent pads, chemical/hazmat, 15 x 19 in, 100/bale", {"size_in": "15 x 19", "pack": 100, "type": "chemical"}, ["PAD,ABSORBENT", "chemical absorbent pad"], True),
    ("Absorbent pillows, universal, 18 x 18 in, 16/case", {"size_in": "18 x 18", "case_pack": 16, "type": "universal"}, ["PILLOW,ABSORBENT", "spill pillow"], True),
    ("Loose absorbent granules, clay, 25 lb bag", {"material": "clay", "bag_lb": 25}, ["ABSORBENT,LOOSE", "oil dry", "floor dry", "kitty litter absorbent"], False),
    ("Drum-top absorbent pad, 22 in round, 25/case", {"size_in": 22, "shape": "round", "case_pack": 25}, ["PAD,DRUM", "drum cover absorbent"], True),
    ("Spill berm, collapsible, 6 x 8 ft, 4 in wall", {"size_ft": "6 x 8", "wall_in": 4}, ["BERM,SPILL", "containment berm"], False),
    ("Drain cover, polyurethane, 36 x 36 in, 1/4 in thick, reusable", {"size_in": "36 x 36", "material": "polyurethane"}, ["COVER,DRAIN", "drain seal", "drain blocker"], False),
    ("Spill disposal bags, 6 mil, labeled, with ties, 50/case", {"mil": 6, "case_pack": 50}, ["BAG,DISPOSAL", "hazard waste bag", "spill debris bag"], False),
    ("Portable eyewash station, gravity-fed, 16 gal tank, wall-mount, with cover", {"capacity_gal": 16, "type": "gravity-fed portable", "mount": "wall", "standard": "designed to meet ANSI/ISEA Z358.1; confirm on the quote"}, ["EYEWASH,EMERGENCY", "portable eyewash", "emergency eyewash station"], False),
    ("Plumbed eyewash, wall-mount, bowl and stainless spray heads, with dust covers", {"type": "plumbed", "mount": "wall", "standard": "designed to meet ANSI/ISEA Z358.1; confirm on the quote"}, ["EYEWASH,EMERGENCY", "plumbed eyewash", "emergency eyewash"], False),
    ("Eyewash bottle station, double, wall-mount, with two 16 oz bottles", {"bottles": 2, "size_oz": 16, "mount": "wall"}, ["EYEWASH,EMERGENCY", "eyewash bottle station", "personal eyewash"], False),
    ("Eyewash bottle, personal, 32 oz, sterile saline, with eyecup", {"size_oz": 32, "solution": "sterile saline"}, ["EYEWASH,EMERGENCY", "eyewash bottle"], False),
    ("Eyewash solution, sterile saline, 16 oz bottle, 12/case", {"size_oz": 16, "case_pack": 12, "solution": "sterile saline"}, ["EYEWASH,SOLUTION", "eye flush"], False),
    ("Eyewash station bacteriostatic additive, 8 oz, for portable tank", {"size_oz": 8, "type": "additive"}, ["EYEWASH,ADDITIVE", "eyewash preservative"], True),
    ("Emergency shower and eyewash combination, plumbed, free-standing", {"type": "combination", "mount": "free-standing", "supply": "plumbed"}, ["SHOWER,EMERGENCY", "drench shower", "safety shower"], False),
]:
    I("spill-eyewash", nm, sp, "CS" if "/case" in nm else "BL" if "/bale" in nm else "BG" if "lb bag" in nm else "EA", nm.split(",")[-1].strip() if "/case" in nm or "/bale" in nm else "1 each", kw, psc="4240", sds=sds)

# cut-resistant gloves by ANSI/ISEA 105 cut level (general guidance: confirm the level and the standard on the quote)
for lvl, liner, coat, ex in [
    ("A1", "13-gauge HPPE knit", "polyurethane palm", "light assembly"), ("A2", "13-gauge HPPE knit", "polyurethane palm", "light assembly"),
    ("A2", "13-gauge HPPE knit", "uncoated", "light handling"), ("A3", "13-gauge HPPE/glass blend knit", "polyurethane palm", "sheet metal and glass handling"),
    ("A3", "15-gauge HPPE knit", "nitrile foam palm", "general work"), ("A4", "13-gauge HPPE knit", "nitrile palm", "general work"),
    ("A4", "13-gauge HPPE knit", "sandy nitrile palm", "oily parts"), ("A5", "13-gauge HPPE/steel blend knit", "nitrile palm", "sheet metal handling"),
    ("A6", "13-gauge HPPE/steel blend knit", "polyurethane palm", "stamping and glass"), ("A7", "13-gauge high-performance blend knit", "nitrile palm", "heavy metal handling"),
]:
    for sz in ("L",):
        I("cut-gloves", f"Cut-resistant glove, {liner}, {coat}, ANSI cut {lvl}, size {sz}, pair",
          {"standard": "ANSI/ISEA 105 cut level", "cut_level": lvl, "liner": liner, "coating": coat, "size": sz, "typical_use": ex},
          "PR", "1 pair", ["GLOVES,CUT RESISTANT", "cut resistant gloves", f"{lvl} cut gloves", f"ANSI {lvl} gloves"], psc="8415")
for nm, sp, kw in [
    ("Cut-resistant sleeve, HPPE knit, 18 in, ANSI cut A4, thumb hole, pair", {"cut_level": "A4", "length_in": 18, "type": "sleeve"}, ["SLEEVE,CUT RESISTANT", "cut sleeves", "arm guard"]),
    ("Impact-resistant mechanic glove, TPR back, synthetic leather palm, size L, pair", {"type": "impact", "back": "TPR", "size": "L"}, ["GLOVES,MECHANIC", "impact gloves", "mechanic glove"]),
    ("Heat-resistant glove, aramid knit, 13 in, to 500 F, size L, pair", {"max_temp_f": 500, "length_in": 13, "size": "L"}, ["GLOVES,HEAT", "heat resistant gloves", "hot work gloves"]),
    ("Chemical-resistant glove, butyl, 14 mil, 14 in, size L, pair", {"material": "butyl", "mil": 14, "length_in": 14, "size": "L"}, ["GLOVES,CHEMICAL", "butyl gloves"]),
    ("Puncture-resistant glove, leather with needle guard, size L, pair", {"type": "puncture", "size": "L"}, ["GLOVES,PUNCTURE", "needle resistant gloves"]),
    ("Disposable glove dispenser, wall-mount, three-box holder, steel, white", {"type": "dispenser", "boxes": 3, "mount": "wall"}, ["DISPENSER,GLOVE", "glove box holder"]),
]:
    I("cut-gloves", nm, sp, "PR" if nm.endswith("pair") else "EA", "1 pair" if nm.endswith("pair") else "1 each", kw, psc="8415")

# first aid kits and cabinets (Medical category; sold on the Safety site). ANSI/ISEA Z308.1: general guidance, confirm on the quote.
for nm, sp, kw in [
    ("First aid kit, ANSI/ISEA Z308.1 Class A, 10 person, plastic case", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 10, "case": "plastic"}, ["KIT,FIRST AID", "first aid kit class A", "small office first aid"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class A, 50 person, plastic case, wall bracket", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 50, "case": "plastic", "mount": "wall bracket"}, ["KIT,FIRST AID", "first aid kit class A"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class A, 100 person, metal cabinet", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 100, "case": "metal cabinet"}, ["KIT,FIRST AID", "first aid cabinet class A"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class A, weatherproof, 25 person, gasketed case", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 25, "case": "weatherproof gasketed"}, ["KIT,FIRST AID", "weatherproof first aid kit", "outdoor first aid"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class B, 25 person, plastic case", {"standard": "ANSI/ISEA Z308.1 Class B", "persons": 25, "case": "plastic"}, ["KIT,FIRST AID", "first aid kit class B"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class B, 100 person, metal cabinet", {"standard": "ANSI/ISEA Z308.1 Class B", "persons": 100, "case": "metal cabinet"}, ["KIT,FIRST AID", "first aid cabinet class B", "industrial first aid"]),
    ("First aid kit, ANSI/ISEA Z308.1 Class B, 200 person, steel cabinet, wall-mount", {"standard": "ANSI/ISEA Z308.1 Class B", "persons": 200, "case": "steel cabinet", "mount": "wall"}, ["KIT,FIRST AID", "first aid station", "industrial first aid cabinet"]),
    ("First aid refill pack, ANSI Class B, 100 person", {"standard": "ANSI/ISEA Z308.1 Class B", "persons": 100}, ["REFILL,FIRST AID", "first aid refill class B"]),
    ("First aid refill pack, ANSI Class A, 50 person", {"standard": "ANSI/ISEA Z308.1 Class A", "persons": 50}, ["REFILL,FIRST AID", "first aid refill class A"]),
    ("First aid refill, burn treatment pack, burn dressings and gel, 6 units", {"type": "refill", "contents": "burn dressings and gel", "units": 6}, ["REFILL,FIRST AID", "burn kit refill"]),
    ("First aid refill, adhesive bandage assortment, 150 pieces", {"type": "refill", "count": 150}, ["REFILL,FIRST AID", "bandage assortment"]),
    ("First aid cabinet, empty, steel, wall-mount, 16 x 12 x 4 in, with lock", {"material": "steel", "size_in": "16 x 12 x 4", "lock": True}, ["CABINET,FIRST AID", "first aid cabinet empty", "medical cabinet"]),
    ("Bleeding control kit, wall-mount, tourniquet, pressure bandage and hemostatic gauze", {"type": "bleeding control", "mount": "wall"}, ["KIT,BLEEDING", "stop the bleed kit", "trauma kit"]),
    ("Burn kit, workplace, dressings, gel and cold packs, plastic case", {"type": "burn kit", "case": "plastic"}, ["KIT,BURN", "burn first aid kit", "kitchen burn kit"]),
    ("Bloodborne pathogen cleanup kit, with PPE, absorbent and disposal bags", {"type": "cleanup kit", "ppe": "included"}, ["KIT,BIOHAZARD", "body fluid kit", "BBP kit"]),
    ("Eye care first aid kit, eyewash, eye pads and shields, wall-mount", {"type": "eye care", "mount": "wall"}, ["KIT,EYE", "eye first aid", "eye injury kit"]),
    ("Emergency blanket, mylar, 52 x 84 in, 24/case", {"material": "mylar", "size_in": "52 x 84", "case_pack": 24}, ["BLANKET,EMERGENCY", "space blanket", "thermal blanket"]),
    ("Disposable CPR barrier, keychain face shield with one-way valve, 24/case", {"type": "face shield", "valve": "one-way", "case_pack": 24}, ["MASK,CPR", "CPR barrier", "rescue breathing shield"]),
]:
    I("first-aid-kits", nm, sp, "CS" if "/case" in nm else "KT" if "kit" in nm.lower() or "refill" in nm.lower() else "EA", nm.split(",")[-1].strip() if "/case" in nm else "1 each", kw,
      psc="6545", naics="423450", sds=any(x in nm for x in ("burn treatment", "Burn kit")))

# ============================================================================
# Output
# ============================================================================
# Launch-size cap per subcategory (evenly spaced pick). The full pool above is ~940 types;
# raise a cap (or set to None) to publish more of that subcategory.
CAPS = {"paper-towels": 14, "toilet-tissue": 10, "facial-napkins": 8, "dispensers": 8, "trash-liners": 14, "chemicals": 20,
        "mops-brooms": 12, "floor-care": 6, "carts-containers": 6, "cloths-sponges": 5,
        "soap-sanitizer": 8, "personal-care": 40, "breakroom": 8,
        "copy-paper": 10, "writing": 12, "filing": 10, "labels-envelopes": 8, "desk-supplies": 12, "notebooks-forms": 8,
        "toner": 12, "furniture": 8, "boxes": 10, "tape-wrap": 9, "mailers-bags": 10, "cushioning": 6,
        "exam-gloves": 5, "alkaline-lithium": 10, "rechargeable": 6, "led-lamps": 10, "fixtures": 6, "cords-power": 5,
        "wrenches-sockets": 8, "screwdrivers-pliers": 9, "hammers-striking": 6, "measuring-cutting": 10, "tool-sets": 5, "shop-consumables": 12,
        "disposables": 8, "food-wraps": 6, "dog-food": 5, "kennel": 4}
_by = {}
_keep = [_it for _it in ITEMS if "winter" in _it["keywords"]]   # seasonal items added 12-11 are never sampled out by the caps
for _it in ITEMS:
    if "winter" not in _it["keywords"]:
        _by.setdefault(_it["subcategory"], []).append(_it)
ITEMS[:] = []
for _s, _lst in _by.items():
    _cap = CAPS.get(_s)
    if _cap and len(_lst) > _cap:
        _lst = [_lst[int(i * len(_lst) / _cap)] for i in range(_cap)]
    ITEMS.extend(_lst)
ITEMS.extend(_keep)

ALL4 = ["federal_card", "campus", "facilities", "state_local"]
AO_SUBS = {"paper-towels", "toilet-tissue", "trash-liners", "chemicals", "mops-brooms", "cloths-sponges", "copy-paper",
           "writing", "filing", "desk-supplies", "notebooks-forms", "alkaline-lithium", "labels-envelopes"}
LEAD = {
    "paper-towels": ["facilities", "federal_card"], "toilet-tissue": ["facilities", "federal_card"],
    "facial-napkins": ["facilities", "campus"], "dispensers": ALL4,
    "trash-liners": ["facilities", "federal_card"], "chemicals": ["facilities", "federal_card"],
    "mops-brooms": ["facilities", "federal_card"], "floor-care": ["facilities", "campus"],
    "carts-containers": ["facilities", "campus"], "cloths-sponges": ["facilities", "federal_card"],
    "restroom-receptacles": ["facilities", "campus", "state_local"], "restroom-accessories": ["facilities", "campus", "state_local"],
    "sanitizer-stations": ["facilities", "campus", "state_local"], "grab-bars": ["facilities", "campus", "state_local"],
    "hand-dryers": ["facilities", "campus", "state_local"], "mirrors-hardware": ["facilities", "campus", "state_local"], "restroom-signs": ALL4, "feminine-hygiene": ["facilities", "campus", "state_local"],
    "soap-sanitizer": ["facilities", "campus", "federal_card"], "personal-care": ["federal_card", "state_local"],
    "breakroom": ALL4,
    "copy-paper": [], "writing": [], "toner": [],
    "filing": ["federal_card"], "labels-envelopes": ["federal_card"], "desk-supplies": ["federal_card"],
    "notebooks-forms": ["federal_card"], "furniture": ["federal_card", "state_local"],
    "boxes": ALL4, "tape-wrap": ALL4, "mailers-bags": ALL4, "cushioning": ALL4,
    "safety-signs": ALL4, "floor-marking": ALL4, "spill-eyewash": ALL4, "cut-gloves": ALL4, "first-aid-kits": ["federal_card", "state_local", "facilities", "campus"],
    "gloves": ALL4, "eye-ear": ALL4, "head-hivis": ALL4, "respiratory": ALL4, "site-safety": ALL4,
    "exam-gloves": ["federal_card", "state_local"], "first-aid": ["federal_card", "state_local", "facilities"],
    "alkaline-lithium": ALL4, "rechargeable": ALL4, "led-lamps": ALL4, "fixtures": ["facilities", "campus", "state_local"],
    "cords-power": ["facilities", "federal_card"],
    "wrenches-sockets": ["facilities", "federal_card"], "screwdrivers-pliers": ["facilities", "federal_card"],
    "hammers-striking": ["facilities", "federal_card"], "measuring-cutting": ["facilities", "federal_card"],
    "tool-sets": ["facilities", "federal_card"], "shop-consumables": ["facilities", "federal_card"],
    "disposables": ["campus", "state_local"], "food-wraps": ["campus", "state_local"],
    "dog-food": ["federal_card"], "kennel": ["federal_card"],
}
for it in ITEMS:
    chk = it.get("abilityone_note") or it["subcategory"] in AO_SUBS
    it.pop("abilityone_note", None)
    if chk:
        it["abilityone_note"] = True
        it["abilityone_check"] = True
    it["lead_for"] = list(LEAD[it["subcategory"]])

cats_out = []
for c in CATS:
    subs = [dict(id=s[0], name=s[2], blurb=s[3], icon=s[4]) for s in SUBS if s[1] == c["id"]]
    extra = sorted({it["psc"] for it in ITEMS if it["category"] == c["id"]} - set(c["psc"]))
    c["psc"] = c["psc"] + extra   # every item PSC is listed on its category
    co = dict(id=c["id"], name=c["name"], blurb=c["blurb"], psc=c["psc"], naics=c["naics"], icon=subs[0]["icon"], subcategories=subs)
    if c.get("on_request"): co["on_request"] = True
    cats_out.append(co)

# stable order: category, subcategory order, name
sub_order = {s[0]: i for i, s in enumerate(SUBS)}
cat_order = {c["id"]: i for i, c in enumerate(CATS)}
ITEMS.sort(key=lambda it: (cat_order[it["category"]], sub_order[it["subcategory"]]))

out = {"version": "1.0.0", "updated": "2026-12-09", "icons": ICONS, "categories": cats_out, "items": ITEMS}
with open(os.path.join(HERE, "catalog.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1, ensure_ascii=False)
assert "666" not in str(len(ITEMS)), "item count contains 666 (Carl 12-11): add or drop an item"
assert "666" not in json.dumps(ITEMS), "a catalog field contains 666 (Carl 12-11): reword it"
print("items:", len(ITEMS))

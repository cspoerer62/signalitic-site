"""Merge a supplier's CSV into catalog.json (the shop catalog), then run validate.py.

    python -X utf8 import_supplier.py supplier.csv                 merge into catalog/catalog.json
    python -X utf8 import_supplier.py supplier.csv --dry-run       show what would happen, write nothing
    python -X utf8 import_supplier.py supplier.csv --catalog copy.json     merge into another file
    python -X utf8 import_supplier.py supplier.csv --skip-bad      merge the good rows, report the bad ones

CSV columns (header row required, UTF-8; Excel "CSV UTF-8" is fine):
  supplier       required  supplier name. Kept in each item's "src" field for our own records; the site never shows it.
  supplier_sku   optional  the supplier's own part number. Kept in "src_sku" for our own records; never shown.
  name           required  item type in buyer wording, same style as the existing names ("Nitrile glove, 4 mil, blue, size M, 100/box")
  category       required  catalog category id (janitorial, hygiene, office, packaging, safety, medical, batteries-lighting, tools, foodservice, animal)
  sub            required  subcategory id inside that category (the id or the exact name, for example "gloves" or "Gloves")
  unit           required  order unit: EA BX CS PK RL DZ PR ST KT BD BG GR LB CT BL BE (or the word: each, box, case, pack, roll, dozen, pair, set, kit, bundle, bag, gross, pound, carton, bale)
  pack           optional  pack text, for example "10 boxes/case"
  keywords       optional  buyer synonyms separated by ; or |  (blank: made from the name and subcategory)
  spec_<name>    optional  any number of spec columns. spec_color=blue becomes specs.color. Use the existing spec keys where one fits
                           (color, size, material, ply, size_in, thickness_mil, case_pack ...). A trailing _in, _ft, _mil, _oz, _gal ... gives the unit.
                           At least one spec (or a pack) is required.
  sds, epa, abilityone   optional  yes/true/1 sets sds, epa_cpg, abilityone_check
  lead_for       optional  audiences, separated by ; : federal_card campus facilities state_local
  image_url      optional  accepted but NOT stored: the shop uses its own icon set, no product photos

Rules the importer enforces:
  * no prices, no manufacturer or brand fields: price, mfr, mfr_part, image and distributor_sku stay null (validate.py checks this)
  * dedupe by normalized name + pack: a row that matches an item already in the catalog, or an earlier row, is skipped and counted
  * ids are made from the name, the same way as the existing ids; a clash gets -2, -3 ...
  * new items are placed after the last item of their category, so the shop's page split (first lines in the page, the rest loaded later) keeps working
  * any bad row (unknown category or sub, bad unit, missing name or specs) stops the run before anything is written, unless --skip-bad
Exit code 0 = merged (or dry run) and validate.py passed, 1 = validate failed, 2 = bad rows or bad input.
"""
import argparse, csv, datetime, io, json, os, re, subprocess, sys

here = os.path.dirname(os.path.abspath(__file__))
UNITS = {"EA", "BX", "CS", "PK", "RL", "DZ", "PR", "ST", "KT", "BD", "BG", "GR", "LB", "CT", "BL", "BE"}
UNIT_WORDS = {"each": "EA", "box": "BX", "case": "CS", "pack": "PK", "roll": "RL", "dozen": "DZ", "pair": "PR", "set": "ST", "kit": "KT",
              "bundle": "BD", "bag": "BG", "gross": "GR", "pound": "LB", "carton": "CT", "bale": "BL"}
LEAD = {"federal_card", "campus", "facilities", "state_local"}
YES = {"yes", "y", "true", "1", "x"}


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def norm(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def dedupe_key(name, pack):
    return norm(name) + "|" + norm(pack)


def spec_value(v):
    v = v.strip()
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    if re.fullmatch(r"-?\d*\.\d+", v):
        return float(v)
    if v.lower() in ("true", "yes"):
        return True
    return v


def parse_rows(path, cat_by_id):
    """Yield (line number, item dict or None, list of problems) for each CSV row."""
    with io.open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        cols = [c.strip() for c in (rd.fieldnames or [])]
        missing = [c for c in ("supplier", "name", "category", "sub", "unit") if c not in cols]
        if missing:
            raise SystemExit("CSV is missing required column(s): %s (found: %s)" % (", ".join(missing), ", ".join(cols)))
        for n, raw in enumerate(rd, start=2):
            row = {(k or "").strip(): (v or "").strip() for k, v in raw.items()}
            if not any(row.values()):
                continue
            bad = []
            name = re.sub(r"\s+", " ", row.get("name", ""))
            if not name:
                bad.append("empty name")
            if not row.get("supplier"):
                bad.append("empty supplier")
            cat = cat_by_id.get(row.get("category", "").lower())
            sub = None
            if not cat:
                bad.append("unknown category %r (known: %s)" % (row.get("category"), ", ".join(cat_by_id)))
            else:
                want = row.get("sub", "").lower()
                for s in cat["subcategories"]:
                    if want in (s["id"].lower(), s["name"].lower()):
                        sub = s
                if not sub:
                    bad.append("unknown sub %r in %s (known: %s)" % (row.get("sub"), cat["id"], ", ".join(s["id"] for s in cat["subcategories"])))
            u = row.get("unit", "")
            unit = u.upper() if u.upper() in UNITS else UNIT_WORDS.get(u.lower())
            if not unit:
                bad.append("bad unit %r" % u)
            pack = row.get("pack", "")
            specs = {}
            for k, v in row.items():
                if k.startswith("spec_") and v:
                    key = slug(k[5:]).replace("-", "_")
                    if key:
                        specs[key] = spec_value(v)
            if not specs and pack:
                specs["pack"] = pack
            if not specs:
                bad.append("no spec_ columns and no pack")
            lead = [x.strip() for x in re.split(r"[;|]", row.get("lead_for", "")) if x.strip()]
            if set(lead) - LEAD:
                bad.append("lead_for %s not in %s" % (sorted(set(lead) - LEAD), sorted(LEAD)))
            if bad:
                yield n, None, bad
                continue
            kws = [x.strip() for x in re.split(r"[;|]", row.get("keywords", "")) if x.strip()]
            if not kws:
                kws = [name.split(",")[0].strip().lower(), sub["name"].lower()]
            item = {"id": slug(name), "category": cat["id"], "subcategory": sub["id"], "name": name, "specs": specs, "unit": unit, "pack": pack,
                    "keywords": kws, "psc": (cat.get("psc") or [None])[0], "naics": (cat.get("naics") or [None])[0]}
            for flag, col in (("epa_cpg", "epa"), ("abilityone_check", "abilityone"), ("sds", "sds")):
                if row.get(col, "").lower() in YES:
                    item[flag] = True
            if lead:
                item["lead_for"] = lead
            for k in ("image", "mfr", "mfr_part", "price", "distributor_sku"):
                item[k] = None
            item["src"] = row["supplier"]
            if row.get("supplier_sku"):
                item["src_sku"] = row["supplier_sku"]
            yield n, (item, bool(row.get("image_url"))), []


def merge(data, csv_path, skip_bad=False):
    """Returns (added items, report dict). Does not write anything."""
    cat_by_id = {c["id"]: c for c in data["categories"]}
    seen = {dedupe_key(i["name"], i.get("pack", "")): i["id"] for i in data["items"]}
    ids = {i["id"] for i in data["items"]}
    added, report = [], {"rows": 0, "added": 0, "duplicates": [], "bad": [], "images_ignored": 0}
    for n, got, bad in parse_rows(csv_path, cat_by_id):
        report["rows"] += 1
        if bad:
            report["bad"].append((n, bad))
            continue
        item, had_image = got
        if had_image:
            report["images_ignored"] += 1
        key = dedupe_key(item["name"], item["pack"])
        if key in seen:
            report["duplicates"].append((n, item["name"], seen[key]))
            continue
        base, k = item["id"], 2
        while item["id"] in ids:
            item["id"] = "%s-%d" % (base, k)
            k += 1
        ids.add(item["id"])
        seen[key] = item["id"]
        added.append(item)
    report["added"] = len(added)
    if report["bad"] and not skip_bad:
        return [], report
    for item in added:   # after the last item of the same category, else at the end
        pos = max([ix for ix, it in enumerate(data["items"]) if it["category"] == item["category"]], default=len(data["items"]) - 1) + 1
        data["items"].insert(pos, item)
    return added, report


def main(argv=None):
    ap = argparse.ArgumentParser(description="Merge a supplier CSV into catalog.json.")
    ap.add_argument("csv")
    ap.add_argument("--catalog", default=os.path.join(here, "catalog.json"), help="catalog file to merge into (default: catalog/catalog.json)")
    ap.add_argument("--dry-run", action="store_true", help="report only, write nothing")
    ap.add_argument("--skip-bad", action="store_true", help="merge the good rows and report the bad ones")
    ap.add_argument("--no-validate", action="store_true")
    a = ap.parse_args(argv)
    with io.open(a.catalog, "rb") as f:
        raw = f.read()
    nl, final_nl = ("\r\n" if b"\r\n" in raw else "\n"), raw.endswith(b"\n")   # write the file back in the style it was read
    data = json.loads(raw.decode("utf-8"))
    before = len(data["items"])
    added, rep = merge(data, a.csv, a.skip_bad)
    print("rows %d, new %d, duplicates %d, bad %d, image_url ignored %d" % (rep["rows"], rep["added"], len(rep["duplicates"]), len(rep["bad"]), rep["images_ignored"]))
    for n, name, other in rep["duplicates"]:
        print("  line %d duplicate of %s: %s" % (n, other, name))
    for n, why in rep["bad"]:
        print("  line %d BAD: %s" % (n, "; ".join(why)))
    if rep["bad"] and not a.skip_bad:
        print("nothing written (fix the bad rows, or use --skip-bad)")
        return 2
    if a.dry_run:
        print("dry run: nothing written")
        return 0
    if not added:
        print("nothing new to add")
        return 0
    data["updated"] = datetime.date.today().isoformat()
    with io.open(a.catalog, "w", encoding="utf-8", newline=nl) as f:
        json.dump(data, f, indent=1, ensure_ascii=False)
        if final_nl:
            f.write("\n")
    print("wrote %s: %d -> %d items" % (a.catalog, before, len(data["items"])))
    if a.no_validate:
        return 0
    r = subprocess.run([sys.executable, "-X", "utf8", os.path.join(here, "validate.py"), a.catalog])
    return 0 if r.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())

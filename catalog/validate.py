import json, os, collections, sys
here = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "catalog.json"), encoding="utf-8"))   # optional path: validate a copy
icons = set(d["icons"])
cats = {c["id"]: c for c in d["categories"]}
errs = []
for c in d["categories"]:
    if c["icon"] not in icons: errs.append(f"cat icon {c['id']}")
    for s in c["subcategories"]:
        if s["icon"] not in icons: errs.append(f"sub icon {s['id']} {s['icon']}")
subs = {s["id"]: c["id"] for c in d["categories"] for s in c["subcategories"]}
ids = collections.Counter(i["id"] for i in d["items"])
errs += [f"dup id {k}" for k, v in ids.items() if v > 1]
for i in d["items"]:
    if not i["name"].strip(): errs.append(f"empty name {i['id']}")
    if i["category"] not in cats: errs.append(f"bad category {i['id']}")
    if subs.get(i["subcategory"]) != i["category"]: errs.append(f"bad subcategory {i['id']}")
    for k in ("image", "mfr", "mfr_part", "price", "distributor_sku"):
        if i.get(k) is not None: errs.append(f"{k} not null {i['id']}")
    bad = set(i.get("lead_for", [])) - {"federal_card", "campus", "facilities", "state_local"}
    if bad: errs.append(f"lead_for {i['id']} {bad}")
    if not i["keywords"] or not i["specs"]: errs.append(f"missing kw/specs {i['id']}")
print("total items:", len(d["items"]))
for k, v in collections.Counter(i["category"] for i in d["items"]).items():
    print(f"  {k}: {v}")
print("errors:", len(errs))
for e in errs[:30]: print("  ", e)
sys.exit(1 if errs else 0)

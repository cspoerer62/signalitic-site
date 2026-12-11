"""Runs import_supplier.py on a TEMP COPY of catalog.json with samples/sample_supplier.csv. Never touches the real catalog.
    python -X utf8 test_import_supplier.py
"""
import filecmp, json, os, shutil, subprocess, sys, tempfile

here = os.path.dirname(os.path.abspath(__file__))
real = os.path.join(here, "catalog.json")
sample = os.path.join(here, "samples", "sample_supplier.csv")
imp = os.path.join(here, "import_supplier.py")


def run(*args):
    r = subprocess.run([sys.executable, "-X", "utf8", imp] + list(args), capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def check(cond, msg):
    if not cond:
        print("FAIL:", msg)
        sys.exit(1)
    print("ok:  ", msg)


tmp = tempfile.mkdtemp(prefix="signalitic-import-test-")
try:
    cat = os.path.join(tmp, "catalog.json")
    shutil.copyfile(real, cat)
    before = json.load(open(cat, encoding="utf-8"))
    n0 = len(before["items"])

    code, out = run(sample, "--catalog", cat, "--dry-run")
    check(code == 0 and "new 5" in out and filecmp.cmp(real, cat, shallow=False), "dry run reports 5 new and writes nothing")

    code, out = run(sample, "--catalog", cat)
    check(code == 0 and "errors: 0" in out, "merge exits 0 and validate.py passes (errors: 0)")
    d = json.load(open(cat, encoding="utf-8"))
    check(len(d["items"]) == n0 + 5, "5 items added (%d -> %d)" % (n0, len(d["items"])))
    new = [i for i in d["items"] if i.get("src") == "Example Supplier Co"]
    check(len(new) == 5 and all(i["price"] is None and i["mfr"] is None and i["image"] is None and i["distributor_sku"] is None for i in new), "src kept, price/mfr/image/distributor_sku stay null")
    check(all(i["specs"] and i["keywords"] for i in new), "every new item has specs and keywords")
    glove = [i for i in new if i["name"].startswith("Nitrile exam glove")][0]
    check(glove["specs"].get("thickness_mil") == 3.5 and glove["unit"] == "CS" and glove["src_sku"] == "EX-1001", "spec columns, unit and supplier sku parsed")
    check(any(i.get("sds") for i in new), "sds flag set from the sds column")
    order = [i["category"] for i in d["items"]]
    first = [c for k, c in enumerate(order) if k == 0 or c != order[k - 1]]
    check(len(first) == len(set(first)), "items stay grouped by category (the shop's page split needs it)")
    check(len({i["id"] for i in d["items"]}) == len(d["items"]), "ids are unique")

    code, out = run(sample, "--catalog", cat)
    check(code == 0 and "new 0" in out and len(json.load(open(cat, encoding="utf-8"))["items"]) == n0 + 5, "second run adds nothing (dedupe by name + pack)")

    bad = os.path.join(tmp, "bad.csv")
    with open(bad, "w", encoding="utf-8") as f:
        f.write("supplier,name,category,sub,unit,pack,spec_color\nX,Good item one,office,writing,EA,each,red\nX,Bad category item,nope,writing,EA,each,red\nX,Bad unit item,office,writing,ZZ,each,red\n")
    snap = open(cat, "rb").read()
    code, out = run(bad, "--catalog", cat)
    check(code == 2 and open(cat, "rb").read() == snap, "bad rows stop the run and write nothing")
    code, out = run(bad, "--catalog", cat, "--skip-bad")
    check(code == 0 and len(json.load(open(cat, encoding="utf-8"))["items"]) == n0 + 6, "--skip-bad merges only the good row")

    check(filecmp.cmp(real, os.path.join(here, "catalog.json"), shallow=False) and json.load(open(real, encoding="utf-8"))["items"].__len__() == n0, "the real catalog.json was not touched")
    print("ALL PASSED")
finally:
    shutil.rmtree(tmp, ignore_errors=True)

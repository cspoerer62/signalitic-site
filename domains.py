"""THE one list of Signalitic domains. Every generator reads this file; nothing else holds a domain name.

To change a domain (for example when a candidate is bought, or a different one is chosen):
    1. edit the one line below
    2. python gen_site.py        (shop, facilities, primes, and the marked links in the federal root index.html)
    3. python sites.py          (the sector sites, their links and CNAME.example files)
    4. python build.py sites    and  python build.py <changed pages>   (inline and prerender)

Status (2026-12-10): signalitic.net is the GitHub Pages home (federal root; the shop is its /shop/ folder).
signalitic.info, .shop, .store, .online forward to it at GoDaddy; forwarding drops paths, so no page links them.
The three sector domains were bought 2026-12-10 and each is its own GitHub Pages repo (deploy_sectors.sh).
"""
import io, os, re

here = os.path.dirname(os.path.abspath(__file__))

DOMAINS = {
    # key               domain                          link text used in the "Other ways to buy" rows
    "federal":          dict(domain="signalitic.net",               label="Federal contracting officers", owned=True),
    "shop":             dict(domain="signalitic.net/shop",          label="Office & campus", owned=True),
    "paper-janitorial": dict(domain="bulkpapersupply.com",          label="Paper & janitorial supply", owned=False),   # bought 2026-12-10 order 4240149489; False until DNS resolves + https OK, then True + rebuild
    "restroom-supply":  dict(domain="restroomsupplydirect.com",     label="Restroom supply", owned=False),   # bought 2026-12-10 order 4240149489; False until DNS resolves + https OK, then True + rebuild
    "safety-ppe":       dict(domain="workplacesafetysupply.com",    label="Safety & PPE supply", owned=False),   # bought 2026-12-10 order 4240149489; False until DNS resolves + https OK, then True + rebuild
}
SECTOR_KEYS = ("paper-janitorial", "restroom-supply", "safety-ppe")     # one generated site each (sites.py)
REDIRECTS = {"signalitic.info": "federal", "signalitic.shop": "shop", "signalitic.store": "shop", "signalitic.online": "shop"}   # GoDaddy 301 forwarding set 2026-12-10 (forwarding drops paths, so pages never link these)


def domain(key):
    return DOMAINS[key]["domain"]


def url(key, path=""):
    return "https://%s/%s" % (domain(key), path)


def esc(s):
    return s.replace("&", "&amp;")


def doors(p="", site="federal"):
    """The 'Other ways to buy' row. p = path prefix from the page to its own site root ('' or '../').
    Pages of the federal site (root, facilities, primes) link to their siblings relatively; every other site by its domain."""
    if site == "federal":
        fed, fac, pri, shop = p or "./", p + "facilities/", p + "primes/", url("shop")
    else:   # shop
        fed, fac, pri, shop = url("federal"), url("federal", "facilities/"), url("federal", "primes/"), "./"
    links = [(fed, DOMAINS["federal"]["label"]), (shop, DOMAINS["shop"]["label"]), (fac, "Facilities & custodial"), (pri, "Primes & teaming")]
    links += [(url(k), DOMAINS[k]["label"]) for k in SECTOR_KEYS if DOMAINS[k]["owned"]]     # never link a domain we do not own
    return '<div class="doors"><b>Other ways to buy</b>' + "".join('<a href="%s">%s</a>' % (h, esc(t)) for h, t in links) + "</div>"


def sector_doors(slug):
    """Footer row of a sector site: the owned Signalitic sites only (federal root, its Illinois buyer path, the shop, Facilities),
    plus any other sector site whose domain is owned."""
    links = [(url("federal"), DOMAINS["federal"]["label"]), (url("federal", "#illinois"), "Illinois buyers"),
             (url("shop"), "Office &amp; campus shop"), (url("federal", "facilities/"), "Facilities &amp; custodial")]
    links += [(url(k), DOMAINS[k]["label"]) for k in SECTOR_KEYS if k != slug and DOMAINS[k]["owned"]]
    return '<div class="doors"><b>Other Signalitic Inc sites</b>' + "".join('<a href="%s">%s</a>' % (h, t if "&amp;" in t else esc(t)) for h, t in links) + "</div>"


def catalog_sentence():
    """Federal root: where to see items with sizes and packs. Lists the shop plus every sector site whose domain is owned."""
    ls = ['<a data-dom="shop" href="%s">office and campus shop</a>' % url("shop")]
    ls += ['<a data-dom="%s" href="%s">%s</a>' % (k, url(k), DOMAINS[k]["label"].lower().replace(" supply", "")) for k in SECTOR_KEYS if DOMAINS[k]["owned"]]
    j = ls[0] if len(ls) == 1 else ", ".join(ls[:-1]) + " or " + ls[-1]
    return "To see items with sizes and packs, browse the %s catalog%s." % (j, "" if len(ls) == 1 else "s")


def apply_marked(path, site="federal", p=""):
    """Rewrite, in a hand-written page, (a) <a data-dom="KEY" href="..."> to the current domain of KEY, and
    (b) the block between <!--doors--> and <!--/doors--> to the current 'Other ways to buy' row, and
    (c) the <!--catlinks--> sentence. Only domains with owned=True are ever linked."""
    full = os.path.join(here, path)
    h = io.open(full, encoding="utf-8").read()
    h2 = re.sub(r'(<a data-dom="([\w-]+)" href=")[^"]*(")', lambda m: m.group(1) + url(m.group(2)) + m.group(3), h)
    h2 = re.sub(r"<!--catlinks-->.*?<!--/catlinks-->", lambda m: "<!--catlinks-->" + catalog_sentence() + "<!--/catlinks-->", h2, flags=re.S)
    h2 = re.sub(r"<!--doors-->.*?<!--/doors-->", lambda m: "<!--doors-->" + doors(p, site) + "<!--/doors-->", h2, flags=re.S)
    if h2 != h:
        io.open(full, "w", encoding="utf-8", newline="\n").write(h2)
        print("   domains applied to", path)
    return h2 != h


def sync_federal_root():
    apply_marked("index.html", "federal", "")


if __name__ == "__main__":
    sync_federal_root()

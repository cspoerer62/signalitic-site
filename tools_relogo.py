"""Swap the old RSS-style mark (square + two arcs) for the 12-12 carton mark (Carl chose 'C': box with S shipping label, signal above).
Keeps each page's own background color; arcs take the old arc color (or the old accent when the old arcs were white).
Run: python tools_relogo.py   (patches sources, docs/, sites/ and sites-dist/; skips _preview/)."""
import io, os, re, sys, urllib.parse

here = os.path.dirname(os.path.abspath(__file__))
T, L, R, LABEL, SINK = "#F07A3C", "#D9531B", "#A83C0E", "#FFFFFF", "#0A1F3C"
WHITES = {"#fff", "#ffffff", "#f2eee4"}

def inner(arc, q):
    s = ('<g transform=QscaleQ>'
         '<path d=QM50 40 L80 52 L50 64 L20 52ZQ fill=QTOPQ/>'
         '<path d=QM20 52 L50 64 L50 90 L20 78ZQ fill=QLEFTQ/>'
         '<path d=QM50 64 L80 52 L80 78 L50 90ZQ fill=QRIGHTQ/>'
         '<g transform=Qmatrix(1,0.4,0,1,20,52)Q><rect x=Q4Q y=Q3Q width=Q22Q height=Q20Q rx=Q2Q fill=QLABELQ/>'
         '<g transform=Qtranslate(3,1) scale(.24)Q><path d=QM63 27.5 A15 15 0 1 0 50 50 A15 15 0 1 1 37 72.5Q fill=QnoneQ stroke=QSINKQ stroke-width=Q14Q/></g></g>'
         '<path d=QM42.2 29.5 A9 9 0 0 1 57.8 29.5Q fill=QnoneQ stroke=QARCQ stroke-width=Q6Q/>'
         '<path d=QM33.5 24.5 A19 19 0 0 1 66.5 24.5Q fill=QnoneQ stroke=QARCQ stroke-width=Q6Q/></g>')
    s = s.replace("QscaleQ", "Qscale(.4)Q")
    for k, v in (("TOP", T), ("LEFT", L), ("RIGHT", R), ("LABEL", LABEL), ("SINK", SINK), ("ARC", arc)):
        s = s.replace("Q" + k + "Q", "Q" + v + "Q")
    return s.replace("Q", q)

# plain markup, either quote style
PLAIN = re.compile(r"<rect x=(['\"])8\1 y=\1(?:24)\1 width=\1(?:8)\1 height=\1(?:8)\1 fill=\1([^'\"]+)\1(?:/>|></rect>)"
                   r"<path d=\1M8 17a15 15 0 0 1 15 15M8 9a23 23 0 0 1 23 23\1 fill=\1none\1 stroke=\1([^'\"]+)\1 stroke-width=\1(?:4)\1(?:/>|></path>)")
# url-encoded (favicons); %% doubled inside %-formatted python strings
ENC = re.compile(r"(%%?)3Crect x='8' y='24' width='8' height='8' fill='([^']+)'/(%%?)3E(%%?)3Cpath d='M8 17a15 15 0 0 1 15 15M8 9a23 23 0 0 1 23 23' fill='none' stroke='([^']+)' stroke-width='4'/(%%?)3E")

def arc_of(rect, stroke):
    if stroke.lower() in WHITES:
        return rect if "%" in rect else "#FFC21A"
    return stroke

def fix_plain(m):
    q, rect, stroke = m.group(1), m.group(2), m.group(3)
    return inner(arc_of(rect, stroke), q)

def fix_enc(m):
    pct, rect, stroke = m.group(1), m.group(2), m.group(5)
    a = arc_of(rect.replace("%23", "#").replace("%%23", "#"), stroke.replace("%23", "#").replace("%%23", "#"))
    if "%" in rect and "s" in rect:  # placeholder like %s
        a = rect
    s = inner(a, "'")
    enc = s.replace("<", "%3C").replace(">", "%3E").replace("#", "%23") if not a.startswith("%") else \
          s.replace("<", "%3C").replace(">", "%3E").replace("#", "%23")
    if pct == "%%":
        enc = enc.replace("%3C", "%%3C").replace("%3E", "%%3E").replace("%23", "%%23")
        enc = enc.replace("%%%%", "%%")
    return enc

changed = 0
for root, dirs, files in os.walk(here):
    if "_preview" in root or ".git" in root or "_review" in root:
        continue
    for f in files:
        if not f.endswith((".html", ".py", ".svg", ".sh", ".js")) or f == "tools_relogo.py":
            continue
        p = os.path.join(root, f)
        s = io.open(p, encoding="utf-8").read()
        n = PLAIN.sub(fix_plain, s)
        n = ENC.sub(fix_enc, n)
        if n != s:
            io.open(p, "w", encoding="utf-8", newline="").write(n)
            changed += 1
            print("patched", os.path.relpath(p, here))
print("files changed:", changed)

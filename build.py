"""Builds self-contained pages into docs/ (CSS and JS inlined) for hosting.
Run:  python build.py
"""
import io, os, re
here = os.path.dirname(os.path.abspath(__file__))
rd = lambda n: io.open(os.path.join(here, n), encoding="utf-8").read()
css, cfg, app = rd("styles.css"), rd("config.js"), rd("app.js")
os.makedirs(os.path.join(here, "docs"), exist_ok=True)
for page in ("index.html", "capability-statement.html"):
    h = rd(page)
    h = h.replace('<link rel="stylesheet" href="styles.css">', "<style>\n" + css + "\n</style>")
    h = h.replace('<script src="config.js"></script>', "<script>\n" + cfg + "\n</script>")
    h = h.replace('<script src="app.js"></script>', "<script>\n" + app + "\n</script>")
    assert "styles.css" not in h and 'src="config.js"' not in h and 'src="app.js"' not in h, page
    io.open(os.path.join(here, "docs", page), "w", encoding="utf-8", newline="\n").write(h)
    print(page, len(h), "bytes")
io.open(os.path.join(here, "docs", ".nojekyll"), "w").write("")

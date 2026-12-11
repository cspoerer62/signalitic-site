#!/usr/bin/env bash
# Publish the three sector sites, each to its own GitHub Pages repo with its own custom domain.
# Run after:  python sites.py && python build.py sites   (and python check_sites.py passes)
# Each repo holds only sites-dist/<slug>/ + CNAME. Safe to re-run: it force-pushes a fresh one-commit history.
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
owner=cspoerer62
work="${TEMP:-/c/Users/Owner/AppData/Local/Temp}/signalitic-sector-deploy"
declare -A REPO=( [paper-janitorial]=bulkpapersupply [restroom-supply]=restroomsupplydirect [safety-ppe]=workplacesafetysupply )
declare -A DOM=( [paper-janitorial]=bulkpapersupply.com [restroom-supply]=restroomsupplydirect.com [safety-ppe]=workplacesafetysupply.com )

for slug in paper-janitorial restroom-supply safety-ppe; do
  repo="${REPO[$slug]}"; dom="${DOM[$slug]}"; d="$work/$repo"
  gh repo view "$owner/$repo" >/dev/null 2>&1 || gh repo create "$owner/$repo" --public --description "Signalitic Inc: $dom" >/dev/null
  rm -rf "$d"; mkdir -p "$d"
  cp "$here/sites-dist/$slug/"*.html "$d/"
  printf '%s\n' "$dom" > "$d/CNAME"
  touch "$d/.nojekyll"
  git -C "$d" init -q -b main
  git -C "$d" add -A
  git -C "$d" -c user.name="Signalitic" -c user.email="sales@signalitic.net" commit -q -m "Publish $dom"
  git -C "$d" push -q -f "https://github.com/$owner/$repo.git" main
  # Pages: serve main branch root; set the custom domain (idempotent)
  gh api "repos/$owner/$repo/pages" >/dev/null 2>&1 || \
    gh api -X POST "repos/$owner/$repo/pages" -f "source[branch]=main" -f "source[path]=/" >/dev/null
  gh api -X PUT "repos/$owner/$repo/pages" -f "cname=$dom" >/dev/null || true
  echo "published $dom <- $owner/$repo"
done

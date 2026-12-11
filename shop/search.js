/* Signalitic Supplies - header search with typeahead, on every shop page.
   The form submits to catalog.html?q=... even with scripts off. With scripts on, the first time the box gets focus it
   fetches catalog-suggest.json (item names only) and shows up to 8 matching items and categories as you type.
   On catalog.html itself catalog.js owns the box (live results), so this file steps aside there. */
(function () {
  "use strict";
  var form = document.getElementById("hsForm"), input = document.getElementById("hsQ"), box = document.getElementById("hsSug");
  if (!form || !input || !box) return;
  var data = null, loading = false, sel = -1, shown = [];
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };

  function load() {
    if (data || loading || !window.fetch || location.protocol === "file:") return;
    loading = true;
    fetch("catalog-suggest.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) {
      d.i.forEach(function (x) { x.push(x[1].toLowerCase()); });
      data = d; loading = false;
      if (document.activeElement === input) update();
    }).catch(function () { loading = false; });
  }
  function tokens(q) { return q.toLowerCase().split(/[^a-z0-9.\/#+%-]+/).filter(Boolean); }
  function hit(h, t) {
    if (h.indexOf(t) >= 0) return true;
    if (t.length > 3 && t.slice(-2) === "es" && h.indexOf(t.slice(0, -2)) >= 0) return true;
    if (t.length > 3 && t.slice(-1) === "s" && h.indexOf(t.slice(0, -1)) >= 0) return true;
    return false;
  }
  function close() { box.hidden = true; box.innerHTML = ""; sel = -1; shown = []; input.setAttribute("aria-expanded", "false"); input.removeAttribute("aria-activedescendant"); }
  function row(k, tag, title, sub) {
    return '<a class="hs-opt" role="option" id="hso' + k + '" href="' + esc(shown[k].href) + '" tabindex="-1">' +
      (tag ? "<i>" + tag + "</i>" : "") + "<span>" + esc(title) + "</span><small>" + esc(sub) + "</small></a>";
  }
  function update() {
    if (window.SIGCAT || !data) { close(); return; }
    var toks = tokens(input.value);
    if (!toks.length) { close(); return; }
    var cats = data.c.filter(function (c) { var n = c[1].toLowerCase(); return toks.every(function (t) { return hit(n, t); }); }).slice(0, 2);
    var found = [];
    for (var i = 0; i < data.i.length; i++) {
      var x = data.i[i], ok = true, sc = 0;
      for (var j = 0; j < toks.length; j++) {
        if (!hit(x[3], toks[j])) { ok = false; break; }
        var p = x[3].indexOf(toks[j]);
        sc += p === 0 ? 3 : (p > 0 && /\W/.test(x[3].charAt(p - 1)) ? 2 : 0);
      }
      if (ok) found.push({ x: x, s: sc, i: i });
    }
    found.sort(function (a, b) { return b.s - a.s || a.i - b.i; });
    var catName = {}; data.c.forEach(function (c) { catName[c[0]] = c[1]; });
    shown = [];
    var h = "";
    cats.forEach(function (c) { shown.push({ href: "catalog.html?cat=" + encodeURIComponent(c[0]) }); h += row(shown.length - 1, "Category", c[1], c[2] + " items"); });
    found.slice(0, 8).forEach(function (f) { shown.push({ href: "catalog.html#item=" + encodeURIComponent(f.x[0]) }); h += row(shown.length - 1, "", f.x[1], catName[f.x[2]] || ""); });
    var q = input.value.trim();
    shown.push({ href: "catalog.html?q=" + encodeURIComponent(q) });
    h += row(shown.length - 1, "", "Search the catalog for “" + q + "”", found.length ? found.length + (found.length === 1 ? " match" : " matches") : "no match, we can still quote it");
    box.innerHTML = h; box.hidden = false; sel = -1;
    input.setAttribute("aria-expanded", "true");
  }
  function mark(k) {
    var opts = box.querySelectorAll(".hs-opt");
    Array.prototype.forEach.call(opts, function (o, n) { o.classList.toggle("on", n === k); o.setAttribute("aria-selected", String(n === k)); });
    sel = k;
    if (k >= 0) { input.setAttribute("aria-activedescendant", "hso" + k); if (opts[k].scrollIntoView) opts[k].scrollIntoView({ block: "nearest" }); } else input.removeAttribute("aria-activedescendant");
  }

  input.addEventListener("focus", load);
  input.addEventListener("input", function () { load(); update(); });
  input.addEventListener("keydown", function (ev) {
    if (window.SIGCAT) return;
    var n = shown.length;
    if (ev.key === "ArrowDown" && n) { ev.preventDefault(); mark((sel + 1) % n); }
    else if (ev.key === "ArrowUp" && n) { ev.preventDefault(); mark(sel <= 0 ? n - 1 : sel - 1); }
    else if (ev.key === "Escape") { close(); }
    else if (ev.key === "Enter" && sel >= 0 && shown[sel]) { ev.preventDefault(); location.href = shown[sel].href; }
  });
  box.addEventListener("mousedown", function (ev) { ev.preventDefault(); });   /* keep focus in the box so a click on a suggestion is not lost to blur */
  document.addEventListener("click", function (ev) { if (!form.contains(ev.target)) close(); });
  input.addEventListener("blur", function () { setTimeout(close, 150); });
})();

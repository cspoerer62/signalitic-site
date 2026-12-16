/* Signalitic Supplies - searchable catalog and quote list.
   Reads the item list from <script id="catalog-data"> (written by gen_site.py from catalog/catalog.json).
   No frameworks, no external requests. The quote list is kept in this browser's localStorage only. */
(function () {
  "use strict";
  function shown(n) { n = +n; return String(n).indexOf("666") >= 0 ? (Math.floor(n / 50) * 50) + "+" : String(n); }   /* Carl 12-11: never print 666 */
  var dataEl = document.getElementById("catalog-data");
  if (!dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var C = window.SIGNALITIC || {};
  var EMAIL = C.email || "sales@signalitic.net";
  var PAGE = 48;
  var STORE = "signalitic.catalog.quote.v1";

  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) {
    return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; });
  };

  /* ---------- data prep ---------- */
  var UNIT = { CS: "case", EA: "each", BX: "box", PK: "pack", RL: "roll", DZ: "dozen", PR: "pair", ST: "set", KT: "kit", BD: "bundle", BE: "bundle", BG: "bag", GR: "gross", LB: "pound", CT: "carton", BL: "bale" };
  var SUFFIX = { in: "in", ft: "ft", yd: "yd", mil: "mil", oz: "oz", gal: "gal", qt: "qt", lb: "lb", mm: "mm", ml: "mL", k: "K", v: "V", a: "A", ah: "Ah", mah: "mAh", db: "dB", hp: "hp", w: "W", pct: "%" };
  var SKIP = { case_pack: 1, pack: 1, packs_per_case: 1, model_match: 1, note: 1, message: 1 };
  var catIndex = {}, catById = {}, subById = {};
  D.cats.forEach(function (c, ci) {
    catIndex[c.id] = ci; catById[c.id] = c;
    c.subs.forEach(function (s, si) { s._t = (ci + si) % 2; subById[c.id + "/" + s.id] = s; });
  });

  function humanKey(k) {
    var m = k.match(/^(.*)_([A-Za-z]+)$/), unit = "";
    if (m && SUFFIX[m[2].toLowerCase()]) { k = m[1]; unit = SUFFIX[m[2].toLowerCase()]; }
    var t = k.replace(/_/g, " ");
    return { label: t.charAt(0).toUpperCase() + t.slice(1), unit: unit };
  }
  function specList(sp) {
    var out = [];
    Object.keys(sp).forEach(function (k) {
      if (out.length >= 4 || SKIP[k]) return;
      var v = sp[k];
      if (v === false || v === null || v === "") return;
      var h = humanKey(k);
      if (v === true) { out.push([h.label, ""]); return; }
      var val = String(v);
      if (h.unit && /^[\d.\/\- x]+$/.test(val)) val += " " + (h.unit === "%" ? "" : h.unit);
      if (h.unit === "%" && /^[\d.]+$/.test(String(v))) val = v + "%";
      if (val.length > 34) val = val.slice(0, 32) + "...";
      out.push([h.label, val.trim()]);
    });
    return out;
  }

  var items = D.items;
  function prepItem(it, ix) {
    it.ix = ix;
    var c = catById[it.c], s = subById[it.c + "/" + it.s];
    it._t = s ? s._t : 0;
    var parts = [it.n, it.k.join(" "), c ? c.name : "", s ? s.name : "", it.p];
    Object.keys(it.sp).forEach(function (k) { parts.push(k.replace(/_/g, " ")); parts.push(String(it.sp[k])); });
    it._h = parts.join(" ").toLowerCase();
    it._n = it.n.toLowerCase();
    it._k = it.k.join(" ").toLowerCase();
    it._specs = specList(it.sp);
  }
  items.forEach(prepItem);

  /* ---------- lazy product lines: the shop catalog keeps its first lines in this page and loads the rest (D.rest, a JSON file next to the page) ---------- */
  var restState = D.rest ? "pending" : "done", restWait = [];
  function loadRest(cb) {
    if (cb) restWait.push(cb);
    if (restState === "done" || restState === "failed") { flushRest(); return; }
    if (restState === "loading") return;
    restState = "loading";
    var fail = function () { restState = "failed"; flushRest(); };
    if (!window.fetch) { fail(); return; }
    fetch(D.rest).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (more) {
      more.forEach(function (it) { items.push(it); prepItem(it, items.length - 1); });
      restState = "done"; flushRest();
    }).catch(fail);
  }
  function flushRest() { var w = restWait; restWait = []; w.forEach(function (f) { f(); }); }
  function partial() { return restState === "pending" || restState === "loading"; }

  /* ---------- state ---------- */
  var state = { q: "", cat: "", sub: "", epa: false, sds: false, who: "", shown: PAGE };
  var els = {
    q: $("catQ") || $("hsQ"), form: $("catSearchForm") || $("hsForm"), nav: $("catNav"), title: $("catTitle"), chips: $("catChips"), subFs: $("subFs"), subList: $("subList"), epa: $("fEpa"), sds: $("fSds"), who: $("fWho"),
    count: $("catCount"), grid: $("catGrid"), empty: $("catEmpty"), more: $("catMore"), filters: $("catFilters"), filterBtn: $("filterBtn"), filterBadge: $("filterBadge"),
    clear: $("clearAll")
  };

  var BASE = (location.pathname.split("/").pop() || "catalog.html");
  function isDefault() { return !state.q && !state.cat && !state.sub && !state.epa && !state.sds && !state.who; }
  function tokens(q) { return q.toLowerCase().split(/[^a-z0-9.\/#+%-]+/).filter(function (t) { return t; }); }
  function hit(h, t) {
    if (h.indexOf(t) >= 0) return true;
    if (t.length > 3 && t.slice(-2) === "es" && h.indexOf(t.slice(0, -2)) >= 0) return true;
    if (t.length > 3 && t.slice(-1) === "s" && h.indexOf(t.slice(0, -1)) >= 0) return true;
    return false;
  }
  /* skip: "cat" or "sub" leaves that facet out, so its own counts show what each choice would give */
  function filtered(skip) {
    var toks = tokens(state.q), out = [];
    for (var i = 0; i < items.length; i++) {
      var it = items[i];
      if (skip !== "cat" && state.cat && it.c !== state.cat) continue;
      if (skip !== "cat" && skip !== "sub" && state.sub && it.s !== state.sub) continue;
      if (state.epa && !it.e) continue;
      if (state.sds && !it.d) continue;
      if (state.who && (!it.l || it.l.indexOf(state.who) < 0)) continue;
      var ok = true, score = 0;
      for (var j = 0; j < toks.length; j++) {
        if (!hit(it._h, toks[j])) { ok = false; break; }
        if (it._n.indexOf(toks[j]) >= 0) score += 3;
        else if (it._k.indexOf(toks[j]) >= 0) score += 1;
      }
      if (!ok) continue;
      out.push({ it: it, s: score });
    }
    if (toks.length) out.sort(function (a, b) { return b.s - a.s || a.it.ix - b.it.ix; });
    return out.map(function (r) { return r.it; });
  }

  /* ---------- rendering ---------- */
  function renderChips() {
    var base = filtered("cat"), counts = {}, total = base.length;
    base.forEach(function (it) { counts[it.c] = (counts[it.c] || 0) + 1; });
    if (partial() && D.cc) { counts = D.cc; total = D.total; }   /* counts for the lines not loaded yet come with the page */
    var h = '<button type="button" class="cat-chip' + (!state.cat ? " on" : "") + '" data-cat="" aria-pressed="' + (!state.cat) + '">All lines <b>' + shown(total) + "</b></button>";
    D.cats.forEach(function (c, i) {
      var n = counts[c.id] || 0, on = state.cat === c.id;
      h += '<button type="button" class="cat-chip c' + (i % 2) + (on ? " on" : "") + (n ? "" : " zero") + '" data-cat="' + esc(c.id) + '" aria-pressed="' + on + '">' + esc(c.name) + " <b>" + n + "</b></button>";
    });
    els.chips.innerHTML = h;
    if (els.nav) {
      var nh = '<ul class="cat-nav"><li><a href="' + BASE + '" data-cat=""' + (!state.cat ? ' class="on" aria-current="true"' : "") + ">All lines <b>" + shown(total) + "</b></a></li>";
      D.cats.forEach(function (c) {
        var n = counts[c.id] || 0, on = state.cat === c.id;
        nh += '<li><a href="' + BASE + "?cat=" + encodeURIComponent(c.id) + '" data-cat="' + esc(c.id) + '"' + (on ? ' class="on" aria-current="true"' : (n ? "" : ' class="zero"')) + ">" + esc(c.name) + " <b>" + n + "</b></a></li>";
      });
      els.nav.innerHTML = nh + "</ul>";
    }
  }
  function renderSubs() {
    if (!state.cat) {
      els.subList.innerHTML = '<p class="cat-help">Pick a product line above to narrow by type of item.</p>';
      return;
    }
    var base = filtered("sub"), counts = {};
    base.forEach(function (it) { counts[it.s] = (counts[it.s] || 0) + 1; });
    var c = catById[state.cat];
    var h = '<label class="cat-radio"><input type="radio" name="sub" value=""' + (!state.sub ? " checked" : "") + "> <span>All types</span> <b>" + shown(base.length) + "</b></label>";
    c.subs.forEach(function (s) {
      var n = counts[s.id] || 0;
      h += '<label class="cat-radio' + (n ? "" : " zero") + '"><input type="radio" name="sub" value="' + esc(s.id) + '"' + (state.sub === s.id ? " checked" : "") + "> <span>" + esc(s.name) + "</span> <b>" + n + "</b></label>";
    });
    els.subList.innerHTML = h;
  }
  function cardHtml(it) {
    var badges = "";
    if (it.d) badges += '<span class="cc-badge sds">SDS</span>';
    var pack = it.p ? esc(it.p) + " &middot; " : "";
    var unit = UNIT[it.u] ? "Unit: " + UNIT[it.u] : "Unit: " + esc(it.u);
    var specs = it._specs.map(function (s) { return "<li><span>" + esc(s[0]) + "</span>" + (s[1] ? " " + esc(s[1]) : "") + "</li>"; }).join("");
    return '<article class="ccard" data-ix="' + it.ix + '">' +
      '<div class="cc-top"><a class="cc-tile t' + it._t + '" href="#item=' + encodeURIComponent(it.i) + '" tabindex="-1" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#ci-' + esc(it.ic) + '"/></svg></a>' +
      '<div class="cc-badges">' + badges + "</div></div>" +
      '<h3 class="cc-name"><a href="#item=' + encodeURIComponent(it.i) + '">' + esc(it.n) + "</a></h3>" +
      '<p class="cc-pack">' + pack + unit + "</p>" +
      (specs ? '<ul class="cc-specs">' + specs + "</ul>" : "") +
      '<div class="cc-buy"><label class="sr" for="qty-' + it.ix + '">Quantity for ' + esc(it.n) + '</label>' +
      '<input class="cc-qty" id="qty-' + it.ix + '" type="number" min="1" max="99999" value="1" inputmode="numeric">' +
      '<button class="btn blue sm cc-add" type="button" data-add="' + it.ix + '">Add to quote list</button></div></article>';
  }
  /* ---------- table view: columns picked from the specs the shown items actually share ---------- */
  var VIEWDEF = dataEl.getAttribute("data-view") === "table";
  var view = (VIEWDEF && window.innerWidth >= 900) ? "table" : "grid";
  function specVal(sp, k) {
    var v = sp[k]; if (v === false || v === null || v === "" || v === undefined) return "";
    if (v === true) return "Yes";
    var h = humanKey(k), val = String(v);
    if (h.unit === "%" && /^[\d.]+$/.test(val)) return v + "%";
    if (h.unit && /^[\d.\/\- x]+$/.test(val)) val += " " + h.unit;
    return val.trim();
  }
  function tableHtml(list) {
    var freq = {}, order = [];
    list.forEach(function (it) { Object.keys(it.sp).forEach(function (k) { if (SKIP[k] || specVal(it.sp, k) === "") return; if (!freq[k]) { freq[k] = 0; order.push(k); } freq[k]++; }); });
    var cols = order.filter(function (k) { return freq[k] >= Math.max(2, list.length * 0.35); }).slice(0, 5);
    var h = '<div class="ctable-wrap"><table class="ctable"><thead><tr><th scope="col">Item</th>' +
      cols.map(function (k) { return '<th scope="col">' + esc(humanKey(k).label) + "</th>"; }).join("") +
      '<th scope="col">Pack</th><th scope="col"><span class="sr">Quantity and add</span></th></tr></thead><tbody>';
    list.forEach(function (it) {
      h += '<tr class="crow" data-ix="' + it.ix + '"><th scope="row"><a class="cc-lk" href="#item=' + encodeURIComponent(it.i) + '">' + esc(it.n) + "</a>" + (it.d ? ' <span class="cc-badge sds">SDS</span>' : "") + "</th>" +
        cols.map(function (k) { var v = specVal(it.sp, k); return v ? "<td>" + esc(v) + "</td>" : "<td class=\"nil\">&ndash;</td>"; }).join("") +
        "<td>" + esc(it.p || it.u) + '</td><td class="t-buy"><div class="tb"><label class="sr" for="qty-' + it.ix + '">Quantity for ' + esc(it.n) + '</label>' +
        '<input class="cc-qty" id="qty-' + it.ix + '" type="number" min="1" max="99999" value="1" inputmode="numeric">' +
        '<button class="btn blue sm cc-add" type="button" data-add="' + it.ix + '">Add</button></div></td></tr>';
    });
    return h + "</tbody></table></div>";
  }
  Array.prototype.forEach.call(document.querySelectorAll(".cat-view"), function (n) { n.parentNode.removeChild(n); });   /* the saved page already holds one */
  var vbar = document.createElement("div");
  vbar.className = "cat-view"; vbar.setAttribute("role", "group"); vbar.setAttribute("aria-label", "View");
  vbar.innerHTML = '<button type="button" data-view="table">Table</button><button type="button" data-view="grid">Cards</button>';
  els.count.parentNode.appendChild(vbar);
  vbar.addEventListener("click", function (ev) { var b = ev.target.closest("[data-view]"); if (!b) return; view = b.getAttribute("data-view"); renderResults(); });

  var matches = [];
  function renderResults() {
    matches = filtered();
    var n = matches.length, show = Math.min(state.shown, n);
    if (partial()) n = D.total;   /* default view only: renderAll waits for the rest before any search or filter */
    els.count.textContent = "Showing " + shown(n) + " of " + shown(D.total) + " items" + (restState === "failed" ? ". Part of the catalog could not load: call or email your list and we will quote it." : "");
    Array.prototype.forEach.call(vbar.querySelectorAll("[data-view]"), function (b) { b.setAttribute("aria-pressed", String(b.getAttribute("data-view") === view)); });
    if (els.title) {
      var ttl = state.q ? "Results for \u201c" + state.q + "\u201d" + (state.cat ? " in " + catById[state.cat].name : "") : (state.cat ? catById[state.cat].name + (state.sub && subById[state.cat + "/" + state.sub] ? ": " + subById[state.cat + "/" + state.sub].name : "") : "");
      els.title.textContent = ttl; els.title.hidden = !ttl;
    }
    if (els.q && document.activeElement !== els.q && els.q.value !== state.q) els.q.value = state.q;
    els.grid.classList.toggle("tableview", view === "table");
    els.grid.innerHTML = view === "table" ? tableHtml(matches.slice(0, show)) : matches.slice(0, show).map(cardHtml).join("");
    els.empty.hidden = n > 0;
    els.grid.hidden = n === 0;
    els.more.hidden = show >= n;
    if (show < n) els.more.textContent = "Show " + Math.min(PAGE, n - show) + " more (" + (n - show) + " left)";
  }
  function renderAll() {
    if (partial() && !isDefault()) {   /* a search or filter needs every line */
      els.count.textContent = "Loading the full catalog...";
      loadRest(renderAll); syncUrl(); return;
    }
    renderChips(); renderSubs(); renderResults();
    var active = (state.epa ? 1 : 0) + (state.sds ? 1 : 0) + (state.who ? 1 : 0) + (state.sub ? 1 : 0);
    els.filterBadge.hidden = !active; els.filterBadge.textContent = active;
    if (els.epa) els.epa.checked = state.epa; els.sds.checked = state.sds; els.who.value = state.who;
    syncUrl();
  }
  function syncUrl() {
    try {
      var p = [];
      if (state.q) p.push("q=" + encodeURIComponent(state.q));
      if (state.cat) p.push("cat=" + encodeURIComponent(state.cat));
      if (state.sub) p.push("sub=" + encodeURIComponent(state.sub));
      history.replaceState(null, "", location.pathname + (p.length ? "?" + p.join("&") : "") + location.hash);
    } catch (e) { /* file:// and sandboxed frames may refuse; the page still works */ }
  }
  function setState(patch) { for (var k in patch) state[k] = patch[k]; state.shown = PAGE; renderAll(); }

  /* ---------- events: search and filters ---------- */
  var timer = null;
  els.q.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(function () { setState({ q: els.q.value.trim() }); }, 160);
  });
  els.form.addEventListener("submit", function (ev) { ev.preventDefault(); clearTimeout(timer); setState({ q: els.q.value.trim() }); });
  function catClick(ev) {
    var b = ev.target.closest("[data-cat]"); if (!b) return;
    ev.preventDefault();
    setState({ cat: b.getAttribute("data-cat"), sub: "" });
  }
  els.chips.addEventListener("click", catClick);
  if (els.nav) els.nav.addEventListener("click", catClick);
  els.subList.addEventListener("change", function (ev) { if (ev.target.name === "sub") setState({ sub: ev.target.value }); });
  if (els.epa) els.epa.addEventListener("change", function () { setState({ epa: els.epa.checked }); });
  els.sds.addEventListener("change", function () { setState({ sds: els.sds.checked }); });
  els.who.addEventListener("change", function () { setState({ who: els.who.value }); });
  function clearAll() { els.q.value = ""; setState({ q: "", cat: "", sub: "", epa: false, sds: false, who: "" }); }
  els.clear.addEventListener("click", clearAll);
  $("emptyClear").addEventListener("click", clearAll);
  els.more.addEventListener("click", function () {
    var before = els.grid.children.length;
    state.shown += PAGE;
    if (partial() && state.shown > matches.length) { loadRest(function () { renderResults(); }); return; }
    renderResults();
    var next = els.grid.children[before]; if (next) { var f = next.querySelector("input"); if (f) f.focus({ preventScroll: false }); }
  });
  els.filterBtn.addEventListener("click", function () {
    var on = !els.filters.classList.contains("open");
    els.filters.classList.toggle("open", on);
    els.filterBtn.setAttribute("aria-expanded", on ? "true" : "false");
  });

  /* ---------- quote list ---------- */
  var lines = [];
  try { lines = JSON.parse(localStorage.getItem(STORE) || "[]").filter(function (l) { return l && l.n && l.q > 0; }); } catch (e) { lines = []; }
  var fab = $("qFab"), panel = $("qPanel"), scrim = $("qScrim"), qLines = $("qLines"), qEmpty = $("qEmpty"), qCount = $("qCount"), qMsg = $("qMsg"), qForm = $("qForm");
  var live = document.createElement("div");
  live.className = "sr"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite"); document.body.appendChild(live);
  var say = function (t) { live.textContent = ""; setTimeout(function () { live.textContent = t; }, 30); };
  var clampQty = function (v) { v = parseInt(v, 10); if (!(v > 0)) v = 1; return Math.min(v, 99999); };

  function save() { try { localStorage.setItem(STORE, JSON.stringify(lines)); } catch (e) { /* private mode: list lasts for this visit */ } }
  function renderQuote() {
    qCount.textContent = lines.length;
    if (window.SIG_QCOUNT) window.SIG_QCOUNT();
    qCount.setAttribute("aria-label", lines.length + (lines.length === 1 ? " line" : " lines") + " in your quote list");
    fab.classList.toggle("has", lines.length > 0);
    qEmpty.hidden = lines.length > 0;
    qLines.innerHTML = lines.map(function (l, i) {
      return '<li class="qline" data-i="' + i + '"><div class="ql-main"><b>' + esc(l.n) + "</b>" +
        '<small>' + (l.id ? (l.p ? esc(l.p) : "Catalog item") : "Custom line, not in the catalog") + "</small></div>" +
        '<div class="ql-ctl"><label class="sr" for="ql-' + i + '">Quantity for ' + esc(l.n) + '</label>' +
        '<input id="ql-' + i + '" class="ql-qty" type="number" min="1" max="99999" value="' + l.q + '" inputmode="numeric">' +
        '<button type="button" class="ql-rm" data-rm="' + i + '" aria-label="Remove ' + esc(l.n) + '">Remove</button></div></li>';
    }).join("");
  }
  function addLine(line) {
    if (line.id) {
      for (var i = 0; i < lines.length; i++) if (lines[i].id === line.id) { lines[i].q = Math.min(lines[i].q + line.q, 99999); save(); renderQuote(); return; }
    }
    lines.push(line); save(); renderQuote();
  }
  els.grid.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-add]"); if (!b) return;
    var it = items[+b.getAttribute("data-add")], card = b.closest(".ccard, .crow");
    var qty = clampQty(card.querySelector(".cc-qty").value);
    card.querySelector(".cc-qty").value = qty;
    addLine({ id: it.i, n: it.n, p: it.p, q: qty });
    b.textContent = "Added"; b.classList.add("done");
    setTimeout(function () { b.textContent = "Add to quote list"; b.classList.remove("done"); }, 1400);
    say(qty + " added: " + it.n + ". " + lines.length + (lines.length === 1 ? " line" : " lines") + " in your quote list.");
  });
  qLines.addEventListener("change", function (ev) {
    var t = ev.target; if (!t.classList.contains("ql-qty")) return;
    var i = +t.closest(".qline").getAttribute("data-i"); lines[i].q = clampQty(t.value); t.value = lines[i].q; save();
  });
  qLines.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-rm]"); if (!b) return;
    var i = +b.getAttribute("data-rm"), name = lines[i].n;
    lines.splice(i, 1); save(); renderQuote(); say("Removed " + name + ".");
    var next = qLines.querySelector(".ql-qty") || $("qcText"); if (next) next.focus();
  });
  $("qCustom").addEventListener("submit", function (ev) {
    ev.preventDefault();
    var t = $("qcText"), txt = t.value.trim().replace(/\s+/g, " ");
    if (!txt) { t.focus(); return; }
    addLine({ id: "", n: txt, p: "", q: clampQty($("qcQty").value) });
    t.value = ""; $("qcQty").value = 1; t.focus(); say("Custom line added.");
  });
  $("emptyCustom").addEventListener("click", function () {
    if (state.q) addLine({ id: "", n: state.q, p: "", q: 1 });
    openPanel();
    if (!state.q) $("qcText").focus();
  });
  $("qClear").addEventListener("click", function () {
    if (!lines.length) return;
    lines = []; save(); renderQuote(); $("qFallback").hidden = true; say("Quote list cleared.");
  });

  /* panel open / close with focus handling */
  var lastFocus = null;
  function openPanel() {
    lastFocus = document.activeElement;
    panel.hidden = false; scrim.hidden = false; document.body.classList.add("qopen");
    fab.setAttribute("aria-expanded", "true");
    $("qClose").focus();
  }
  function closePanel() {
    panel.hidden = true; scrim.hidden = true; document.body.classList.remove("qopen");
    fab.setAttribute("aria-expanded", "false");
    (lastFocus && document.contains(lastFocus) ? lastFocus : fab).focus();
  }
  fab.addEventListener("click", function () { panel.hidden ? openPanel() : closePanel(); });
  $("qClose").addEventListener("click", closePanel);
  scrim.addEventListener("click", closePanel);
  document.addEventListener("keydown", function (ev) {
    var cur = !ip.hidden ? ip : (!panel.hidden ? panel : null);
    if (!cur) return;
    if (ev.key === "Escape") { ev.preventDefault(); if (cur === ip) closeItem(); else closePanel(); return; }
    if (ev.key !== "Tab") return;
    var f = [].slice.call(cur.querySelectorAll("button, input, select, textarea, a[href]")).filter(function (e) { return !e.disabled && e.offsetParent !== null; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (ev.shiftKey && (document.activeElement === first || document.activeElement === cur)) { ev.preventDefault(); last.focus(); }
    else if (!ev.shiftKey && document.activeElement === last) { ev.preventDefault(); first.focus(); }
  });
  window.addEventListener("storage", function (ev) {
    if (ev.key !== STORE) return;
    try { lines = JSON.parse(ev.newValue || "[]"); } catch (e) { lines = []; }
    renderQuote();
  });

  /* compose the email */
  function compose() {
    var v = function (n) { return (qForm.elements[n].value || "").trim(); };
    var n = lines.length;
    var subject = "RFQ: " + n + (n === 1 ? " item" : " items") + " from the " + (D.site || "Signalitic catalog");
    var out = ["Quote list (" + n + (n === 1 ? " line" : " lines") + "):", ""];
    lines.forEach(function (l) {
      out.push(l.q + " x " + l.n + (l.p && l.n.indexOf(l.p) < 0 ? " (" + l.p + ")" : ""));
      out.push("    " + (l.id ? "Item ID: " + l.id : "Custom line (not in the catalog)"));
    });
    out = out.concat(["",
      "Name: " + v("name"),
      "Office or agency: " + v("agency"),
      "Deliver-to ZIP: " + v("zip"),
      "I am a: " + v("who"),
      "How will you pay: " + v("pay"),
      "Reply to: " + (v("email") || "(the address this email is sent from)")].concat(D.site ? ["Sent from: " + D.site + ", a Signalitic Inc store"] : []));
    return { subject: subject, body: out.join("\n") };
  }
  qForm.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var err = function (t, el) { qMsg.textContent = t; qMsg.classList.add("err"); if (el) el.focus(); };
    if (!lines.length) { err("Add at least one item or custom line first.", $("qcText")); return; }
    var m = compose();
    $("qText").value = "To: " + EMAIL + "\nSubject: " + m.subject + "\n\n" + m.body;
    $("qFallback").hidden = false;
    qMsg.classList.remove("err");
    var url = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(m.subject) + "&body=" + encodeURIComponent(m.body);
    qMsg.textContent = url.length > 1900
      ? "This is a long list, and some email programs cut long links short. Check the message that opens, or use the copy box below."
      : "Opening your email program. If nothing opens, use the copy box below.";
    var a = document.createElement("a");
    a.href = url; a.id = "qMailto"; a.className = "sr"; a.tabIndex = -1; a.setAttribute("aria-hidden", "true");
    document.body.appendChild(a); a.click(); document.body.removeChild(a);
  });
  /* fallback row for webmail users: copy text, Open in Gmail, Open in Outlook, call line (shared code in app.js) */
  if (window.SigRfq) {
    window.SigRfq.mount(qForm.querySelector(".qp-actions"), function () {
      if (!lines.length) { qMsg.textContent = "Add at least one item or custom line first."; qMsg.classList.add("err"); $("qcText").focus(); return null; }
      qMsg.classList.remove("err");
      return compose();
    });
  }
  $("qCopy").addEventListener("click", function () {
    var btn = $("qCopy"), txt = $("qText");
    var done = function () { btn.textContent = "Copied"; setTimeout(function () { btn.textContent = "Copy RFQ text"; }, 2200); };
    txt.focus(); txt.select();
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(txt.value).then(done, function () { try { document.execCommand("copy"); done(); } catch (e) { /* user can copy by hand */ } });
    } else { try { document.execCommand("copy"); done(); } catch (e) { /* user can copy by hand */ } }
  });

  /* ---------- item detail: catalog.html#item=<id> (or ?item=<id>) opens a panel with the full specs ---------- */
  var ip = $("iPanel"), iscrim = $("iScrim"), ibody = $("iBody"), iclose = $("iClose");
  var baseTitle = document.title, ipFocus = null, ipItem = null;
  function findItem(id) { for (var i = 0; i < items.length; i++) if (items[i].i === id) return items[i]; return null; }
  function itemHref(id) { return BASE + "#item=" + encodeURIComponent(id); }
  function detailHtml(it) {
    var c = catById[it.c], sb = subById[it.c + "/" + it.s], rows = [];
    if (c) rows.push(["Product line", '<a href="' + BASE + "?cat=" + encodeURIComponent(c.id) + '" data-go="' + esc(c.id) + '">' + esc(c.name) + "</a>"]);
    if (sb) rows.push(["Type of item", '<a href="' + BASE + "?cat=" + encodeURIComponent(c.id) + "&sub=" + encodeURIComponent(sb.id) + '" data-go="' + esc(c.id) + '" data-sub="' + esc(sb.id) + '">' + esc(sb.name) + "</a>"]);
    if (it.p) rows.push(["Pack", esc(it.p)]);
    rows.push(["Order unit", esc(UNIT[it.u] || it.u)]);
    Object.keys(it.sp).forEach(function (k) {
      if (SKIP[k]) return;
      var v = specVal(it.sp, k); if (v === "") return;
      rows.push([humanKey(k).label, esc(v)]);
    });
    rows.push(["Catalog item ID", '<code>' + esc(it.i) + "</code>"]);
    var badges = (it.d ? '<span class="cc-badge sds">SDS available</span>' : "") + (it.e ? '<span class="cc-badge epa">Recycled-content item type</span>' : "");
    var rel = [];
    for (var i = 0; i < items.length && rel.length < 4; i++) if (items[i] !== it && items[i].c === it.c && items[i].s === it.s) rel.push(items[i]);
    var h = '<div class="ip-top"><span class="cc-tile big t' + it._t + '"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><use href="#ci-' + esc(it.ic) + '"/></svg></span>' +
      '<div><p class="ip-crumb"><a href="' + BASE + '" data-go="">Catalog</a>' + (c ? ' / <a href="' + BASE + "?cat=" + encodeURIComponent(c.id) + '" data-go="' + esc(c.id) + '">' + esc(c.name) + "</a>" : "") + "</p>" +
      '<h2 id="iTitle">' + esc(it.n) + "</h2>" + (badges ? '<p class="ip-badges">' + badges + "</p>" : "") + "</div></div>" +
      '<table class="ip-specs"><tbody>' + rows.map(function (r) { return '<tr><th scope="row">' + esc(r[0]) + "</th><td>" + r[1] + "</td></tr>"; }).join("") + "</tbody></table>" +
      (it.a ? '<p class="cc-ab">Federal buyers: the AbilityOne Procurement List may cover this item type. We check it before quoting.</p>' : "") +
      '<div class="ip-buy"><label class="sr" for="ip-qty">Quantity</label><input class="cc-qty" id="ip-qty" type="number" min="1" max="99999" value="1" inputmode="numeric">' +
      '<button class="btn blue" type="button" id="ipAdd">Add to quote list</button><button class="btn" type="button" id="ipReq">Request a quote &rarr;</button></div>' +
      '<p class="ip-note">No price is listed. Every quote is firm, line by line, and names the manufacturer and country of origin. A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest.</p>';
    if (rel.length) h += '<h3 class="ip-reh">Other items of this type</h3><ul class="ip-rel">' + rel.map(function (r) { return '<li><a href="' + itemHref(r.i) + '">' + esc(r.n) + "</a></li>"; }).join("") + "</ul>";
    return h;
  }
  function openItem(it) {
    if (ipItem === it && !ip.hidden) return;
    if (ip.hidden) ipFocus = document.activeElement;
    ipItem = it;
    ibody.innerHTML = detailHtml(it); ibody.scrollTop = 0;
    ip.hidden = false; iscrim.hidden = false; document.body.classList.add("qopen");
    document.title = it.n + " | " + baseTitle.split(" | ").pop();
    iclose.focus();
  }
  function closeItem(noFocus) {
    if (ip.hidden) return;
    ip.hidden = true; iscrim.hidden = true; document.body.classList.remove("qopen"); ipItem = null;
    document.title = baseTitle;
    try { if (/^#item=/.test(location.hash)) history.replaceState(null, "", location.pathname + location.search); } catch (e) { /* file:// */ }
    if (!noFocus) (ipFocus && document.contains(ipFocus) ? ipFocus : els.q).focus();
  }
  function showItemById(id) {
    var it = findItem(id);
    if (it) { openItem(it); return; }
    if (partial()) loadRest(function () { var it2 = findItem(id); if (it2) openItem(it2); else closeItem(true); });
    else closeItem(true);
  }
  iclose.addEventListener("click", function () { closeItem(); });
  iscrim.addEventListener("click", function () { closeItem(); });
  ibody.addEventListener("click", function (ev) {
    var go = ev.target.closest("[data-go]");
    if (go) {
      ev.preventDefault(); closeItem(true);
      setState({ cat: go.getAttribute("data-go"), sub: go.getAttribute("data-sub") || "", q: "" });
      window.scrollTo(0, 0); return;
    }
    if (!ipItem) return;
    var qty = clampQty($("ip-qty").value);
    if (ev.target.closest("#ipAdd")) {
      addLine({ id: ipItem.i, n: ipItem.n, p: ipItem.p, q: qty });
      var b = $("ipAdd"); b.textContent = "Added"; b.classList.add("done");
      setTimeout(function () { b.textContent = "Add to quote list"; b.classList.remove("done"); }, 1400);
      say(qty + " added: " + ipItem.n + ". " + lines.length + (lines.length === 1 ? " line" : " lines") + " in your quote list.");
    } else if (ev.target.closest("#ipReq")) {
      addLine({ id: ipItem.i, n: ipItem.n, p: ipItem.p, q: qty });
      closeItem(true); openPanel();
    }
  });
  window.SIGCAT = { search: function (q) { els.q.value = q; setState({ q: q.trim().slice(0, 120) }); }, open: showItemById };

  var wantItem = "";
  /* ---------- deep links: ?q= ?cat= ?sub= ?item= ---------- */
  (function () {
    var qs = {};
    (location.search || "").replace(/^\?/, "").split("&").forEach(function (kv) {
      var a = kv.split("="); if (a[0]) { try { qs[a[0]] = decodeURIComponent((a[1] || "").replace(/\+/g, " ")); } catch (e) { /* ignore a bad escape */ } }
    });
    if (qs.cat && catById[qs.cat]) {
      state.cat = qs.cat;
      if (qs.sub && subById[qs.cat + "/" + qs.sub]) state.sub = qs.sub;
    }
    if (qs.q) { state.q = qs.q.trim().slice(0, 120); els.q.value = state.q; }
    if (qs.item && !/^#item=/.test(location.hash)) wantItem = qs.item;
  })();

  var wantList = location.hash === "#list";   /* read before renderAll() rewrites the URL */
  renderQuote();
  renderAll();
  if (restState === "pending" && location.protocol !== "file:") {   /* fetch the rest quietly once the page is idle */
    var prefetch = function () {
      loadRest(function () {
        if (!isDefault()) return;   /* a search or filter already redrew everything when the rest arrived */
        renderChips();
        matches = filtered();
        var n = matches.length, show = Math.min(state.shown, n);   /* update the count and the Show more button without redrawing the cards (a typed quantity must survive) */
        if (restState === "failed") els.count.textContent = "Showing " + shown(n) + " of " + shown(D.total) + " items. Part of the catalog could not load: call or email your list and we will quote it.";
        els.more.hidden = show >= n;
        if (show < n) els.more.textContent = "Show " + Math.min(PAGE, n - show) + " more (" + (n - show) + " left)";
      });
    };
    if (window.requestIdleCallback) requestIdleCallback(prefetch, { timeout: 2500 }); else setTimeout(prefetch, 1200);
  }
  /* the family header's quote-list pill links here as catalog.html#list */
  var openFromHash = function () {
    var m = /^#item=(.+)$/.exec(location.hash);
    if (m) { var id = ""; try { id = decodeURIComponent(m[1]); } catch (e) { id = m[1]; } showItemById(id); return; }
    if (!ip.hidden) closeItem(true);
    if ((wantList || location.hash === "#list") && panel.hidden) { wantList = false; openPanel(); }
  };
  window.addEventListener("hashchange", openFromHash);
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest("[data-qpill], .mbar a[href$='#list']"); if (!a) return;
    ev.preventDefault(); if (!ip.hidden) closeItem(true); if (panel.hidden) openPanel();
  });
  if (wantItem) showItemById(wantItem); else openFromHash();
})();

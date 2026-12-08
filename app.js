(function () {
  var C = window.SIGNALITIC || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var set = function (key, fn) { $$('[data-f="' + key + '"]').forEach(fn); };

  /* ---- company facts ---- */
  var pay = C.acceptsCards ? "GPC / card, EFT, Net 30" : "EFT, Net 30";
  set("uei", function (e) { e.textContent = C.uei || "Pending"; });
  set("cage", function (e) { e.textContent = C.cage || "Pending"; });
  set("ueiField", function (e) { if (C.uei) e.textContent = C.uei; });
  set("cageField", function (e) { if (C.cage) e.textContent = C.cage; });
  set("samShort", function (e) { e.textContent = C.samActive ? "Active" : "Registration in process"; });
  set("samLong", function (e) { e.textContent = C.samActive ? "Active registration in SAM.gov." : "SAM.gov registration in process."; });
  set("stamp", function (e) {
    if (C.samActive) { e.classList.add("ok"); e.innerHTML = "SAM.gov<small>active registration</small>"; }
  });
  set("payment", function (e) { e.textContent = pay; });
  set("paymentLong", function (e) {
    e.textContent = C.acceptsCards ? "Government Purchase Card accepted. EFT, Net 30." : "EFT, Net 30.";
  });
  set("pscCount", function (e) { e.textContent = (C.psc || []).length; });
  set("naicsCount", function (e) { e.textContent = (C.naics || []).length; });
  set("location", function (e) { e.textContent = C.location || ""; });
  set("emailLink", function (e) { e.textContent = C.email; e.href = "mailto:" + C.email; });
  if (C.phone) {
    set("phoneBlock", function (e) { e.hidden = false; });
    set("phoneLink", function (e) { e.textContent = C.phone; e.href = "tel:" + C.phone.replace(/[^0-9+]/g, ""); });
  }
  var yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();

  /* ---- ticker ---- */
  var tk = $("#ticker");
  if (tk) {
    var words = ["Toilet tissue", "Paper towels", "Trash liners", "Disinfectant", "Copy paper", "Toner", "Nitrile gloves",
      "AA batteries", "LED lamps", "Corrugated boxes", "Safety glasses", "First aid kits", "Hand soap", "Mop heads",
      "Hand tools", "Disposable cutlery", "Working-dog food", "Degreaser", "Binders", "Stretch wrap"];
    var html = words.map(function (w) { return "<span>" + esc(w) + "</span>"; }).join("");
    tk.innerHTML = html + html;
  }

  /* ---- schedule of supplies ---- */
  var sch = $("#schedule");
  if (sch) {
    sch.innerHTML = (C.lines || []).map(function (l, i) {
      var clin = ("000" + (i + 1)).slice(-4);
      return "<tr><td class='clin'>" + clin + "</td><td class='name'>" + esc(l.name) + "</td><td class='items'>" + esc(l.items) +
        "</td><td class='codes'>" + l.psc.map(function (p) { return "<span class='chip'>" + esc(p) + "</span>"; }).join("") + "</td></tr>";
    }).join("");
  }

  /* ---- codes with filter ---- */
  var list = $("#codesList"), empty = $("#codesEmpty"), filter = $("#codeFilter"), tab = "psc";
  function draw() {
    if (!list) return;
    var q = (filter.value || "").trim().toLowerCase();
    var rows = (C[tab] || []).filter(function (r) { return !q || (r[0] + " " + r[1]).toLowerCase().indexOf(q) > -1; });
    list.innerHTML = rows.map(function (r) {
      var prim = tab === "naics" && r[0] === C.primaryNaics;
      return "<li" + (prim ? " class='primary'" : "") + "><b>" + esc(r[0]) + "</b><span>" + esc(r[1]) + "</span></li>";
    }).join("");
    list.style.display = rows.length ? "" : "none";
    empty.style.display = rows.length ? "none" : "block";
  }
  if (list) {
    $$(".tab").forEach(function (b) {
      b.addEventListener("click", function () {
        tab = b.getAttribute("data-tab");
        $$(".tab").forEach(function (x) { x.setAttribute("aria-selected", x === b ? "true" : "false"); });
        draw();
      });
    });
    filter.addEventListener("input", draw);
    draw();
  }

  /* ---- RFQ form -> email ---- */
  var form = $("#rfqForm");
  if (form) {
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var v = function (n) { return (form.elements[n].value || "").trim(); };
      var subject = "RFQ" + (v("sol") ? " " + v("sol") : "") + (v("agency") ? " - " + v("agency") : "");
      var body = [
        "Solicitation / RFQ number: " + v("sol"),
        "Agency and office: " + v("agency"),
        "Quote due / need-by date: " + v("due"),
        "Deliver-to ZIP: " + v("zip"),
        "",
        "Items, part numbers and quantities:",
        v("items"),
        "",
        "Requested by: " + v("name"),
        "Reply to: " + v("email")
      ].join("\n");
      window.location.href = "mailto:" + C.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
  }

  /* ---- capability statement lists ---- */
  set("csNaics", function (e) {
    e.innerHTML = (C.naics || []).map(function (r) {
      return r[0] === C.primaryNaics ? "<b>" + r[0] + "*</b>" : r[0];
    }).join(" &middot; ");
  });
  set("csPsc", function (e) { e.innerHTML = (C.psc || []).map(function (r) { return r[0]; }).join(" &middot; "); });
  set("csLines", function (e) {
    e.innerHTML = (C.lines || []).map(function (l) { return "<li><b>" + esc(l.name) + ".</b> " + esc(l.items) + "</li>"; }).join("");
  });

  /* ---- reveal on scroll ---- */
  var rv = $$(".rv");
  if (!("IntersectionObserver" in window)) { rv.forEach(function (e) { e.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
  }, { threshold: 0.12 });
  rv.forEach(function (e) { io.observe(e); });
})();

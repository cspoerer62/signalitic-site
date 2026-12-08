(function () {
  var C = window.SIGNALITIC || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var set = function (key, fn) { $$('[data-f="' + key + '"]').forEach(fn); };

  /* ---- company facts ---- */
  var active = !!C.samActive, cards = !!C.acceptsCards;
  var pay = cards ? "GPC / card, EFT, Net 30" : "EFT, Net 30";
  var submitted = C.samSubmitted ? " " + C.samSubmitted : "";
  set("uei", function (e) { e.textContent = C.uei || "Pending"; });
  set("cage", function (e) { e.textContent = C.cage || "Pending"; });
  set("ueiField", function (e) { if (C.uei) e.textContent = C.uei; });
  set("cageField", function (e) { if (C.cage) e.textContent = C.cage; });
  set("primaryNaics", function (e) { if (C.primaryNaics) e.textContent = C.primaryNaics; });
  set("samShort", function (e) { e.textContent = active ? "Active" : "Submitted" + submitted; });
  set("stamp", function (e) {
    if (active) { e.classList.add("ok"); e.innerHTML = "Active<small>SAM.gov registration</small>"; }
    else { e.innerHTML = "Submitted<small>SAM.gov registration</small>"; }
  });
  set("samTerm", function (e) {
    e.innerHTML = active
      ? "<strong>Active registration in SAM.gov.</strong> UEI " + esc(C.uei || "") + (C.cage ? ", CAGE " + esc(C.cage) : "") +
        ". Representations and certifications are maintained in SAM.gov."
      : "<strong>SAM.gov registration submitted" + esc(submitted) + ", activation pending.</strong> UEI " + esc(C.uei || "pending") +
        " is assigned. The CAGE code is posted here the day it is issued. Representations and certifications were completed with the registration.";
  });
  set("codesTitle", function (e) { e.textContent = active ? "Codes on file in SAM.gov" : "Codes in our SAM.gov registration"; });
  set("codesLede", function (e) {
    e.textContent = active
      ? "Type a code or a keyword to check that we are registered for your requirement before you send the solicitation."
      : "Entered with our registration, which is submitted and pending activation. Type a code or a keyword to see whether your requirement fits.";
  });
  set("buyLede", function (e) {
    e.textContent = "Built for micro-purchases and simplified acquisitions: " + (cards ? "Government Purchase Card buys, " : "") +
      "RFQs and combined synopsis/solicitations for commercial items.";
  });
  set("awardStep", function (e) {
    e.textContent = cards
      ? "Purchase order or Government Purchase Card. Items ship FOB Destination with tracking to your point of contact."
      : "Purchase order. Items ship FOB Destination with tracking to your point of contact. Card payment is not available yet.";
  });
  set("csWho", function (e) {
    e.textContent = "micro-purchases" + (cards ? ", Government Purchase Card orders" : "") + " and simplified acquisitions";
  });
  set("payment", function (e) { e.textContent = pay; });
  set("paymentLong", function (e) {
    e.textContent = cards ? "Government Purchase Card accepted. EFT, Net 30." : "EFT, Net 30.";
  });
  set("location", function (e) { e.textContent = C.location || ""; });
  set("updated", function (e) { if (C.updated) e.textContent = C.updated; });
  set("emailLink", function (e) { e.textContent = C.email; e.href = "mailto:" + C.email; });
  if (C.owner) {
    set("ownerLine", function (e) { e.hidden = false; e.textContent = " Point of contact: " + C.owner + "."; });
    set("ownerBlock", function (e) { e.hidden = false; });
    set("ownerName", function (e) { e.textContent = C.owner; });
  }
  if (C.phone) {
    set("phoneBlock", function (e) { e.hidden = false; });
    set("phoneLink", function (e) { e.textContent = C.phone; e.href = "tel:" + C.phone.replace(/[^0-9+]/g, ""); });
  }
  var yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();

  /* ---- mobile menu ---- */
  var head = $("#head"), menuBtn = $("#menuBtn");
  if (head && menuBtn) {
    var openMenu = function (on) {
      head.classList.toggle("open", on);
      menuBtn.setAttribute("aria-expanded", on ? "true" : "false");
      menuBtn.textContent = on ? "Close" : "Menu";
    };
    menuBtn.addEventListener("click", function () { openMenu(!head.classList.contains("open")); });
    $$("#mainnav a").forEach(function (a) { a.addEventListener("click", function () { openMenu(false); }); });
    document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") openMenu(false); });
  }

  /* ---- ticker ---- */
  var tk = $("#ticker");
  if (tk) {
    var words = ["Toilet tissue", "Paper towels", "Trash liners", "Disinfectant", "Copy paper", "Toner", "Nitrile gloves",
      "AA batteries", "LED lamps", "Corrugated boxes", "Safety glasses", "Hand soap", "Mop heads",
      "Hand tools", "Degreaser", "Binders", "Stretch wrap", "Hearing protection", "Packing tape", "Floor cleaner"];
    var html = words.map(function (w) { return "<span>" + esc(w) + "</span>"; }).join("");
    tk.innerHTML = html + html;
  }

  /* ---- product lines ---- */
  var sch = $("#schedule");
  if (sch) {
    sch.innerHTML = (C.lines || []).map(function (l, i) {
      var no = ("0" + (i + 1)).slice(-2);
      return "<tr><td class='clin'>" + no + "</td><td class='name'>" + esc(l.name) +
        (l.onRequest ? "<span class='req'>On request</span>" : "") + "</td><td class='items'>" + esc(l.items) +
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
    var tabs = $$(".tab");
    var pick = function (b, focus) {
      tab = b.getAttribute("data-tab");
      tabs.forEach(function (x) {
        x.setAttribute("aria-selected", x === b ? "true" : "false");
        x.tabIndex = x === b ? 0 : -1;
      });
      list.setAttribute("aria-labelledby", b.id);
      if (focus) b.focus();
      draw();
    };
    tabs.forEach(function (b, i) {
      b.addEventListener("click", function () { pick(b); });
      b.addEventListener("keydown", function (ev) {
        if (ev.key === "ArrowRight" || ev.key === "ArrowLeft") {
          ev.preventDefault();
          pick(tabs[(i + (ev.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length], true);
        }
      });
    });
    filter.addEventListener("input", draw);
    draw();
  }

  /* ---- RFQ form -> email, with a copy fallback ---- */
  var form = $("#rfqForm");
  if (form) {
    var msg = $("#rfqMsg"), fb = $("#rfqFallback"), txt = $("#rfqText"), copy = $("#rfqCopy");
    var say = function (t, bad) { msg.textContent = t; msg.classList.toggle("err", !!bad); };
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var v = function (n) { return (form.elements[n].value || "").trim(); };
      if (!v("sol") && !v("items")) { say("Add a solicitation number or the items you need, so we know what to quote.", true); form.elements.sol.focus(); return; }
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v("email"))) { say("Add your email address so the quote has somewhere to go.", true); form.elements.email.focus(); return; }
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
      txt.value = "To: " + C.email + "\nSubject: " + subject + "\n\n" + body;
      fb.hidden = false;
      say("Opening your email program. If nothing opens, use the copy box below.");
      window.location.href = "mailto:" + C.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
    if (copy) {
      copy.addEventListener("click", function () {
        var done = function () { copy.textContent = "Copied"; setTimeout(function () { copy.textContent = "Copy RFQ text"; }, 2200); };
        txt.focus(); txt.select();
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt.value).then(done, function () { try { document.execCommand("copy"); done(); } catch (e) {} });
        } else { try { document.execCommand("copy"); done(); } catch (e) {} }
      });
    }
  }

  /* ---- capability statement lists ---- */
  var nameOf = function (code) {
    var hit = (C.naics || []).filter(function (r) { return r[0] === code; })[0];
    return hit ? hit[1] : "";
  };
  set("csNaics", function (e) {
    var pickList = C.csNaics && C.csNaics.length ? C.csNaics : (C.naics || []).map(function (r) { return r[0]; });
    e.innerHTML = pickList.map(function (code) {
      var label = esc(nameOf(code).replace(/ Merchant Wholesalers.*$/, ""));
      return "<div>" + (code === C.primaryNaics ? "<b>" + esc(code) + "*</b>" : "<i>" + esc(code) + "</i>") + " " + label + "</div>";
    }).join("");
  });
  set("csPsc", function (e) { e.innerHTML = (C.psc || []).map(function (r) { return esc(r[0]); }).join(" &middot; "); });
  set("csLines", function (e) {
    e.innerHTML = (C.lines || []).filter(function (l) { return !l.onRequest; })
      .map(function (l) { return "<li><b>" + esc(l.name) + ".</b> " + esc(l.items) + "</li>"; }).join("");
  });
  set("csOnRequest", function (e) {
    var names = (C.lines || []).filter(function (l) { return l.onRequest; }).map(function (l) { return l.name; });
    if (!names.length) { e.hidden = true; return; }
    e.innerHTML = "<b>Quoted on request:</b> " + esc(names.join(", ")) + ".";
  });

  /* ---- reveal on scroll ---- */
  var rv = $$(".rv");
  if (!("IntersectionObserver" in window)) { rv.forEach(function (e) { e.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
  }, { threshold: 0.06 });
  rv.forEach(function (e) { io.observe(e); });
})();

(function () {
  var C = window.SIGNALITIC || {};
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };
  var set = function (key, fn) { $$('[data-f="' + key + '"]').forEach(fn); };

  /* ---- company facts ---- */
  var active = !!C.samActive, cards = !!C.acceptsCards;
  var pay = cards ? "GPC / card, EFT on your standard payment terms" : "EFT on your standard payment terms";
  var submitted = C.samSubmitted ? " " + C.samSubmitted : "";
  set("uei", function (e) { e.textContent = C.uei || "Pending"; });
  set("cage", function (e) { e.textContent = C.cage || "Pending"; });
  set("ueiField", function (e) { if (C.uei) e.textContent = C.uei; });
  set("cageField", function (e) { if (C.cage) e.textContent = C.cage; });
  set("primaryNaics", function (e) { if (C.primaryNaics) e.textContent = C.primaryNaics; });
  set("samShort", function (e) { e.textContent = active ? "Active" : "Submitted" + submitted; });
  set("samShort", function (e) { if (e.classList.contains("pill")) { e.classList.toggle("ok", active); e.classList.toggle("wait", !active); } });
  set("city", function (e) { if (C.city) e.textContent = C.city; });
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
      ? "Purchase order or Government Purchase Card. Items ship FOB destination. Tracking when the carrier issues it."
      : "Purchase order. Items ship FOB destination. Tracking when the carrier issues it. Card payment is not available yet.";
  });
  set("csWho", function (e) {
    e.textContent = "micro-purchases" + (cards ? ", Government Purchase Card orders" : "") + " and simplified acquisitions";
  });
  set("payment", function (e) { e.textContent = pay; });
  set("paymentLong", function (e) {
    e.textContent = cards ? "Government Purchase Card accepted. EFT on your standard payment terms." : "EFT on your standard payment terms.";
  });
  set("location", function (e) { e.textContent = C.location || ""; });
  set("updated", function (e) { if (C.updated) e.textContent = C.updated; });
  set("emailLink", function (e) { e.textContent = C.email; e.href = "mailto:" + C.email; });
  if (C.owner) {
    var ownerFull = C.owner + (C.ownerRole ? ", " + C.ownerRole : "");
    set("ownerLine", function (e) { e.hidden = false; e.textContent = " Point of contact: " + ownerFull + "."; });
    set("ownerBlock", function (e) { e.hidden = false; });
    set("ownerName", function (e) { e.textContent = ownerFull; });
  }
  if (C.phone) set("noPhone", function (e) { e.parentNode.removeChild(e); });
  if (C.phone) {
    set("phoneBlock", function (e) { e.hidden = false; });
    set("phoneLink", function (e) { e.textContent = C.phone; e.href = "tel:" + C.phone.replace(/[^0-9+]/g, ""); });
  }
  set("phoneCall", function (e) { if (C.phone) { e.hidden = false; e.textContent = "Call " + C.phone; e.href = "tel:" + C.phone.replace(/[^0-9+]/g, ""); } });
  set("factStrip", function (e) {
    var mon = (C.samSubmitted || "").replace(/^([A-Za-z]{3})[a-z]*/, "$1");
    e.textContent = ["UEI " + (C.uei || "pending"),
      "SAM.gov " + (active ? "active" : "pending"),
      "CAGE " + (C.cage || "pending"),
      "Small business (self-assessed)",
      "Mahomet, IL"].join(" \u00b7 ");
  });
  set("cardOnly", function (e) { if (!cards) e.parentNode.removeChild(e); });
  set("faqSet", function (e) {
    e.textContent = "Yes, as a small business. We are a self-assessed small business. " + (active
      ? "The registration is active."
      : "The registration was submitted" + submitted + " and activation is pending, so we answer RFQs now and respond to solicitations that require an active registration as soon as it activates.");
  });
  set("faqCards", function (e) {
    e.textContent = cards
      ? "Yes. Buys under the $15,000 micro-purchase threshold can go on a Government Purchase Card with no solicitation. Send part numbers and ship-to, get a straight answer in one business day, and pay by card on a secure invoice."
      : "Not yet. We accept purchase orders and EFT on your standard payment terms. Card payment is not available yet.";
  });
  set("faqShopCards", function (e) {
    e.textContent = cards
      ? "Yes, up to your card's limit. Send the items and ship-to, we give a straight answer in one business day, and you pay on a secure online invoice. Larger orders go by purchase order."
      : "Not yet. We accept purchase orders and EFT on your standard payment terms. Card payment is not available yet.";
  });
  set("facPay", function (e) {
    e.textContent = cards ? "One invoice per month, EFT on your standard payment terms. Purchase card also accepted." : "One invoice per month, EFT on your standard payment terms.";
  });
  set("facCard", function (e) {
    if (cards) e.innerHTML = "<strong>Purchase card:</strong> pay by purchase card up to your card's limit.";
    else e.parentNode.removeChild(e);
  });
  var yr = $("#yr"); if (yr) yr.textContent = new Date().getFullYear();


  /* ---- inline icons (24x24, stroke) ---- */
  var ICONS = {
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    tag: '<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.4"/>',
    check: '<path d="M4 12l5 5L20 6"/>',
    equal: '<path d="M5 9h14M5 15h14"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    truck: '<path d="M2 6h12v10H2zM14 9h4l4 4v3h-8"/><circle cx="6" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>',
    receipt: '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6"/>',
    bucket: '<path d="M5 8h14l-2 12H7z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/>',
    drop: '<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>',
    clip: '<path d="M9 4h6v3H9zM7 5H5v16h14V5h-2M8 12h8M8 16h5"/>',
    box: '<path d="M3 7.5L12 3l9 4.5v9L12 21l-9-4.5zM3 7.5l9 4.5 9-4.5M12 12v9"/>',
    shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>',
    cross: '<path d="M9 3h6v6h6v6h-6v6H9v-6H3V9h6z"/>',
    battery: '<rect x="2" y="8" width="18" height="8" rx="2"/><path d="M22 11v2M6 11v2M10 11v2"/>',
    wrench: '<path d="M14.7 6.3a4 4 0 0 1 5 5l-9.5 9.5a2.1 2.1 0 0 1-3-3z"/><path d="M14.7 6.3l3 3"/>',
    cup: '<path d="M5 8h12v6a5 5 0 0 1-5 5h-2a5 5 0 0 1-5-5z"/><path d="M17 10h2a2 2 0 0 1 0 4h-2M8 3v2M12 3v2"/>',
    paw: '<circle cx="6" cy="10" r="1.6"/><circle cx="10" cy="6" r="1.6"/><circle cx="14" cy="6" r="1.6"/><circle cx="18" cy="10" r="1.6"/><path d="M12 12c-3 0-5 3-5 5a2 2 0 0 0 2.5 2c1-.4 1.7-.6 2.5-.6s1.5.2 2.5.6A2 2 0 0 0 17 17c0-2-2-5-5-5z"/>',
    card: '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20M6 15h4"/>',
    users: '<circle cx="9" cy="8" r="3"/><path d="M3 20a6 6 0 0 1 12 0"/><circle cx="17" cy="9" r="2.5"/><path d="M16 14a5 5 0 0 1 6 5"/>',
    building: '<path d="M4 21V8l8-5 8 5v13M9 21v-6h6v6M4 21h16M8 11h2M14 11h2"/>',
    mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
    send: '<path d="M3 11l18-8-8 18-2-8z"/>',
    help: '<circle cx="12" cy="12" r="9"/><path d="M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.7.4-1 .9-1 1.7M12 17v.1"/>',
    paper: '<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9 12h7M9 16h7"/>',
    list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.1M3 12h.1M3 18h.1"/>',
    cleaner: '<path d="M7 11h10v10H7z"/><path d="M9 11V7h6v4M15 7l4-2v3l-4 1"/>',
    pallet: '<path d="M3 8h18v6H3zM3 14v3h18v-3M7 8v6M12 8v6M17 8v6"/>',
    repeat: '<path d="M17 3l3 3-3 3M4 11V9a3 3 0 0 1 3-3h13M7 21l-3-3 3-3M20 13v2a3 3 0 0 1-3 3H4"/>'
  };
  var svgOf = function (k) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + (ICONS[k] || "") + "</svg>";
  };
  $$("[data-ic]").forEach(function (e) { e.innerHTML = svgOf(e.getAttribute("data-ic")); });

  /* ---- shop product-line cards ---- */
  var shopLines = $("#shopLines");
  if (shopLines) {
    var pre = shopLines.getAttribute("data-prefix") || "";
    shopLines.innerHTML = (C.lines || []).map(function (l, i) {
      return '<a class="lc ' + (i % 2 ? "b" : "r") + '" href="' + pre + esc(l.page) + '"><span class="tile">' + svgOf(l.icon) + "</span><b>" + esc(l.name) + "</b><span>" +
        esc(l.items.split(", ").slice(0, 5).join(", ")) + "</span></a>";
    }).join("");
  }
  $$("[data-line]").forEach(function (e) {
    var l = (C.lines || [])[+e.getAttribute("data-line")];
    if (!l) return;
    var nm = function (list, c) { var h = (list || []).filter(function (r) { return r[0] === c; })[0]; return h ? h[1] : ""; };
    e.innerHTML = "<div><h3>PSC codes</h3><ul>" + l.psc.map(function (c) { return "<li><b>" + esc(c) + "</b> " + esc(nm(C.psc, c)) + "</li>"; }).join("") +
      "</ul></div><div><h3>NAICS codes</h3><ul>" + (l.naics || []).map(function (c) { return "<li><b>" + esc(c) + "</b> " + esc(nm(C.naics, c)) + "</li>"; }).join("") + "</ul></div>";
  });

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
        (l.onRequest ? "<span class='req'>Sourced per order</span>" : "") + "</td><td class='items'>" + esc(l.items) +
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

  /* ---- shared RFQ fallback (every RFQ form and the catalog quote list on every site): a mailto fails silently for webmail users,
         so next to the send button we add Copy request text, Open in Gmail, Open in Outlook and a call-or-email line ---- */
  var SigRfq = window.SigRfq = (function () {
    var TO = C.email || "sales@signalitic.net", PH = C.phone || "217-841-3419", enc = encodeURIComponent;
    var gmail = function (m) { return "https://mail.google.com/mail/?view=cm&fs=1&to=" + enc(TO) + "&su=" + enc(m.subject) + "&body=" + enc(m.body); };
    var outlook = function (m) { return "https://outlook.office.com/mail/deeplink/compose?to=" + enc(TO) + "&subject=" + enc(m.subject) + "&body=" + enc(m.body); };
    var text = function (m) { return "To: " + TO + "\nSubject: " + m.subject + "\n\n" + m.body; };
    var copy = function (t, btn) {
      var label = btn.textContent;
      var ok = function () { btn.textContent = "Copied"; setTimeout(function () { btn.textContent = label; }, 2200); };
      var old = function () {
        var ta = document.createElement("textarea"); ta.value = t; ta.setAttribute("readonly", ""); ta.style.cssText = "position:fixed;left:-9999px;top:0";
        document.body.appendChild(ta); ta.select();
        try { if (document.execCommand("copy")) ok(); } catch (e) { /* the text is also in the copy box */ }
        document.body.removeChild(ta);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, old); else old();
    };
    /* after = the element to put the row after; getMsg() returns {subject, body}, or null (after showing its own message) when the form is not ready */
    var mount = function (after, getMsg) {
      if (!after || !after.parentNode || after.parentNode.querySelector(".rfq-alt")) return;
      var box = document.createElement("div");
      box.className = "rfq-alt";
      box.innerHTML = '<div class="rfq-alt-row"><span class="rfq-alt-lbl">No email program?</span>' +
        '<button class="btn line sm" type="button" data-rfq="copy">Copy request text</button>' +
        '<a class="btn line sm" data-rfq="gmail" target="_blank" rel="noopener" href="https://mail.google.com/mail/?view=cm&fs=1&to=' + enc(TO) + '">Open in Gmail</a>' +
        '<a class="btn line sm" data-rfq="outlook" target="_blank" rel="noopener" href="https://outlook.office.com/mail/deeplink/compose?to=' + enc(TO) + '">Open in Outlook</a></div>' +
        '<p class="rfq-alt-line">Or call <a href="tel:' + PH.replace(/[^0-9+]/g, "") + '">' + esc(PH) + '</a> or email <a href="mailto:' + esc(TO) + '">' + esc(TO) + '</a></p>';
      after.parentNode.insertBefore(box, after.nextSibling);
      box.addEventListener("click", function (ev) {
        var t = ev.target.closest("[data-rfq]"); if (!t) return;
        var m = getMsg();
        if (!m) { ev.preventDefault(); return; }
        var kind = t.getAttribute("data-rfq");
        if (kind === "copy") copy(text(m), t);
        else t.href = kind === "gmail" ? gmail(m) : outlook(m);
      });
    };
    return { mount: mount, text: text, gmail: gmail, outlook: outlook, copy: copy };
  })();

  /* ---- RFQ form: POST to C.formEndpoint when set; otherwise a pre-filled email with a copy box ---- */
  var form = $("#rfqForm");
  if (form) {
    var msg = $("#rfqMsg"), fb = $("#rfqFallback"), txt = $("#rfqText"), copy = $("#rfqCopy"), done = $("#rfqDone");
    var say = function (t, bad) { msg.textContent = t; msg.classList.toggle("err", !!bad); };
    var qs = {};
    (window.location.search || "").replace(/^\?/, "").split("&").forEach(function (kv) {
      var a = kv.split("="); if (a[0]) { try { qs[a[0]] = decodeURIComponent((a[1] || "").replace(/\+/g, " ")); } catch (e) {} }
    });
    if (qs.item && form.elements.items && !form.elements.items.value) form.elements.items.value = qs.item + ": ";
    if (qs.who && form.elements.who) form.elements.who.value = qs.who;
    $$("[data-who]").forEach(function (a) {
      a.addEventListener("click", function () { if (form.elements.who) { form.elements.who.value = a.getAttribute("data-who"); var md = form.querySelector("details.more"); if (md) md.open = true; } });
    });
    var sendBtn = form.querySelector("button[type=submit]");
    if (sendBtn && !C.formEndpoint) {
      sendBtn.setAttribute("data-mode", "email");
      say("Opens your email program with the request filled in. Nothing is sent until you press Send there.");
    }
    var refNo = function () {
      var d = new Date(), p = function (n) { return ("0" + n).slice(-2); };
      return "SIG-" + String(d.getFullYear()).slice(-2) + p(d.getMonth() + 1) + p(d.getDate()) + "-" + Math.random().toString(36).slice(2, 6).toUpperCase();
    };
    var v = function (n) { var el = form.elements[n]; if (!el) return ""; return el.type === "checkbox" ? (el.checked ? "Yes" : "No") : (el.value || "").trim(); };
    /* only the item list (or a solicitation number) is required; the buyer's email is optional */
    var compose = function () {
      if (!v("sol") && !v("items")) { var useSol = form.elements.sol && form.elements.sol.offsetParent && !form.querySelector("#q-from-list"); say(useSol ? "Add a solicitation number or the items you need, so we know what to quote." : "Add the items you need, so we know what to quote.", true); (useSol ? form.elements.sol : form.elements.items).focus(); return null; }
      var ref = refNo();
      var subject = "RFQ " + ref + (v("sol") ? " " + v("sol") : "") + (v("agency") ? " - " + v("agency") : "");
      var rows = [
        ["Reference", ref],
        ["Solicitation / RFQ number", v("sol")],
        ["Agency and office", v("agency")],
        ["Quote due / need-by date", v("due")],
        ["Deliver-to ZIP", v("zip")],
        ["I am a", v("who")],
        ["Funding", v("fund")],
        ["Brand name or equal acceptable", v("orEqual")],
        ["Items, part numbers and quantities", "\n" + v("items")],
        ["Requested by", v("name")],
        ["Reply to", v("email") || "(the address this email is sent from)"],
        ["Phone", v("phone")]
      ];
      return { ref: ref, subject: subject, rows: rows, body: rows.map(function (r) { return r[0] + ": " + r[1]; }).join("\n") };
    };
    var PHN = C.phone || "217-841-3419";
    var sending = false;
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      if (sending) return;
      var m = compose(); if (!m) return;
      var ref = m.ref, subject = m.subject, rows = m.rows, body = m.body;
      /* The "Received" panel is shown ONLY by showDone(), and showDone() is called ONLY after the relay answered with a confirmed success. */
      var showDone = function (how) {
        var r = $("#rfqRef"); if (r) r.textContent = ref;
        var h = $("#rfqHow"); if (h) h.textContent = how;
        if (fb) fb.hidden = true;
        form.hidden = true; if (done) { done.hidden = false; done.focus(); }
      };
      /* Fallback: the request has NOT been sent. Make sure the success panel is hidden and the form is visible. */
      var toEmail = function (why) {
        if (done) done.hidden = true;
        form.hidden = false;
        txt.value = "To: " + C.email + "\nSubject: " + subject + "\n\n" + body;
        fb.hidden = false;
        say("We could not confirm that your request reached us. Please send it from your own email: press Send in the email window that opens, or use Copy request text, Open in Gmail or Open in Outlook below. Or call " + PHN + " and give us reference " + ref + ".", true);
        try { var mEl = fb.closest(".send") || fb; mEl.scrollIntoView({ block: "center" }); } catch (e) {}
        window.location.href = "mailto:" + C.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      };
      /* honeypot: bots fill it, and so can a browser autofill. Never claim success; send nobody a fake receipt. */
      if (v("sig_hp_x7")) { toEmail("We could not send this form automatically."); return; }
      if (C.formEndpoint && window.fetch) {
        var data = {}; rows.forEach(function (r) { data[r[0]] = String(r[1]).trim(); }); data._subject = subject; data._replyto = v("email"); data._template = "table"; data._captcha = "false"; if (v("email")) { data.email = v("email"); data._autoresponse = "Thank you. Signalitic Inc received your request (reference " + ref + "). A straight answer in one business day: a written price on each line we can beat, and a plain no on the rest. Questions: call 217-841-3419 or reply to this email."; }
        sending = true; sendBtn.disabled = true; say("Sending... this can take up to a minute. Please keep this page open.");
        var settled = false;
        var fail = function (why) { if (settled) { if (timedOut) { sending = false; sendBtn.disabled = false; } return; } settled = true; sending = false; sendBtn.disabled = false; toEmail(why); };
        var timedOut = false;
        var ok = function () { if (settled && !timedOut) return; var late = timedOut; settled = true; sending = false; sendBtn.disabled = false; if (fb) fb.hidden = true; showDone(late ? "Your request reached our office inbox after all. If you also emailed it, we will treat both as one request." : "Thank you. Your request reached our inbox. If you gave an email address, a confirmation copy is on its way to it."); };
        var ac = null;   /* never abort: the relay can take over 30 s and an aborted request is lost (12-16 tests) */
        var soft = setTimeout(function () { if (settled) return; txt.value = "To: " + C.email + "\nSubject: " + subject + "\n\n" + body; fb.hidden = false; say("Still sending. This is taking longer than usual and your request may still arrive. Please keep this page open. To be safe, you can also use Copy request text, Open in Gmail or Open in Outlook below, or call " + PHN + " with reference " + ref + ".", true); }, 20000);
        var tmo = setTimeout(function () { fail("Our form did not confirm within a minute."); timedOut = true; sendBtn.disabled = true; sending = true; }, 60000);   /* keep the button off until the first send settles, so no duplicate */   /* a slow relay must never strand a buyer, and must never be reported as success */
        fetch(C.formEndpoint, { method: "POST", signal: ac ? ac.signal : undefined, headers: /script\.google\.com/.test(C.formEndpoint) ? { "Content-Type": "text/plain;charset=utf-8" } : { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(data) })
          .then(function (r) {
            if (!r.ok) throw new Error(r.status);
            /* only a parsed JSON body that says success counts; anything else is a failure */
            return r.json().then(function (j) { if (!j || j.ok === false || !(j.ok || String(j.success) === "true")) throw new Error((j && (j.error || j.message)) || "relay"); });
          })
          .then(function () { clearTimeout(tmo); clearTimeout(soft); ok(); })
          .catch(function () { clearTimeout(tmo); clearTimeout(soft); fail("Our form could not confirm delivery."); });
      } else { toEmail(); }
    });
    if (sendBtn) SigRfq.mount(sendBtn.closest(".send") || sendBtn.parentNode, function () { var m = compose(); return m ? { subject: m.subject, body: m.body } : null; });
    if (copy) {
      copy.addEventListener("click", function () {
        var ok = function () { copy.textContent = "Copied"; setTimeout(function () { copy.textContent = "Copy RFQ text"; }, 2200); };
        txt.focus(); txt.select();
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(txt.value).then(ok, function () { try { document.execCommand("copy"); ok(); } catch (e) {} });
        } else { try { document.execCommand("copy"); ok(); } catch (e) {} }
      });
    }
  }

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

  /* ---- details that start open on desktop and closed on phones ---- */
  if (window.matchMedia && window.matchMedia("(max-width:640px)").matches) {
    $$("details[data-phone-closed]").forEach(function (d) { d.open = false; });
  }

  /* ---- reveal on scroll ---- */
  var rv = $$(".rv");
  if (!("IntersectionObserver" in window)) { rv.forEach(function (e) { e.classList.add("in"); }); return; }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); } });
  }, { threshold: 0.06 });
  rv.forEach(function (e) { io.observe(e); });
})();

/* ---- Requisition line reader: reads pasted lines in the browser, nothing is sent ---- */
(function () {
  var box = document.getElementById("rdText");
  if (!box) return;
  var out = document.getElementById("rdResult"), empty = document.getElementById("rdEmpty"),
      list = document.getElementById("rdLines"), sum = document.getElementById("rdSum"), done = document.getElementById("rdDone");
  var esc = function (s) { return String(s).replace(/[&<>"'`]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;", "`": "&#96;" }[c]; }); };
  var MAXL = 500;

  /* makers we can name; the reader shows the maker it found, it does not claim a dealer relationship */
  var MAKERS = ["Acorn", "Whitehall", "Willoughby", "Sloan", "Zurn", "Chicago Faucets", "Chicago Faucet", "Bradley", "Symmons", "T&S", "Febco", "Watts", "Navien",
    "Moen", "Delta", "Kohler", "American Standard", "Elkay", "Haws", "Powers", "Leonard", "Taco",
    "A.O. Smith", "AO Smith", "Lochinvar", "Hobart", "Stero", "Pitco", "Southbend", "Vulcan", "Frymaster", "Edlund", "Vollrath", "Cambro", "Bell & Gossett", "Bell and Gossett",
    "Grundfos", "Honeywell", "Lincoln Electric", "Miller", "Hach", "Simplex", "Master Lock", "Best", "Yale", "Rubbermaid", "3M", "Kimberly-Clark", "Georgia-Pacific",
    "Tork", "Brady", "Ansell", "Andis", "Wahl", "Brother", "Canon", "HP", "Hammermill", "Quikrete", "Rust-Oleum", "Toro", "John Deere", "Kubota", "Stihl", "Polaris", "Frigidaire", "Clemco"];
  /* names that are also ordinary words: count only when Capitalised and followed closely by a number */
  var AMBIG = { Best: 1, Miller: 1, Taco: 1, Yale: 1, Leonard: 1, HP: 1, Brother: 1, Canon: 1, Simplex: 1, Vulcan: 1, Hach: 1, Watts: 1, Brady: 1, Toro: 1, Tork: 1, Wahl: 1,
    Andis: 1, Sloan: 1, Bradley: 1, Delta: 1, Powers: 1, Haws: 1, Polaris: 1 };
  var mk = MAKERS.map(function (m) { return { name: m.replace(/^AO Smith$/, "A.O. Smith").replace(/^Chicago Faucet$/, "Chicago Faucets").replace(/^Bell and Gossett$/, "Bell & Gossett"),
    amb: !!AMBIG[m],
    re: new RegExp("(?:^|[^A-Za-z])(" + m.replace(/[.&]/g, function (c) { return c === "." ? "\\.?" : "&"; }).replace(/ /g, "[\\s-]*") + ")(?![A-Za-z])", "i") }; });

  var REFS = [
    { k: "Home Depot", re: /home\s*depot[^0-9]{0,25}(?:\d{1,5}[^0-9]{1,15})?(\d{9}|\d{6,10})/i },
    { k: "Lowe's", re: /lowe'?s[^0-9]{0,25}(\d{5,8})/i },
    { k: "Menards", re: /menards?[^0-9]{0,25}(\d{6,8})/i },
    { k: "Grainger", re: /grainger[^0-9a-z]{0,25}([0-9][a-z0-9]{4,7})/i },
    { k: "Zoro", re: /\bzoro(?:\s*tools)?[^0-9a-z]{0,25}(?:[a-z]+\s+){0,2}(G\d{6,9}|\d{6,9})\b/i },
    { k: "McMaster-Carr", re: /mcmaster[^0-9a-z]{0,25}(\d{3,6}[a-z]\d{1,4})/i },
    { k: "Amazon", re: /\b(B0[A-Z0-9]{8})\b/ }
  ];
  var UNITS = { EA: "each", EACH: "each", BX: "box", BOX: "box", BOXES: "box", CS: "case", CASE: "case", CASES: "case", PK: "pack", PKG: "pack", PACK: "pack", PACKS: "pack", PAC: "pack",
    PR: "pair", PAIR: "pair", PAIRS: "pair", RL: "roll", ROLL: "roll", ROLLS: "roll", DZ: "dozen", DOZEN: "dozen", GAL: "gallon", GALLON: "gallon", GALLONS: "gallon",
    BG: "bag", BAG: "bag", BAGS: "bag", SET: "set", KIT: "kit" };
  var EXACT = /\bbrand[\s-]*name[\s-]*only\b|\bno\s+(?:substitut\w*|equivalents?|equals?|alternat\w*)\b|\b(?:equals?|equivalents?|substitut\w*|alternat\w*)\s+(?:will\s+)?not\s+(?:be\s+)?(?:accepted|considered|allowed)\b|\bnot\s+accepted\b|\bexact\s+(?:match|part|make)\b|\boem\s+only\b|\bgenuine\b|\bsole[\s-]*source\b|\bproprietary\b/i;
  var EQUAL = /\b(?:or|and\/or)\s+(?:an?\s+)?(?:(?:agency\s+)?approved\s+)?(?:equal|equals|equivalent)\b|\bapproved\s+equivalent\b|\blike\s+item\b|\bcomparable\s+to\b|\bsimilar\s+to\b/i;

  function read(line) {
    var r = { raw: line, tags: [], notes: [] }, m;
    /* prices out first, so "$ 423 EA" is never read as a quantity or part */
    var t = line.replace(/\s+/g, " ").trim().replace(/\$\s*\d[\d,]*(?:\.\d+)?(?:\s*(?:\/|per)?\s*(?:EA|EACH)\b\.?)?/gi, " ");
    /* NSN */
    if ((m = t.match(/\b(\d{4})[\s-]?(\d{2})[\s-]?(\d{3})[\s-]?(\d{4})\b/)) && /\d{4}-\d{2}-\d{3}-\d{4}|nsn/i.test(t)) r.tags.push(["NSN", m[1] + "-" + m[2] + "-" + m[3] + "-" + m[4]]);
    /* NIGP */
    if ((m = t.match(/\bNIGP[^0-9]{0,12}(\d{3}-?\d{2})\b/i))) r.tags.push(["NIGP", m[1]]);
    else if ((m = t.match(/\bNIGP[^0-9]{0,12}(\d{3})\b/i))) r.tags.push(["NIGP class", m[1]]);
    /* maker */
    for (var i = 0; i < mk.length; i++) {
      var mm = t.match(mk[i].re); if (!mm) continue;
      var at = mm.index + mm[0].length;
      if (mk[i].amb) {
        if (!/^[A-Z]/.test(mm[1])) continue;                                  /* "best", "taco" are words */
        if (!/^\W*(?:\S+\s+){0,2}\S*\d/.test(t.slice(at))) continue;          /* needs a number close after */
        if (/^\s*(?:university|buy|time|college)\b/i.test(t.slice(at))) continue;
        if (mk[i].name === "HP" && /\d\s*$/.test(t.slice(0, mm.index + 1))) continue; /* "3 HP pump" */
      }
      r.maker = mk[i].name; r.makerRe = mk[i].re; break;
    }
    if (r.maker) r.tags.push(["Maker", r.maker]);
    /* store references */
    REFS.forEach(function (x) { var q = t.match(x.re); if (q && (x.k !== "Amazon" || /[A-Z]/.test(q[1].slice(2)))) r.tags.push([x.k, q[1]]); });
    /* part number: after a keyword, or right after the maker; dates, ZIPs and delivery phrases removed first */
    var tp = t.replace(/\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\/\d{1,2}\/\d{2,4}\b/g, " ").replace(/\b(?:IL|Illinois)\s+\d{5}(?:-\d{4})?\b/gi, " ")
              .replace(/\b(?:need(?:ed)?\s+by|deliver(?:y|ed)?\s+(?:to|by)|ship\s+to)\b[^,;]*/gi, " ");
    var pn = tp.match(/\b(?:part\s*(?:no\.?|number|#)?|p\/?n|model|mfr\.?\s*(?:#|no\.?)?|cat(?:alog)?\.?\s*(?:#|no\.?))\s*[:#]?\s*([A-Z0-9][A-Z0-9.\/-]{2,}[0-9][A-Z0-9.\/-]*)/i);
    if (pn && /^\d+$/.test(pn[1]) && pn[1].length < 5 && r.maker) pn = null;
    if (!pn && r.maker) {
      var mt = tp.match(r.makerRe), after = mt ? tp.slice(mt.index + mt[0].length) : tp;
      pn = after.match(/^[\s:#,-]*(?:[A-Za-z]+\s+){0,2}?(\d{5,}[A-Z]{0,3}(?:-\d{1,5})*|[A-Z0-9]{1,6}[-.][A-Z0-9.-]+|[A-Z]{1,4}\d{3,}[A-Z0-9-]*|\d{4})\b/i);
    }
    if (pn && (/^\d+(?:\.\d+)?x\d/i.test(pn[1]) || /^\d+\.\d+$/.test(pn[1]))) pn = null;
    if (pn && /\d/.test(pn[1]) && !r.tags.some(function (x) { return x[1] === pn[1]; })) { r.part = pn[1].replace(/[.,;\/-]+$/, ""); r.tags.push(["Part no.", r.part]); }
    /* size like 13x53x1 */
    if ((m = t.match(/\b(\d{1,3}(?:\.\d+)?\s*[x×]\s*\d{1,3}(?:\.\d+)?(?:\s*[x×]\s*\d{1,2}(?:\.\d+)?)?)\b/i))) r.tags.push(["Size", m[1].replace(/\s/g, "")]);
    /* quantity: keyword first, then "EA 5" column order, then the LAST "n unit" that is not a pack size */
    var q = t.match(/\b(?:qty|quantity|qnty)\.?(?:\s+(?:required|ordered|requested|needed))?\s*[:=]?\s*(\d[\d,]*)\s*([A-Za-z]{2,7})?/i);
    if (q && !UNITS[(q[2] || "").toUpperCase()]) q = [q[0], q[1], ""];
    if (!q) {
      var re2 = /(?:^|[\s,;(])(\d{1,6}(?:,\d{3})*)\s*(EA|EACH|BX|BOX(?:ES)?|CS|CASES?|PK|PKG|PACKS?|PAC|PR|PAIRS?|RL|ROLLS?|DZ|DOZEN|GAL(?:LONS?)?|BG|BAGS?|SET|KIT)\b/ig, c, last = null;
      while ((c = re2.exec(t))) {
        var aft = t.slice(re2.lastIndex, re2.lastIndex + 8), bef = t.slice(Math.max(0, c.index - 9), c.index + 1);
        if (/^\s*(?:\/|per\b)/i.test(aft) || /(?:\bof|\bper|\bx)\s*$/i.test(bef)) continue;
        if (r.part && c[1] === r.part) continue;           /* "Willoughby 380133 EA 100": that number is the part */
        last = c;
      }
      q = last || t.match(/\b(?:EA|EACH|BX|CS|PK|PR|RL|DZ|GAL|BG|SET|KIT)\s*[:x@]?\s*(\d{1,5})\b(?![\d.\/-])/i);
      if (q && q.length === 2) q = [q[0], q[1], (q[0].match(/^[A-Za-z]+/) || [""])[0]];
    }
    if (q) { r.qty = q[1].replace(/,/g, ""); var u = (q[2] || "").toUpperCase(); r.unit = UNITS[u] || ""; r.tags.push(["Qty", r.qty + (r.unit ? " " + r.unit : "")]); }
    else r.notes.push(["ask", "No quantity yet. Add one, or we will ask you."]);
    /* brand rules: "brand name only" wins over "or equal" on the same line */
    if (EXACT.test(t)) { r.rule = "exact"; r.notes.push(["exact", "Brand name only: we quote that exact make and part number if we can supply it, or tell you we cannot."]); }
    else if (EQUAL.test(t)) { r.rule = "equal"; r.notes.push(["equal", "Or equal: we quote the item you named. If we offer an equal, we say so and send the maker's spec sheet."]); }
    if (!r.maker && !r.part && !r.tags.some(function (x) { return /Home Depot|Lowe|Menards|Grainger|Zoro|McMaster|Amazon|NSN|Size/.test(x[0]); }))
      r.notes.push(["ask", "No maker, part number or item number found. A size, material or picture helps us match it."]);
    return r;
  }

  function lines() { return box.value.split(/\r?\n/).map(function (s) { return s.trim(); }).filter(function (s) { return s.length > 2; }); }

  function render() {
    var L = lines();
    if (done) done.textContent = "";
    if (!L.length) { out.hidden = true; empty.hidden = false; return; }
    var R = L.slice(0, 60).map(read);
    var parts = R.filter(function (r) { return r.part || r.maker; }).length, refs = R.filter(function (r) { return r.tags.some(function (x) { return /Home Depot|Lowe|Menards|Grainger|Zoro|McMaster|Amazon/.test(x[0]); }); }).length,
        noq = R.filter(function (r) { return !r.qty; }).length;
    sum.innerHTML = "<b>" + R.length + (R.length === 1 ? " line" : " lines") + " read.</b> " + parts + " with a maker or part number, " + refs + " with a store item number" + (noq ? ", " + noq + " need a quantity" : "") + "." + (L.length > 60 ? " Only the first 60 lines are shown here; up to " + MAXL + " are copied into the request." : "");
    list.innerHTML = R.map(function (r) {
      return "<li><p class=\"rd-raw\">" + esc(r.raw) + "</p>" +
        (r.tags.length ? "<div class=\"rd-tags\">" + r.tags.map(function (x) { return "<span><i>" + esc(x[0]) + "</i><b class=\"sr-only\">: </b>" + esc(x[1]) + "</span>"; }).join("") + "</div>" : "") +
        r.notes.map(function (n) { return "<p class=\"rd-note " + n[0] + "\">" + esc(n[1]) + "</p>"; }).join("") + "</li>";
    }).join("");
    out.hidden = false; empty.hidden = true;
  }

  var tmr; box.addEventListener("input", function () { clearTimeout(tmr); tmr = setTimeout(render, 400); });
  var ex = box.getAttribute("placeholder");
  var sb = document.getElementById("rdSample"); if (sb) sb.addEventListener("click", function () { box.value = ex; render(); box.focus(); });
  var cb = document.getElementById("rdClear"); if (cb) cb.addEventListener("click", function () { box.value = ""; render(); box.focus(); });
  var go = document.getElementById("rdSend");
  if (go) go.addEventListener("click", function () {
    var f = document.getElementById("rfqForm"), it = f && f.elements.items;
    var all = lines(), L = all.slice(0, MAXL);
    if (!L.length) { if (done) done.textContent = "Paste at least one item line first."; box.focus(); return; }
    var rs = L.map(read), nEx = rs.filter(function (r) { return r.rule === "exact"; }).length, eq = f && f.elements.orEqual;
    if (it) {
      var txt = rs.map(function (r, i) { return (i + 1) + ". " + (r.rule === "exact" && nEx < rs.length ? "[BRAND NAME ONLY] " : "") + r.raw; }).join("\n");
      var prev = it.value.trim();
      it.value = (prev && prev.indexOf(txt) < 0 ? prev + "\n" : "") + txt;
      if (eq) eq.checked = (nEx === 0);
    }
    if (done) done.textContent = L.length + (L.length === 1 ? " line" : " lines") + " copied into the request below. " +
      (eq ? (eq.checked ? "“Or equal” is ticked." : "“Or equal” is not ticked, because a line says brand name only.") : "") +
      (all.length > MAXL ? " Only the first " + MAXL + " lines were copied; attach the rest as a file." : "");
    var rm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
    var rfq = document.getElementById("rfq"); if (rfq) rfq.scrollIntoView({ behavior: rm ? "auto" : "smooth", block: "start" });
    if (it) setTimeout(function () { it.focus({ preventScroll: true }); }, rm ? 0 : 450);
  });
  if (box.value.trim()) render();
})();

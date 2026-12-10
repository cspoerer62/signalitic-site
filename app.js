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
  set("cardOnly", function (e) { if (!cards) e.parentNode.removeChild(e); });
  set("faqSet", function (e) {
    e.textContent = "Yes, as a small business. We are self-certified as a small business in our SAM.gov registration. " + (active
      ? "The registration is active."
      : "The registration was submitted" + submitted + " and activation is pending, so we answer RFQs now and respond to solicitations that require an active registration as soon as it activates.");
  });
  set("faqCards", function (e) {
    e.textContent = cards
      ? "Yes. Buys under the $15,000 micro-purchase threshold can go on a Government Purchase Card with no solicitation. Send part numbers and ship-to, get a quote in one business day, and pay by card on a secure invoice."
      : "Not yet. We accept purchase orders and EFT, Net 30. Card payment is not available yet.";
  });
  set("faqShopCards", function (e) {
    e.textContent = cards
      ? "Yes, up to your card's limit. Send the items and ship-to, we quote back in one business day, and you pay on a secure online invoice. Larger orders go by purchase order."
      : "Not yet. We accept purchase orders and EFT, Net 30. Card payment is not available yet.";
  });
  set("facPay", function (e) {
    e.textContent = cards ? "One invoice per month, EFT, Net 30. Purchase card also accepted." : "One invoice per month, EFT, Net 30.";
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
    form.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var v = function (n) { var el = form.elements[n]; if (!el) return ""; return el.type === "checkbox" ? (el.checked ? "Yes" : "No") : (el.value || "").trim(); };
      if (v("website")) { form.hidden = true; if (done) done.hidden = false; return; }   /* honeypot: bots fill it */
      if (!v("sol") && !v("items")) { say(form.elements.sol && form.elements.sol.offsetParent && !form.querySelector("#q-from-list") ? "Add a solicitation number or the items you need, so we know what to quote." : "Add the items you need, so we know what to quote.", true); (form.elements.sol && form.elements.sol.offsetParent && !form.querySelector("#q-from-list") ? form.elements.sol : form.elements.items).focus(); return; }
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v("email"))) { say("Add your email address so the quote has somewhere to go.", true); form.elements.email.focus(); return; }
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
        ["Reply to", v("email")],
        ["Phone", v("phone")]
      ];
      var body = rows.map(function (r) { return r[0] + ": " + r[1]; }).join("\n");
      var showDone = function (how) {
        var r = $("#rfqRef"); if (r) r.textContent = ref;
        var h = $("#rfqHow"); if (h) h.textContent = how;
        form.hidden = true; if (done) { done.hidden = false; done.focus(); }
      };
      var toEmail = function () {
        txt.value = "To: " + C.email + "\nSubject: " + subject + "\n\n" + body;
        fb.hidden = false;
        say("Your email is ready. Press Send in your email program; nothing has been sent until you do. If nothing opened, copy the text below and email it to us.");
        window.location.href = "mailto:" + C.email + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      };
      if (C.formEndpoint && window.fetch) {
        var data = {}; rows.forEach(function (r) { data[r[0]] = String(r[1]).trim(); }); data._subject = subject; data._replyto = v("email");
        sendBtn.disabled = true; say("Sending...");
        fetch(C.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json", "Accept": "application/json" }, body: JSON.stringify(data) })
          .then(function (r) { if (!r.ok) throw new Error(r.status); showDone("Your request was sent to our inbox."); })
          .catch(function () { sendBtn.disabled = false; say("The form could not reach us. Your email program will open with the request filled in instead.", true); toEmail(); });
      } else { toEmail(); }
    });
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

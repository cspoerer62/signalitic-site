/* Signalitic family sites: quote-list pill, "Add to quote list" buttons, and the paper dispenser finder.
   The quote list lives in this browser's localStorage under the same key the catalog uses. No external requests. */
(function () {
  "use strict";
  var STORE = "signalitic.catalog.quote.v1";
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); };

  function load() { try { return JSON.parse(localStorage.getItem(STORE) || "[]").filter(function (l) { return l && l.n && l.q > 0; }); } catch (e) { return []; } }
  var mem = null;
  function lines() { return mem || load(); }
  function save(ls) { mem = ls; try { localStorage.setItem(STORE, JSON.stringify(ls)); mem = null; } catch (e) { /* private mode: keep it for this visit */ } }
  function count() { var n = lines().length; $$("[data-qcount]").forEach(function (e) { e.textContent = n; }); }
  window.SIG_QCOUNT = count;
  function add(id, n, p) {
    var ls = lines();
    for (var i = 0; i < ls.length; i++) if (ls[i].id === id) { ls[i].q = Math.min(ls[i].q + 1, 99999); save(ls); count(); return; }
    ls.push({ id: id, n: n, p: p, q: 1 }); save(ls); count();
  }
  var live = document.createElement("div");
  live.className = "sr"; live.setAttribute("role", "status"); live.setAttribute("aria-live", "polite"); document.body.appendChild(live);
  function say(t) { live.textContent = ""; setTimeout(function () { live.textContent = t; }, 30); }

  document.addEventListener("click", function (ev) {
    var b = ev.target.closest("[data-add]"); if (!b) return;
    add(b.getAttribute("data-add"), b.getAttribute("data-n"), b.getAttribute("data-p") || "");
    b.textContent = "Added ✓"; b.disabled = true;
    say("Added to your quote list. " + lines().length + " lines.");
    fillForm(false);
  });
  window.addEventListener("storage", function (ev) { if (ev.key === STORE) count(); });
  count();

  /* the request form picks up the quote list */
  var fItems = $("#q-items"), fNote = $("#q-from-list");
  function fillForm(force) {
    if (!fItems) return;
    var ls = lines();
    if (!ls.length || (fItems.value.trim() && !fItems.getAttribute("data-auto") && !force)) return;
    fItems.value = ls.map(function (l) { return l.n + (l.p ? " (" + l.p + ")" : "") + ", qty " + l.q; }).join("\n");
    fItems.setAttribute("data-auto", "1");
    if (fNote) { fNote.hidden = false; fNote.textContent = ls.length + (ls.length === 1 ? " line" : " lines") + " from your quote list. Edit freely."; }
  }
  if (fItems) fItems.addEventListener("input", function () { fItems.removeAttribute("data-auto"); });
  fillForm(false);
  window.SIG_FILL = fillForm;

  /* ---------------- paper finder ---------------- */
  var box = $("#finder"), dataEl = $("#finder-data");
  if (!box || !dataEl) return;
  var D = JSON.parse(dataEl.textContent);
  var KINDS = {
    towel: { t: "How does the towel come out?", o: [
      ["hardwound", "Pull or crank a roll", "hardwound"], ["touchless", "Touchless roll", "touchless"], ["multifold", "Folded, multifold", "multifold"],
      ["cfold", "Folded, C-fold", "cfold"], ["singlefold", "Folded, singlefold", "singlefold"], ["centerpull", "Center-pull roll", "centerpull"]] },
    tissue: { t: "What kind of roll?", o: [
      ["standard", "Standard roll", "tp"], ["jrt", "Jumbo roll (JRT)", "jrt"], ["coreless", "Coreless high-capacity", "coreless"], ["interfold", "Single sheets", "facial"]] },
    soap: { t: "How is it refilled?", o: [
      ["pour", "Refillable: you pour it in", "soap"], ["bag", "Sealed bag or pouch", "soap"], ["cart", "Cartridge, often touchless", "touchless"]] },
    seat: null
  };
  var FMT = { hardwound: "hardwound roll", touchless: "hardwound roll", multifold: "multifold", cfold: "C-fold", singlefold: "singlefold", centerpull: "center-pull roll",
    standard: "standard roll", jrt: "jumbo roll (JRT)", coreless: "coreless high-capacity", interfold: "interfolded sheets" };
  var FOLDS = ["multifold", "C-fold", "singlefold"];
  var st = { d: "", k: "", w: "", c: "" };
  var q2 = $("#fq2"), q2o = $("#fq2o"), q3 = $("#fq3"), res = $("#fres");

  function opt(name, val, label, pic) {
    var id = name + "-" + val;
    var img = pic ? (document.querySelector('[data-pic="' + pic + '"]') || {}).innerHTML || "" : "";
    return '<div class="opt"><input type="radio" name="' + name + '" id="' + id + '" value="' + val + '"><label for="' + id + '">' + img + esc(label) + "</label></div>";
  }
  function soapKind(n) {
    if (/gal/i.test(n)) return "pour";
    if (/pouch|bag/i.test(n)) return "bag";
    if (/cartridge|dispenser refill/i.test(n)) return "cart";
    return "";
  }

  function judge(it) {
    if (st.d === "seat") return /seat cover/i.test(it.n) ? ["likely", "Half-fold covers, the common seat-cover format. Quarter-fold dispensers need a different cover."] : null;
    if (st.d === "soap") {
      if (it.s !== "soap-sanitizer" || /bar soap|lotion|pump bottle|sanitizer/i.test(it.n)) return null;
      var k = soapKind(it.n);
      if (!st.k) return ["check", "Tell us how it is refilled."];
      if (k === st.k && k === "pour") return ["likely", "Bulk soap for a dispenser you fill by hand. Check that it takes liquid, not foam."];
      if (k === st.k) return ["check", "Bags and cartridges are usually made for one brand of dispenser. Send the model and we confirm."];
      return ["no", k === "pour" ? "Bulk refill, for a pour-in dispenser." : "A different refill type from yours."];
    }
    if (st.d === "towel" && it.s !== "paper-towels") return null;
    if (st.d === "tissue" && it.s !== "toilet-tissue") return null;
    if (st.d === "towel" && /kitchen/.test(it.f)) return null;
    if (st.d === "tissue" && /household/.test(it.f)) return null;
    if (!st.k) return ["check", "Pick which kind to narrow this down."];
    var want = FMT[st.k];
    if (it.f !== want) {
      if (FOLDS.indexOf(want) >= 0 && FOLDS.indexOf(it.f) >= 0) return ["check", "A different fold. Some folded-towel cabinets take more than one; check the label."];
      return ["no", "This is " + it.f + ", not " + want + "."];
    }
    if (st.k === "touchless") return ["check", "Touchless roll dispensers often take one brand's roll only. Send the model and we confirm."];
    if (st.k === "centerpull") return ["check", "Center-pull dispensers vary by brand and roll diameter. Send the model and we confirm."];
    if (st.k === "hardwound") {
      if (st.c && it.c && +st.c !== +it.c) return ["no", "Core is " + it.c + " in; yours is " + st.c + " in."];
      if (st.w && it.w && Math.abs(+st.w - +it.w) > 0.01) return ["check", "Roll is " + it.w + " in wide; you measured " + st.w + " in. Check with us before ordering."];
      if (!st.w || !st.c) return ["check", "Format matches. Pick the roll width and core above to confirm."];
      if (/1,000 ft|1000 ft/.test(it.n)) return ["check", "Width and core match, but a 1,000 ft roll is larger across. Confirm your cabinet holds it."];
      return ["yes", "Format, width and core all match what you entered."];
    }
    return ["likely", "Same format as your dispenser. Brand-specific cabinets still need the model to be certain."];
  }

  function render() {
    if (!st.d) return;
    var groups = { yes: [], likely: [], check: [], no: [] };
    D.forEach(function (it) { var j = judge(it); if (j) groups[j[0]].push([it, j[1]]); });
    var label = { yes: "Fits", likely: "Likely fits", check: "Check with us", no: "Not a match" };
    var head = [];
    if (groups.yes.length) head.push(groups.yes.length + " fit");
    if (groups.likely.length) head.push(groups.likely.length + " likely");
    if (groups.check.length) head.push(groups.check.length + " to check");
    var html = "<h4>" + (head.join(", ") || "Nothing listed matches") + "</h4>" +
      "<p>" + (st.k === "hardwound" ? "Fits means format, roll width and core all match what you entered." : "Likely fits means the same format. The make and model makes it certain.") + "</p><ul>";
    ["yes", "likely", "check", "no"].forEach(function (g) {
      groups[g].slice(0, g === "no" ? 2 : 8).forEach(function (r) {
        var it = r[0];
        html += '<li><span class="fit ' + g + '">' + label[g] + "</span><span><b>" + esc(it.n) + "</b><br><small>" + esc(r[1]) + "</small></span>" +
          (g === "no" ? "<span></span>" : '<button class="add" type="button" data-add="' + esc(it.i) + '" data-n="' + esc(it.n) + '" data-p="' + esc(it.p) + '">Add</button>') + "</li>";
      });
    });
    html += "</ul>";
    if (!groups.yes.length && !groups.likely.length && !groups.check.length) html = "<h4>No listed refill matches</h4><p>Send the make and model, or a photo of the label. We quote it within one business day.</p>";
    res.innerHTML = html;
  }

  function sizeOpts() {
    var w = [["", "Width: not sure"], ["8", "8 in"], ["7.875", "7-7/8 in"]], c = [["", "Core: not sure"], ["1.5", "1.5 in core"], ["2", "2 in core"]];
    $("#fq3w").innerHTML = w.map(function (o) { return opt("fw", o[0] || "x", o[1]); }).join("");
    $("#fq3c").innerHTML = c.map(function (o) { return opt("fc", o[0] || "x", o[1]); }).join("");
  }

  box.addEventListener("change", function (ev) {
    var t = ev.target; if (t.type !== "radio") return;
    if (t.name === "fd") {
      st = { d: t.value, k: "", w: "", c: "" };
      var K = KINDS[t.value];
      q3.hidden = true;
      if (K) { $("#fq2t").textContent = K.t; q2o.innerHTML = K.o.map(function (o) { return opt("fk", o[0], o[1], o[2]); }).join(""); q2.hidden = false; }
      else q2.hidden = true;
    } else if (t.name === "fk") {
      st.k = t.value; st.w = ""; st.c = "";
      if (st.k === "hardwound") { sizeOpts(); q3.hidden = false; } else q3.hidden = true;
    } else if (t.name === "fw") st.w = t.value === "x" ? "" : t.value;
    else if (t.name === "fc") st.c = t.value === "x" ? "" : t.value;
    render();
  });
})();

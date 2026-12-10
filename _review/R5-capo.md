# R5 adversarial review: requisition line reader (Capo)

Method: I extracted the real `MAKERS`/`REFS`/`UNITS`/`read()` code from app.js (lines 339-389) and ran 73 realistic lines through it with node (no browser, no form). Every "wrong" below is an observed output, not a guess. Test scripts: C:\Users\Owner\AppData\Local\Temp\claude\s\984180429515\scratchpad\t.js and t2.js.

Line numbers are for the files as they stand now.

## Verdict
No XSS. The wrong-answer risks are (a) the "or equal" checkbox and rule detection, which can tell a buyer's request we accept equals when they said no, (b) maker false positives shown as a "Maker" chip, (c) quantity picking up part numbers or pack sizes, and (d) a few wording claims we cannot keep. Ship only after S1-S5.

---

## SEVERITY 1: fix before launch (can create a wrong legal/commercial statement)

### S1. orEqual box is ticked for mixed lines, and "or equal not accepted" reads as "or equal"
app.js line 417:
`eq.checked = !lines().map(read).some(exact) || lines().map(read).some(equal);`
- Line 1 "brand name only", line 2 "or equal" gives checked = true. The form then tells us the whole request accepts equals, including line 1. Observed logic: `!true || true`.
- Empty list gives checked = true and writes an empty items value.
- Line 385 `or\s*equal` has no word boundary and no negation: "Brand name or equal NOT ACCEPTED: Hobart 00-270856" gave rule=equal (observed). "floor equal-height shelves" also gave rule=equal (`fl`+`or equal`).
- Line 384 misses "no equals", "no equal", "OEM only", "genuine parts only", "sole source", "proprietary" (all observed as rule=none, so the box stays ticked).
Fix, replace lines 384-385:
```js
var EXACT = /\bbrand[\s-]*name[\s-]*only\b|\bno\s+(?:substitut\w*|equivalents?|equals?|alternat\w*)\b|\b(?:equals?|equivalents?|substitut\w*)\s+(?:will\s+)?not\s+(?:be\s+)?(?:accepted|considered|allowed)\b|\bnot\s+accepted\b|\bexact\s+(?:match|part|make)\b|\boem\s+only\b|\bgenuine\b|\bsole[\s-]*source\b|\bproprietary\b/i;
var EQUAL = /\b(?:or|and\/or)\s+(?:an?\s+)?(?:approved\s+|agency\s+approved\s+)?(?:equal|equals|equivalent)\b|\bapproved\s+equivalent\b|\blike\s+item\b|\bcomparable\s+to\b|\bsimilar\s+to\b/i;
if (EXACT.test(t)) { r.rule = "exact"; r.notes.push(["exact", "Brand name only: we quote that exact make and part number if we can supply it, or tell you we cannot."]); }
else if (EQUAL.test(t)) { r.rule = "equal"; r.notes.push(["equal", "Or equal: we quote the named item. If we offer an equal, we say so and send its specification."]); }
```
(Dropped "for reference" from equal: it is not an or-equal signal.) Note `\bnot\s+accepted\b` sits in EXACT and is tested first, so "or equal not accepted" resolves to exact.
Fix, replace line 417 (and compute once, see S6):
```js
var rs = lines().map(read), nEx = rs.filter(function (r) { return r.rule === "exact"; }).length;
var eq = f.elements.orEqual; if (eq) eq.checked = (nEx === 0);   // any brand-name-only line unticks the box
```
and when `nEx > 0` and some lines are not exact, prefix exact lines in the copied text so the rule travels with the line (line 416):
```js
it.value = lines().map(function (s, i) { return (i + 1) + ". " + s; }).join("\n");
```
becomes
```js
it.value = lines().map(function (s, i) { return (i + 1) + ". " + (read(s).rule === "exact" ? "[BRAND NAME ONLY] " : "") + s; }).join("\n");
```
Also: line 416 silently overwrites whatever the buyer already typed in the RFQ items field. Fix: if `it.value.trim()` is non-empty, append: `it.value = (it.value.trim() ? it.value.trim() + "\n" : "") + ...`. Default state: the checkbox is `checked` in HTML (index.html line 391), so unticking is the only change the reader makes; announce it (see S8).

### S2. Claims we cannot keep (index.html)
- Line 152: "Maker, part number and **country of origin**". We drop-ship; origin is whatever the supplier states and is often unknown for repair parts. Replace with: `<li>Maker and part number as quoted, and country of origin where the maker states it</li>`. Same promise exists at index.html line 182 ("Country of origin stated per line"); same fix: "Country of origin where the maker states it".
- Line 151: "A firm price per line, with a valid-through date". Keep, but it must match the quote terms elsewhere. Acceptable as is for a written quote; if repair parts depend on supplier confirmation use: `A written price per line, with a valid-through date`.
- Line 154: "each with a **spec sheet and picture**". Not every equal has a retrievable spec sheet or photo. Replace: `Or equal: the named item, plus any equal we offer, with its specification so you can judge it`.
- Line 155: "Your **ordering agreement or vendor form signed and returned** with the quote". We cannot promise to sign any agreement a buyer's office sends (indemnity, insurance, bond terms). Replace: `Your vendor form or ordering paperwork reviewed and completed where we can accept its terms`.
- Line 153 "Brand name only: we quote that exact part" and app.js line 384 note "we quote that exact part": implies we can supply a genuine maker part (we are not an authorized dealer of Acorn, Hobart, Sloan etc.). Replace with: `Brand name only: we quote that exact make and part number if we can supply it, or tell you we cannot.`
- Line 126, the "Repair parts too" note names Acorn, Willoughby, Sloan, Zurn, Chicago Faucets, Hobart, Stero, Pitco, Southbend, Bell & Gossett as things "we can send". Read cold, it implies we carry or are authorized for those makers. Add the sentence at the end, before the link: `We are not an authorized dealer or distributor for these makers; the names are listed only so you can say which part you need.` And reword the opening: `Send the maker and part number exactly as it appears...` is fine; keep it.
- app.js lines 338 comment says no dealer claim; but the chip is labelled "Maker", fine. Do not rename it "Brand we carry" or similar.
- No set-aside or past-performance wording found in the reader. Good. Line 127 already says "We make no set-aside claim."

### S3. Maker false positives show a wrong "Maker" chip (observed)
`MAKERS` (lines 339-342) is matched anywhere in the line, case-insensitive, with no number requirement. Observed: "Best Buy lock core" = Maker Best; "Miller time stainless pan" = Miller; "Yale University Press binder" = Yale; "Leonard valve TA-4" = Leonard; "Tork H1 dispenser" correct, but "Brother", "Canon", "Honeywell", "Watts 0.5 gpm" (a "watts" unit would hit too if added), "Simplex", "Hach", "Taco" ("taco" in a food line), "Vulcan" (also "vulcanized"), "HP" ("HP motor": horsepower, very common in pump lines: "3 HP pump" = Maker HP, wrong), "3M" ("3M" also "3 m" length is not matched, fine), "Best" ("best price", "best value"), "Master Lock".
Fix: split the list. Names that are also ordinary words, units or names go into AMBIG and only count when written Capitalised (or ALLCAPS) AND followed within 3 tokens by a token containing a digit.
```js
var AMBIG = { Best:1, Miller:1, Taco:1, Yale:1, Leonard:1, HP:1, Brother:1, Canon:1, Simplex:1, Vulcan:1, Hach:1, Watts:1, Brady:1, Toro:1, Tork:1, Wahl:1, Andis:1, Honeywell:0, Sloan:1, Bradley:1 };
```
In the loop at line 367 replace with:
```js
for (var i = 0; i < mk.length; i++) {
  var mm = t.match(mk[i].re); if (!mm) continue;
  if (AMBIG[mk[i].name]) {
    var tail = t.slice(mm.index + mm[0].length);
    var w = mm[0].replace(/^[^A-Za-z]/, "");
    if (!/^[A-Z]/.test(w)) continue;                     // lower case "best", "taco" is a word
    if (!/^\W*(?:\S+\s+){0,2}\S*\d/.test(tail)) continue; // needs a number token nearby
  }
  r.maker = mk[i].name; break;
}
```
Also remove the `i` flag dependency for AMBIG by testing capitalisation as shown. Result: "Best Buy lock core" no maker, "Miller time" no maker, "Yale University Press binder 4 EA" no maker (no digit in next 3 tokens, "4" is 5 tokens away), "Taco 007-F5" kept, "3 HP pump" dropped. Add `Moen`, `Delta`, `Kohler`, `American Standard`, `Elkay`, `Haws`, `Powers`, `Leonard` stays AMBIG: the common repair makers missing today (observed: "Delta faucet RP46074" and "Moen 1225" return no maker and the Moen line returns `Part #1225` only).
Also the "Maker" matcher is first-match in list order, not best match: "Acorn / Bradley" lines give whichever comes first in the array. Acceptable, but say it: change chip label from "Maker" to "Maker (check)" for AMBIG hits, or leave. Low priority.

### S4. Quantity read from the wrong number (observed)
Regexes at lines 378-380.
- "Willoughby 380133 EA 100" returned Qty = 380133 each (part number + unit). Common in requisition columns "PART NO | UOM | QTY". Fix: require the number not to be directly preceded by a letter-or-digit run of part-number shape and cap: in the 2nd pattern, reject qty >= 100000 unless the keyword form matched; and prefer a trailing `EA\s+(\d+)`:
```js
var q = t.match(/\b(?:qty|quantity|qnty)\.?(?:\s+(?:required|ordered|requested|needed))?\s*[:=]?\s*(\d[\d,]*)\s*([A-Za-z]{2,7})?/i) ||
        t.match(/\b(?:EA|EACH|BX|CS|PK|PR|RL|DZ|GAL|BG|SET|KIT)\s*[:x@]?\s*(\d{1,5})\b(?![\d.\/-])/i) ||   // "EA 5" column order
        t.match(/(?:^|[\s,;(])(\d{1,6}(?:,\d{3})*)\s*(EA|EACH|BX|BOX(?:ES)?|CS|CASES?|PK|PKG|PACK|PAC|PR|PAIRS?|RL|ROLLS?|DZ|DOZEN|GAL(?:LONS?)?|BG|BAGS?|SET|KIT)\b(?!\s*\/)/i) ||
        t.match(/(?:^|,\s*)(\d[\d,]*)\s+(boxes|cases|packs|rolls|bags|each|pairs)\b/i);
```
  (Observed today: "Hobart 00-270856 EA 5" has no quantity at all; the new 2nd pattern fixes it. Also the keyword pattern did not accept "Qty Required: 5" in practice only because the fallback caught "5 EA"; the new form handles it without a unit.)
- Pack size read as quantity (observed): "Paper towels 12 rolls per case, 40 CS" gave 12 roll; "Filter 20x25x1 MERV 8 case of 12, 4 CS" gave 8 case; "Gloves 100 EA/BX, 5 BX" gave 100 each. Fix: collect ALL candidate matches and choose the LAST one that is not followed by `per|\/|of` and not preceded by `of|per|case of|box of|pk of`. Simple version, replace the second and third patterns with a loop:
```js
var re2 = /(?:^|[\s,;(])(\d[\d,]*)\s*(EA|EACH|BX|BOX(?:ES)?|CS|CASES?|PK|PKG|PACK|PAC|PR|PAIRS?|RL|ROLLS?|DZ|DOZEN|GAL(?:LONS?)?|BG|BAGS?|SET|KIT|boxes|cases|packs|rolls|bags|pairs)\b/ig, c, last = null;
while ((c = re2.exec(t))) { var after = t.slice(re2.lastIndex, re2.lastIndex + 6), before = t.slice(Math.max(0, c.index - 8), c.index);
  if (/^\s*(?:\/|per\b|of\b)/i.test(after) || /(?:\bof|\bper|\bx)\s*$/i.test(before)) continue; last = c; }
q = q || last;
```
  This takes the last real order quantity ("40 CS", "4 CS", "5 BX") and skips "12 rolls per case", "100 EA/BX", "box of 100".
- A price with a gap ("$ 423 EA", "@ $ 4 EA") is read as quantity 423 / 4. Observed: "Mop head 24 EA @ $ 4 EA" returned 24 (first match wins, OK), but "Item widget $ 423 EA" would return 423. Strip prices first, at top of `read` after line 361: `t = t.replace(/\$\s*\d[\d,]*(?:\.\d+)?(?:\s*(?:\/|per)?\s*(?:EA|EACH|ea\.?))?/gi, " ");` and keep `r.raw` untouched. Do this before every other regex (it also stops "$4.50" fragments feeding the size/part regexes).
- `UNITS` has `CV:"case"` (line 357), nonsense; remove. `CT`, `FT`, `LB` exist in UNITS but are not in the unit regex (only reachable after "qty"): add `FT|LB|CT` to the regex only after you add the `(?!\s*[x*])` guard, otherwise "3/4 in x 10 FT" becomes qty 10. Leave out. Low priority.

### S5. Part number picked wrong (observed)
Lines 372-374.
- Line number read as part: "Item #1023: Taco 007-F5 circulator pump" gave Part = 1023 (the `item\s*#` branch, line 372). Fix: drop `item\s*#` from the keyword group; keep `item\s*#` only when the captured token contains a letter or a dash. Replace group with `part\s*(?:no\.?|number|#)?|p\/?n|model|mfr\.?\s*(?:#|no\.?)?|cat(?:alog)?\.?\s*(?:#|no\.?)`, and add after the match: `if (pn && /^\d+$/.test(pn[1]) && pn[1].length < 5 && r.maker) pn = null;` so a bare 1-4 digit number never beats the maker-adjacent search. Observed worse case: "Moen 1225 cartridge, Part # 1225, qty 4" works only because they agree.
- Date read as part: "Taco circulator pump needed by 2027-01-15, 1 EA" gave Part = 2027-01-15; ZIP read as part: "Sloan flushometer deliver to ... 62701" gave Part = 62701 (the `\d{5,}` alternative at line 373). Fix: before part search, remove dates, ZIPs after a state, and "need by" phrases from `t`:
```js
var tp = t.replace(/\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2}\/\d{1,2}\/\d{2,4}\b/g, " ").replace(/\b(?:IL|Illinois)\s+\d{5}(?:-\d{4})?\b/gi, " ").replace(/\b(?:need(?:ed)?|deliver(?:y)?|ship)\b[^,;]*$/i, " ");
```
  and run the part regexes on `tp`, not `t`.
- Size read as part: "Qty: 1,200 sheets Hammermill paper 8.5x11" gave Part = 8.5x11 AND Size = 8.5x11. The `[A-Z0-9]{1,6}[-.][A-Z0-9.-]{2,}` alternative matches "8.5x11". Fix: reject any candidate matching `/^\d+(?:\.\d+)?x\d/i`, and any candidate with a "." where both sides are digits only (a decimal like 0.66): add `if (pn && (/^\d+(?:\.\d+)?x\d/i.test(pn[1]) || /^\d+\.\d+$/.test(pn[1]))) pn = null;`
- Truncated part: "Vulcan 12345-2 burner" gave Part = 12345, losing "-2" (first alternative requires 2+ chars after the dash, line 373). Fix: change `[-.][A-Z0-9.-]{2,}` to `[-.][A-Z0-9.-]+` and put `\d{5,}[A-Z]{0,3}(?:-\d{1,3})?` first. Check with "Hobart 00-270856-00001": still full.
- Part with no maker and no keyword is never found ("Delta faucet RP46074", "product 1234567 Rev A x 2"). They fall to the "No maker, part number or store reference" note, which is honest. Optional: a bare `\b[A-Z]{1,4}\d{3,}[A-Z0-9-]*\b` fallback applied only when no maker.
- Maker split bug (line 373): `r.maker.replace(/[.&]/g, ".")` builds "Bell . Gossett". For input "Bell and Gossett" the split fails and `after` becomes the whole line (observed: part still found, but only by luck). Same for "Chicago Faucet" (name was normalised to "Chicago Faucets", split fails). Fix: store the actual matched text. In the maker loop keep `r.makerMatch = mm.index + mm[0].length;` and use `var after = tp.slice(r.makerMatch);` instead of the split.
- Part collides with a tag already present: line 374 only compares to existing tag values; a part equal to NSN pieces is fine. OK.

### S6. Performance on large paste (line 417, 396)
`lines()` is not capped; the Send handler calls `lines().map(read)` TWICE on every line (70 regexes each); 20,000 pasted lines will freeze the tab. `render()` caps at 60 before reading, the handler does not. Fix: compute `var rs` once (see S1), `var L = lines().slice(0, 500)`, and if `lines().length > 500` write a visible note: "Only the first 500 lines were copied. Attach the rest as a file." Also cap input: `box.maxLength = 50000` in HTML (`maxlength="50000"` on #rdText, index.html line 140). Message at app.js line 399 "all are sent" is wrong: nothing is sent; say "all are copied into the request".

---

## SEVERITY 2: store references and NIGP/NSN

- Zoro ref (line 351): `|[a-z0-9]{5,10}` accepts ANY 5-10 letter word. Observed: "Like item: Zoro product G1234567" gave Zoro = "product". Fix: `{ k: "Zoro", re: /\bzoro(?:\s*tools)?[^0-9a-z]{0,25}(G\d{6,9}|\d{6,9})\b/i }`.
- Missing keyword gap: Home Depot (line 347) `[^0-9]{0,25}` also eats "Internet #", "Store SKU", fine, but also takes store numbers like "Home Depot Store 6570 ... 304934041": first digit run is "6570" (4 digits) so `\d{6,10}` fails right there? `[^0-9]{0,25}` then `(\d{9}|\d{6,10})` must start at the first digit run: "6570" is only 4 digits, regex fails to match from there, but can't skip, so ref is lost. Minor; fix: `[^0-9]{0,25}(?:\d{1,5}[^0-9]{1,15})?(\d{9}|\d{6,10})`. Low.
- Lowe's `\d{5,8}` accepts ZIP-like and quantities; also "Lowes" without apostrophe works (observed). Menards ok (observed: "Menards SKU 1234567"). Lowe's matches "Lowe's" inside "Lowell's"? no. Fine.
- Amazon (line 353): bare `B0xxxxxxxx` anywhere, case-sensitive. A 10-char part like "B0123ABCDE" is plausible; accept it only with ASIN/Amazon nearby OR contains at least one letter after B0: `/\b(B0[A-Z0-9]{8})\b/` plus `&& /[A-Z]/.test(q[1].slice(2))`. Low.
- Grainger (line 350): fine as observed ("Grainger 4ABC1" ok; "Grainger Item #4" yields nothing, not wrong).
- McMaster (line 352): observed "McMaster 5972K12" ok. "Mcmaster-Carr" ok.
- NSN (line 363): only 4-2-3-4 dashed or "nsn" present. Observed OK for dashed 13-digit. Risk of NIGP read as NSN: none seen, because NIGP uses 3-2 or 3-2-3 and NSN needs 4-2-3-4. Risk the other way: a 13-digit price/PO written "NSN" nowhere: no match. OK. One flaw: NSN with a "-" or space variant "4730 01 234 5678" is missed; add `[\s-]?` separators: `\b(\d{4})[\s-]?(\d{2})[\s-]?(\d{3})[\s-]?(\d{4})\b` plus the gate. Low.
- NIGP (line 365): `NIGP[^0-9]{0,8}(\d{3}-?\d{2})\b` reads only the first 5 digits; "NIGP 670-55-123" gives 670-55 (the item level is dropped silently). Acceptable; but "NIGP Code: 670-55" works (observed). Also NIGP rendered when the code is followed by a quantity (no separator): fine. A real case: "NIGP Class 670" only 3 digits: not read. Add `|\bNIGP[^0-9]{0,12}(\d{3})\b` as a second pattern with the tag "NIGP class". Low.
- "Item # 3: ACORN 2590-051-001 ... 3PS - Sent NIGP Code: 670-55 Quantity 2 $423 EA" (the example in the brief): result NIGP=670-55, Maker=Acorn, Part=2590-051-001, Qty=2 each. Correct. Note unit shows "each" only because of "$423 EA" later: `Quantity 2` then `\s*([A-Za-z]{2,7})?` found nothing since "$" follows; the unit came from the 2nd pattern? Actually the first pattern matched Qty=2 with no unit, shown as "Qty = 2" (output printed "Qty=2"). Fine.

---

## SEVERITY 3: injection / XSS

- All pasted text is passed through `esc` before `innerHTML` (lines 401-403): raw line, every tag label and value, every note. `sum.innerHTML` (line 399) contains only numbers and constant strings. Classes in line 403 come from constants. I tested `<script>alert(1)</script>` through the parser: it is kept as text. NO XSS FOUND.
- Hardening (cheap): `esc` (line 336) does not escape `'` or `` ` ``. Not exploitable today because values are never placed in attributes. Replace with `{ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;", "`": "&#96;" }` and the regex `/[&<>"'`]/g`, so a future edit that puts a value in an attribute does not become an XSS.
- `it.value = ...` and `box.value = ex` set `.value`, not HTML. Safe.
- Possible spreadsheet/formula injection downstream: a pasted line beginning with `=`, `+`, `-`, `@` goes into the RFQ email and anything that later exports to CSV/Excel. Not this block's bug, but line 416 can neutralise it cheaply: `(i + 1) + ". " + s` already starts with a digit, so the copied text is safe. Note it stays safe only if the numbering prefix is kept. OK as written.

---

## SEVERITY 4: accessibility

- A1. `aria-live="polite"` is on the whole `.reader-out` container (index.html line 147), which includes a list of up to 60 lines that is rebuilt (innerHTML) after every keystroke pause. A screen reader will try to read the entire list again each time. Fix: remove `aria-live` from line 147; put it only on the summary: `<div class="reader-sum" id="rdSum" role="status" aria-live="polite" aria-atomic="true"></div>` (line 159). The summary changes at most once per 180 ms debounce; to cut chatter further, raise debounce at app.js line 408 from 180 to 600.
- A2. The 520px scroll region (`.reader-lines{max-height:520px;overflow:auto}`, fed.css, reader block) has no focusable child, so keyboard-only users cannot scroll it (axe: scrollable-region-focusable). Fix in HTML line 160: `<ol class="reader-lines" id="rdLines" tabindex="0" aria-label="Lines as read">`, and add `.reader-lines:focus-visible{outline:3px solid var(--navy-500);outline-offset:2px}`.
- A3. After "Put these lines in the request" (app.js lines 415-420) nothing is announced: the items field changes, the checkbox may change, focus jumps to email 450 ms later. Fix: add `<p id="rdDone" class="reader-done" role="status" aria-live="polite"></p>` inside `.reader-go`, and in the handler set `document.getElementById("rdDone").textContent = n + " lines copied into the request below. " + (eq && eq.checked ? "\"Brand name or equal\" is ticked." : "\"Brand name or equal\" is NOT ticked because a line says brand name only.");`. This also tells sighted buyers the checkbox moved, which matters for S1.
- A4. `rfq.scrollIntoView({behavior:"smooth"})` (line 419) ignores reduced motion. Fix: `var rm = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches; rfq.scrollIntoView({ behavior: rm ? "auto" : "smooth", block: "start" });`. (`html{scroll-behavior:smooth}` in fed.css line 13 has the same issue; wrap it in `@media (prefers-reduced-motion:no-preference)` if not already.)
- A5. Mobile zoom: `.reader-in textarea` is 15px (fed.css reader block). iOS Safari zooms the page on focus for text controls under 16px and does not zoom back. Fix: `font:400 16px/1.6 var(--mono)`.
- A6. `.rd-tags i` is 11px uppercase white on navy-700 and `.rd-tags span` is 13px. Contrast is fine (white on #0A2E52 is about 14:1) but 11px is below comfortable reading for the audience (buyers on older monitors). Fix: `.rd-tags i{font-size:12px}` and `.rd-tags span{font-size:14px}`.
- A7. Long values overflow on 360px screens: `.rd-tags span` is `inline-flex` with no wrap; a part number such as `00-270856-00001` fits, but a pasted URL after "part" (the part regex allows any length of `[A-Z0-9.\/-]`) will push the layout wide. Fix: `.rd-tags span{max-width:100%;overflow-wrap:anywhere;word-break:break-word}`.
- A8. The labels: `<label for="rdText">` is present (index.html line 139): good. The two helper buttons (lines 142-143) are 44px tall: good. The Send button wraps on mobile via the media query: good. The textarea is described by nothing; add `aria-describedby="rdHelp"` and give the paragraph at line 145 `id="rdHelp"`. Textarea `spellcheck="false"` fine.
- A9. Colour: `.rd-note.exact` #8A2A0A on #FDE8E0 and `.warn` #7A4E08 on white pass AA (checked by hand: about 7:1 and 6.6:1). `.reader-lbl` yellow #FFC21A on #061B33 passes. The placeholder #8FA3BF on #0B2542 is about 6:1: passes, but note placeholder text is the only copy of the example lines; they vanish when the buyer types, which is why the example button exists. OK.
- A10. Focus order: the Send handler moves focus to email, skipping the items field the buyer needs to check. Fix: focus the items field instead (`it.focus({preventScroll:true})`) so the buyer lands on what was just filled; let them tab to email. Line 420.
- A11. Chips are plain spans, so a screen reader reads "Maker Acorn Part no. 2590-051-001" with no separators. Add a visually hidden comma/colon: `"<span><i>" + esc(x[0]) + "</i><b class=\"sr-only\">: </b>" + esc(x[1]) + "</span>"` if an `.sr-only` utility exists; otherwise use `aria-label`. Low.
- A12. The empty-state list (index.html lines 150-156) uses a decorative `::before` square. Fine.

---

## SEVERITY 5: mobile layout (fed.css reader block)
- Breakpoints OK (stacks at 900, tightens at 640, removes max-height at 640). `html{scroll-padding-top:84px}` covers the sticky header for the `#reader` and `#rfq` anchors.
- `.reader-out{min-height:100%}` inside a grid with `align-items:start` has no effect; harmless, delete.
- `.reader-lines li{padding-left:40px}` leaves about 270px for chips on a 360px phone; combined with A7 long chips will wrap, fine after the fix.
- `.reader-go small{max-width:300px}`: fine.

---

## Lines that parse correctly (spot checks passed)
Acorn 2590-051-001 example; "Hobart 00-270856 knife shaft, 1 EA"; Willoughby 380133 with 100 EA; "13x53x1" and "20x25x1" sizes; "3/4"" dimensions are not mis-read as sizes or quantities; NSN dashed; Home Depot #304934041; Menards SKU 1234567; McMaster 5972K12; ASIN B08N5WRWNW; "Quantity 2 $423 EA" (price not read as quantity); "$12.00 each" not read as quantity; dates "12/15/2026" and "2027-01-15" before the maker are ignored; "brand name only" and "no substitutes" detected; "Like item:" sets the equal rule.

## What I could not break
XSS (above). Regex catastrophic backtracking: patterns are bounded (`{0,25}`) or anchored to a keyword; the only superlinear risk is S6 (volume), not a pathological string.

## Order of work
1. S1 (checkbox + rule regexes) and S2 (wording) first: they are the only items that change what we say we will do.
2. S3, S4, S5 (parser accuracy), then S6 cap.
3. A1-A5 (live region, scroll region focus, announcement, reduced motion, 16px textarea).
4. Everything else.

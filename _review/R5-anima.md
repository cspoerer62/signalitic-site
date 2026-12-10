# R5 review (Anima): requisition line reader
Reviewed as a busy purchasing clerk at a prison or university facilities office. Read-only; no site files changed. Reader logic checked by reading app.js and tracing the six sample lines by hand (not run in a browser).

## Verdict
The idea is right and the page is mostly honest. It makes no set-aside, dealer, past-performance or certification claim. Four things need fixing before it is called done: two real bugs that can cost her an item or misstate her brand rule, one over-promise list, and the missing reply time.

## ONE CHANGE THAT MOST RAISES THE ODDS SHE SENDS A REQUEST
Tell her when she will hear back, and make "we cannot quote this line" a normal, stated result. She has three quotes to collect by a date. Nothing in the section says how fast. Fix #3 below does this. Carl must confirm the reply time he can keep every time before it goes live; "one business day" is the proposal, "two business days" is safer for a new company.

---

## RANKED FINDINGS

### 1. BUG, loses her items: lines starting "Please", "Fill out" or "Attach" are dropped
app.js `lines()` filters them out. The result: the count is wrong and, worse, the line is not copied into the quote form. "Please quote 12 EA Hobart 00-270856 knife shaft" would vanish silently. A clerk pasting from an email hits this on the first try.
Current text (app.js):
`.filter(function (s) { return s.length > 2 && !/^(please|fill out|attach)/i.test(s); })`
Replace with:
`.filter(function (s) { return s.length > 2; })`
(If you want to ignore greeting lines, only do so for the on-screen count, never for the copy into the form.)

### 2. BUG, can state the wrong brand rule on the request
app.js sets the form's "or equal is acceptable" box to checked whenever any pasted line says "or equal", even if another line says "brand name only". The form then tells you equals are fine for the whole request, which contradicts her own line. That is the kind of mistake a prison buyer notices and a bid protest is built on.
Current text:
`var eq = f.elements.orEqual; if (eq) eq.checked = !lines().map(read).some(function (r) { return r.rule === "exact"; }) || lines().map(read).some(function (r) { return r.rule === "equal"; });`
Replace with:
`var eq = f.elements.orEqual; if (eq) eq.checked = !lines().map(read).some(function (r) { return r.rule === "exact"; });`
Effect: the box is checked only when no line says brand name only. Each line's own wording is already copied into the items box, so nothing is lost. Also change the text under the button (see #8).

### 3. OVER-PROMISE and missing reply time: the "What you get back" list
Current text:
- "A firm price per line, with a valid-through date"
- "Maker, part number and country of origin"
- "Brand name only: we quote that exact part, or tell you we cannot"
- "Or equal: the named item, plus any equal we offer, each with a spec sheet and picture"
- "Your ordering agreement or vendor form signed and returned with the quote, when your office requires one"

Problems a tiny drop-shipper cannot always meet: a firm price on every line (some parts need the supplier to confirm first); country of origin on every line (makers often do not state it); a signed vendor form "with the quote" (vendor setup takes the office days or weeks and the page above says "when your purchasing office asks"); a spec sheet and a picture for every equal (not every maker publishes both). Items 3 and 4 are fine.

Replace the whole list with:
- "A written quote that says, line by line, either a price or why we cannot quote it"
- "The price is good through the date printed on the quote"
- "Maker and part number as we read them, so you can check us. Country of origin where the maker states it; if we cannot confirm it, the quote says so"
- "Brand name only: we quote that exact part, or tell you we cannot"
- "Or equal: the item you named, plus any equal we offer, with the maker's spec sheet. We say so if we cannot get one"
- "Your vendor form, completed and returned when your office asks for it"
- "A reply within [ONE / TWO] business days of your request. [CARL TO CONFIRM THE NUMBER HE CAN KEEP]"

### 4. UNTRUE-BY-IMPLICATION: maker names listed as if we sell them
Current text (index.html, "Repair parts too" note):
"plumbing (Acorn, Willoughby, Sloan, Zurn, Chicago Faucets), food-service equipment (Hobart, Stero, Pitco, Southbend), pumps and HVAC (Bell &amp; Gossett, filters by size)."
A reader sees a list of famous makers on a vendor page and assumes we are an authorized dealer. You have no dealer status, and you said no dealer claims. Same risk in the textarea placeholder, but there it is plainly an example.
Replace the note with:
"<b>Repair parts too.</b> Facilities, kitchen and maintenance shops: send the maker and part number exactly as printed on the old part or the requisition (for example a plumbing fixture, a kitchen equipment part, a pump, or an HVAC filter by size). We are not an authorized dealer for any maker. We quote the part you name, or tell you we cannot. <a href="#reader">Paste the lines below</a>."
And add one sentence to the small print under the textarea (see #6): "Maker names are read from what you type. Seeing a name here does not mean we are an authorized dealer for that maker."

### 5. FALSE "MAKER" READBACKS: common words in the maker list
app.js MAKERS includes words that appear in ordinary lines: "Best", "Miller", "Leonard", "Taco", "Brother", "Yale", "HP", "Simplex", "Vulcan". "Best price on hose" will show a blue "Maker: Best" tag; "taco seasoning" shows "Maker: Taco". The whole point of the tool is trust that it read the line correctly. One wrong tag in front of a clerk makes her stop trusting every tag.
Fix: delete "Best", "Miller", "Leonard", "Taco", "Brother", "Yale", "HP", "Simplex" from MAKERS (they are the risky ones; keep the distinctive names). If you need Taco pumps, match "Taco" only when a part number follows within a few characters.
Also change the tag label from "Maker" to "Maker (we read)" only if you do not remove them; removal is the better fix.

### 6. PLAIN-ENGLISH: heading, intro and small print
Reading level now about grade 9 to 10 because of "requisition lines read back", "store reference", "runs in your browser".
- Eyebrow, current: "Paste it the way you wrote it" -> keep.
- Heading, current: "Your requisition lines, read back before you send them."
  Replace: "Paste your item list. Check what we understood, then send it."
- Intro, current: "Paste lines straight from a requisition, an RFQ, an email or the label on the old part. This page picks out the maker, part number, store reference, NSN, quantity and "or equal" so you can check them. It runs in your browser; nothing is sent until you press Send."
  Replace: "Paste lines from a requisition, an RFQ, an email or the label on an old part. This page shows what it found on each line: maker, part number, quantity, Home Depot or Lowe's item number, and whether the line says "brand name only" or "or equal". Fix anything it got wrong. Nothing is sent to us until you press Send on the request form."
- Small print, current: "Works with part numbers, NSNs (0000-00-000-0000), NIGP codes, Home Depot, Lowe's, Menards, Grainger, Zoro and Amazon references, and units such as EA, BX, CS and PK."
  Replace: "Reads part numbers, NSNs (0000-00-000-0000), NIGP codes, item numbers from Home Depot, Lowe's, Menards, Grainger, Zoro, McMaster-Carr and Amazon, and units such as EA, BX, CS and PK. It can miss things. Always check each line."
  (Note: McMaster-Carr is in the code but missing from the page text.)
Each replacement sentence is under about 25 words and uses no word she has to look up, except NSN and NIGP, which she knows.

### 7. NOTES: helpful, but two of them look like errors
- "No quantity found: add one, or we will ask." Helpful, not nagging. It is polite and tells her she is not blocked. Soften slightly and drop the colon:
  Current: "No quantity found: add one, or we will ask."
  Replace: "No quantity yet. Add one, or we will ask you."
- Summary line: the orange "N without a quantity" repeats the per-line note. One signal is enough. Keep the per-line note; in the summary change `noq + " without a quantity"` to `noq + " need a quantity"` and drop the `warn` colour class so it does not read as an error.
- "Brand name only" notes are styled red-brown (`.rd-note.exact` background #FDE8E0). Red tells her something is wrong with her own requirement. It is a rule, not an error. In fed.css change `.rd-note.exact{background:#FDE8E0;color:#8A2A0A}` to `.rd-note.exact{background:var(--tint);color:var(--navy-700)}`.
- "No maker, part number or store reference: a size, material or picture helps us match it." Good, keep. Change "store reference" to "item number": "No maker, part number or item number found. A size, material or picture helps us match it."
- Equal note, current: "Or equal: we quote the named item and say so if we offer an equal, with its spec sheet and picture." Replace: "Or equal: we quote the item you named. If we offer an equal, we say so and send the maker's spec sheet." (Same fix as #3, drops the "picture" promise.)
- Brand-name-only note is fine as written: "Brand name only: we quote that exact part, or tell you we cannot."

### 8. SMALL TEXT FIXES
- Button area, current: "You add your email and send it. Nothing leaves this page before that."
  Replace: "This copies your lines into the request form below. You add your email and press Send there. Nothing is sent to us before that."
  (The button label "Put these lines in the request" is fine and honest.)
- Summary, current ending: "Only the first 60 lines are shown; all are sent."
  Replace: "Only the first 60 lines are shown here; all of your lines are copied into the request." ("Sent" is wrong; nothing is sent yet, and the cap only limits what is shown.)
- Unit "CV" is mapped to "case" in UNITS and the quantity regex. "CV" is not a standard unit and "case" is a guess; remove CV. "CT" maps to "count" in UNITS but the quantity regex does not match CT or FT or LB, so "10 ft" or "24 CT" is read as no quantity. Add `CT|FT|LB` to the regex alternation (second quantity regex) or those lines will get a false "No quantity" note. This is the only place the tool will tell a clerk "no quantity" when there is one, which is the nagging case.

### 9. PLACEMENT
Right section, wrong prominence. It sits after the Illinois buyer section and before federal buyers, which is where a state or university clerk is already reading. But the only pointers to it are a small note under a "What works today" table and the fold ("The four steps"). She can easily scroll past a tool that is the fastest way to ask for a quote.
- Add a third button next to the two request buttons at the top of the Illinois block (`illi-cta`): `<a class="btn line" href="#reader">Paste your item list</a>`. I did not review the hero, so check that the top of the page does not already link to it.
- The empty-state box ("What you get back") is the most important text in the section but sits in a white card on the right, below the fold on a phone. On narrow screens (fed.css `@media max-width:900px` makes one column) the textarea comes first and the promises come after it. That is acceptable; just keep the first line of the box short.

### 10. THINGS THAT ARE FINE
- No set-aside, dealer, past-performance or certification claim anywhere in the section. The code comment says the same ("it does not claim a dealer relationship"); the page text should match (#4).
- "It runs in your browser" is true: no network calls in the reader code; it only fills the form field.
- Sample example and placeholder are realistic (includes a "Like item" Home Depot line that exercises the or-equal path). Good.
- Mobile: buttons wrap, textarea resizes, tap targets are present. Contrast in the dark input panel is fine.

## WHAT I WOULD NOT CHANGE
The structure (paste left, readback right, one button that fills the form). It is what a clerk would want: she is not asked to learn a new format.

## NOT CHECKED
Not run in a browser or tested with real requisitions. Regex behaviour traced by hand on the six sample lines (all read correctly: maker, part, qty). Hero and form sections not reviewed beyond the `orEqual` checkbox and the `items` field they receive.

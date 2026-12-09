# Signalitic item catalog

`catalog.json` lists item TYPES at the level a government buyer orders (for example "Hardwound roll towel, 8 in x 800 ft, white, 6 rolls/case"). It has no prices, no manufacturer part numbers and no NSNs. A wholesaler data feed will be merged in later through the placeholder fields below.

Regenerate: `python -X utf8 generate_catalog.py`. Check: `python -X utf8 validate.py`. The generator holds roughly 940 item types; `CAPS` limits most subcategories to a launch set. The four restroom subcategories (receptacles, accessories, sanitizer stations, feminine hygiene units) and the safety and first aid subcategories (gloves, eye and ear, head and hi-vis, respiratory, site safety, first aid, plus the new safety signs, floor marking, spill and eyewash, cut-resistant gloves and first aid kits) are uncapped: 631 item types in all. Uncapping only adds items; every earlier id is unchanged. Raise or remove a cap to publish more.

## Top level

```
{ "version", "updated", "icons": [...], "categories": [...], "items": [...] }
```

## Category

`id, name, blurb, psc[], naics[], icon, subcategories[{id, name, blurb, icon}]`, plus `on_request: true` for the medical, food service and animal lines. `psc[]` holds the config.js codes plus any extra PSC used by an item in that category.

## Item

| Field | Notes |
|---|---|
| `id` | stable slug, never reused |
| `category`, `subcategory` | ids from the category list |
| `name` | plain buyer wording |
| `specs` | object of the facts a buyer specifies (ply, roll_width_in, core_in, case_pack, color, size, material, standard...) |
| `unit` | order unit: EA, BX, CS, PK, RL, DZ, PR, ST, KT, BD, BG, GR, LB, CT, BL, BE |
| `pack` | pack text, e.g. "6 rolls/case" |
| `keywords[]` | buyer synonyms plus NSN-style nouns ("TOWEL,PAPER") |
| `psc`, `naics` | single codes |
| `lead_for[]` | audiences where the item is a good lead: `federal_card`, `campus`, `facilities`, `state_local`. An empty array means de-emphasize (copy paper, pens, standard toner: the University of Illinois prefers Office Depot and Illinois agencies buy on CMS master contracts). |

Flags, present only when set (omitted otherwise):

- `epa_cpg: true` EPA Comprehensive Procurement Guideline recycled-content item (paper towels, tissue, napkins, copy and other paper, trash bags, binders, clipboards, envelopes, pads).
- `abilityone_check: true` the AbilityOne Procurement List / SKILCRAFT commonly covers this item type, so a federal buyer must check it before buying from us. `abilityone_note: true` is set on the same items for older consumers of the file.
- `sds: true` chemical or battery; a Safety Data Sheet is needed.
- `common_brands[]` well-known national brands buyers name (generic names only).

Feed placeholders, all `null` until a feed is merged: `image, mfr, mfr_part, price, distributor_sku`.

## Icon keys

paper-towel, toilet-tissue, tissue-box, dispenser, trash-bag, spray-bottle, mop, broom, vacuum, cart, sponge, soap, toothbrush, sanitizer, coffee, paper-ream, pen, folder, binder, label, stapler, tape, notebook, envelope, toner, desk, chair, box, pallet, bubble-wrap, poly-bag, glove, glasses, ear, hard-hat, vest, mask, first-aid, bandage, battery, bulb, tube-light, flashlight, plug, wrench, hammer, screwdriver, pliers, tape-measure, ladder, cup, plate, utensils, food, paw, bone, extinguisher, sign, general

Every category and subcategory icon is in this set (listed in the `icons` array too). Some keys are defined for the front end but unused by current subcategories (broom, pallet, tube-light, bandage, extinguisher, sanitizer, and others).

## Items per category (454)

| Category | Items |
|---|---|
| janitorial | 144 |
| hygiene (Personal Hygiene & Breakroom) | 24 |
| office | 80 |
| packaging | 35 |
| safety | 46 |
| medical | 15 |
| batteries-lighting | 37 |
| tools | 50 |
| foodservice | 14 |
| animal | 9 |

## Merging a wholesaler feed

Match a feed row to a catalog item by category and spec (or by a mapping table you keep: `id` to distributor SKU), then fill the nulls. A feed can also add new items that follow the same shape.

| Feed column | Catalog field |
|---|---|
| product photo URL | `image` |
| manufacturer name | `mfr` |
| manufacturer part number | `mfr_part` |
| contract / quoted price per `unit` | `price` (store as `{ "amount": 0.00, "unit": "CS", "as_of": "YYYY-MM-DD", "source": "MSC" }`; keep the buyer-facing `unit` and `pack`) |
| distributor item number | `distributor_sku` (store as `{ "distributor": "S.P. Richards", "sku": "..." }`) |
| list of SKUs that fit one type | keep the type as the buyer-facing row and add `variants[]` of `{mfr, mfr_part, distributor_sku, image, price}` |

Keep `specs` as the source of truth for matching: a feed item matches when its width, length, ply, pack and color agree. Do not overwrite `name`, `specs` or flags from a feed without review. Never publish `price` or a brand-specific `mfr_part` until the supplier terms allow it. Re-check `abilityone_check` against the current Procurement List before quoting any flagged item to a federal buyer.

## Caveats

- Sizes are standard industry sizes from general knowledge, not from a particular manufacturer. Sheet counts for kitchen roll towels, coreless tissue and JRT diameters vary by maker; confirm against the feed before quoting.
- PSC codes outside the config.js list (6130, 6140, 6210, 6230, 6150, 8135, 8955, 8960, 8925, 4210, 9905, 6510, 7240, 5xxx hardware codes) came from general knowledge of the Federal Supply Classification and should be spot-checked.
- Toner is listed by printer brand and color set only; the buyer supplies the printer model. OEM versus remanufactured versus compatible is left to each solicitation (Buy American and TAA rules apply).

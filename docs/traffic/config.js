/* ------------------------------------------------------------------
   SIGNALITIC INC - company facts used by every page.
   Change a value here and both pages update.
   ------------------------------------------------------------------ */
window.SIGNALITIC = {
  legalName: "Signalitic Inc",
  state: "Illinois",
  location: "Mahomet, Illinois",
  city: "Mahomet, Illinois 61853",

  // Fill these in the day SAM.gov issues them. Leave "" until then.
  uei: "X3CHCA59D4G3",
  cage: "28P83",
  samActive: true,           // set true when SAM shows "Active"
  samSubmitted: "December 8, 2026",   // the day the registration was submitted
  updated: "December 10, 2026",        // shown in the footer; change it when facts change

  owner: "Carl Spoerer",     // optional: owner's name, shows only when filled
  ownerRole: "CEO",          // optional: title shown after the name
  email: "sales@signalitic.net",
  phone: "217-841-3419",     // Carl's business line (on his IPG registration, 12-10)
  // Quote and RFQ forms POST here when set (a form service URL). Empty = the form falls back to a pre-filled email.
  formEndpoint: "https://script.google.com/macros/s/AKfycbxMyR937xSlYDh7ti63Y7cp3ukWPw4lpz4gPTjUz3KyaeqnPoILyRzxt_tdfYyIei9EsA/exec",

  acceptsCards: true,        // Stripe live 2026-12-08 (Government Purchase Card)

  primaryNaics: "424130",
  // the handful of NAICS codes shown on the one-page capability statement
  csNaics: ["424130", "424120", "424690", "423840", "423850", "423610", "423710"],

  // each line's catalog: value is the category id in catalog/catalog.json (used by shop/catalog.html?cat=)
  lines: [
    { name: "Janitorial & Sanitation", icon: "bucket", page: "janitorial.html", catalog: "janitorial", naics: ["424130", "424690", "423850"], psc: ["8540", "7930", "7920", "7910"],
      items: "Toilet tissue, paper towels, trash liners, disinfectants, degreasers, floor care, mops, brooms, vacuums" },
    { name: "Personal Hygiene", icon: "drop", page: "hygiene.html", catalog: "hygiene", naics: ["424210", "424130"], psc: ["8520", "8530"],
      items: "Hand soap, sanitizer, shaving and dental items, hygiene kits, toiletries" },
    { name: "Office Supplies & Furniture", icon: "clip", page: "office.html", catalog: "office", naics: ["424120", "423210"], psc: ["7510", "7520", "7530", "7110"],
      items: "Copy paper, toner, pens, binders, labels, staplers, forms, desks, chairs, filing" },
    { name: "Packaging & Shipping", icon: "box", page: "packaging.html", catalog: "packaging", naics: ["424130", "423840"], psc: ["8105", "8115"],
      items: "Poly bags, sacks, corrugated boxes, cartons, crates, tape, stretch wrap" },
    { name: "Safety & Protective Gear", icon: "shield", page: "safety-ppe.html", catalog: "safety", naics: ["423840"], psc: ["4240", "8415", "8465"],
      items: "Nitrile gloves, eye and ear protection, hi-vis apparel, individual equipment" },
    { name: "Medical Consumables", icon: "cross", page: "medical.html", catalog: "medical", naics: ["423450", "424210"], onRequest: true, psc: ["6515", "6545"],
      items: "Exam gloves, bandages, wipes, first aid kits and refills, non-prescription clinic supplies" },
    { name: "Batteries & Lighting", icon: "battery", page: "batteries-lighting.html", catalog: "batteries-lighting", naics: ["423610", "423690"], psc: ["6135", "6240"],
      items: "AA, AAA, C, D, 9V and lithium cells, LED lamps, tubes and bulbs" },
    { name: "Tools & Hardware", icon: "wrench", page: "tools-hardware.html", catalog: "tools", naics: ["423710", "423840"], psc: ["5120"],
      items: "Wrenches, pliers, hammers, screwdrivers, tool sets, shop consumables" },
    { name: "Food Service & Subsistence", icon: "cup", page: "food-service.html", catalog: "foodservice", naics: ["424410", "424490"], onRequest: true, psc: ["7350", "7210", "8915", "8940"],
      items: "Disposable tableware, cups, cutlery, linens, shelf-stable foods, produce, specialty diet items" },
    { name: "Animal Care & Feed", icon: "paw", page: "animal-care.html", catalog: "animal", naics: ["424910"], onRequest: true, psc: ["8710"],
      items: "Working-dog food and treats, forage, feed, kennel supplies" }
  ],

  psc: [
    ["8540", "Toiletry Paper Products"],
    ["8520", "Toilet Soap, Shaving Preparations, and Dentifrices"],
    ["8530", "Personal Toiletry Articles"],
    ["7930", "Cleaning and Polishing Compounds and Preparations"],
    ["7920", "Brooms, Brushes, Mops, and Sponges"],
    ["7910", "Floor Polishers and Vacuum Cleaning Equipment"],
    ["7510", "Office Supplies"],
    ["7520", "Office Devices and Accessories"],
    ["7530", "Stationery and Record Forms"],
    ["7110", "Office Furniture"],
    ["8105", "Bags and Sacks"],
    ["8115", "Boxes, Cartons, and Crates"],
    ["4240", "Safety and Rescue Equipment"],
    ["8415", "Clothing, Special Purpose"],
    ["8465", "Individual Equipment"],
    ["6515", "Medical and Surgical Instruments, Equipment, and Supplies"],
    ["6545", "Replenishable Field Medical Sets, Kits, and Outfits"],
    ["6135", "Batteries, Nonrechargeable"],
    ["6240", "Electric Lamps"],
    ["5120", "Hand Tools, Nonedged, Nonpowered"],
    ["7350", "Tableware"],
    ["7210", "Household Furnishings"],
    ["8915", "Fruits and Vegetables"],
    ["8940", "Special Dietary Foods and Food Specialty Preparations"],
    ["8710", "Forage and Feed"]
  ],

  naics: [
    ["424130", "Industrial and Personal Service Paper Merchant Wholesalers"],
    ["424110", "Printing and Writing Paper Merchant Wholesalers"],
    ["424120", "Stationery and Office Supplies Merchant Wholesalers"],
    ["424210", "Drugs and Druggists' Sundries Merchant Wholesalers"],
    ["424310", "Piece Goods, Notions, and Other Dry Goods Merchant Wholesalers"],
    ["424340", "Footwear Merchant Wholesalers"],
    ["424350", "Clothing and Clothing Accessories Merchant Wholesalers"],
    ["424410", "General Line Grocery Merchant Wholesalers"],
    ["424420", "Packaged Frozen Food Merchant Wholesalers"],
    ["424430", "Dairy Product (except Dried or Canned) Merchant Wholesalers"],
    ["424440", "Poultry and Poultry Product Merchant Wholesalers"],
    ["424450", "Confectionery Merchant Wholesalers"],
    ["424460", "Fish and Seafood Merchant Wholesalers"],
    ["424470", "Meat and Meat Product Merchant Wholesalers"],
    ["424480", "Fresh Fruit and Vegetable Merchant Wholesalers"],
    ["424490", "Other Grocery and Related Products Merchant Wholesalers"],
    ["424610", "Plastics Materials and Basic Forms and Shapes Merchant Wholesalers"],
    ["424690", "Other Chemical and Allied Products Merchant Wholesalers"],
    ["424720", "Petroleum and Petroleum Products Merchant Wholesalers (except Bulk Stations and Terminals)"],
    ["424910", "Farm Supplies Merchant Wholesalers"],
    ["424920", "Book, Periodical, and Newspaper Merchant Wholesalers"],
    ["424930", "Flower, Nursery Stock, and Florists' Supplies Merchant Wholesalers"],
    ["424950", "Paint, Varnish, and Supplies Merchant Wholesalers"],
    ["424990", "Other Miscellaneous Nondurable Goods Merchant Wholesalers"],
    ["423120", "Motor Vehicle Supplies and New Parts Merchant Wholesalers"],
    ["423130", "Tire and Tube Merchant Wholesalers"],
    ["423210", "Furniture Merchant Wholesalers"],
    ["423220", "Home Furnishing Merchant Wholesalers"],
    ["423310", "Lumber, Plywood, Millwork, and Wood Panel Merchant Wholesalers"],
    ["423320", "Brick, Stone, and Related Construction Material Merchant Wholesalers"],
    ["423330", "Roofing, Siding, and Insulation Material Merchant Wholesalers"],
    ["423390", "Other Construction Material Merchant Wholesalers"],
    ["423410", "Photographic Equipment and Supplies Merchant Wholesalers"],
    ["423420", "Office Equipment Merchant Wholesalers"],
    ["423430", "Computer and Computer Peripheral Equipment and Software Merchant Wholesalers"],
    ["423440", "Other Commercial Equipment Merchant Wholesalers"],
    ["423450", "Medical, Dental, and Hospital Equipment and Supplies Merchant Wholesalers"],
    ["423460", "Ophthalmic Goods Merchant Wholesalers"],
    ["423490", "Other Professional Equipment and Supplies Merchant Wholesalers"],
    ["423510", "Metal Service Centers and Other Metal Merchant Wholesalers"],
    ["423610", "Electrical Apparatus and Equipment, Wiring Supplies, and Related Equipment Merchant Wholesalers"],
    ["423620", "Household Appliances, Electric Housewares, and Consumer Electronics Merchant Wholesalers"],
    ["423690", "Other Electronic Parts and Equipment Merchant Wholesalers"],
    ["423710", "Hardware Merchant Wholesalers"],
    ["423720", "Plumbing and Heating Equipment and Supplies (Hydronics) Merchant Wholesalers"],
    ["423730", "Warm Air Heating and Air-Conditioning Equipment and Supplies Merchant Wholesalers"],
    ["423740", "Refrigeration Equipment and Supplies Merchant Wholesalers"],
    ["423810", "Construction and Mining (except Oil Well) Machinery and Equipment Merchant Wholesalers"],
    ["423820", "Farm and Garden Machinery and Equipment Merchant Wholesalers"],
    ["423830", "Industrial Machinery and Equipment Merchant Wholesalers"],
    ["423840", "Industrial Supplies Merchant Wholesalers"],
    ["423850", "Service Establishment Equipment and Supplies Merchant Wholesalers"],
    ["423860", "Transportation Equipment and Supplies (except Motor Vehicle) Merchant Wholesalers"],
    ["423910", "Sporting and Recreational Goods and Supplies Merchant Wholesalers"],
    ["423920", "Toy and Hobby Goods and Supplies Merchant Wholesalers"],
    ["423990", "Other Miscellaneous Durable Goods Merchant Wholesalers"]
  ]
};

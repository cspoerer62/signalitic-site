"""Traffic-calming sector site (radar speed signs etc.), served at https://signalitic.net/traffic/

Run:  python gen_traffic.py      -> writes ../../docs/traffic/*.html (CSS inlined) and copies config.js.
Standalone: it is not part of sites.py (that file is built around the catalog-driven sector stores).
Company facts (UEI, CAGE, SAM status, phone, form endpoint) come from config.js at page load; nothing is hardcoded here
except the contact block Carl specified. No prices anywhere. Radarsign is the manufacturer; we supply, quote and support.
"""
import io, os, math, shutil, datetime

here = os.path.dirname(os.path.abspath(__file__))
site_root = os.path.abspath(os.path.join(here, "..", ".."))
OUT = os.path.join(site_root, "docs", "traffic")
BASE = "https://signalitic.net/traffic/"
CSS = io.open(os.path.join(here, "style.css"), encoding="utf-8").read()

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Barlow:wght@400;500;600;700&family=Big+Shoulders+Display:wght@700;800;900&family=DM+Mono:wght@400;500&display=swap" rel="stylesheet">')
FAV = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Crect width='40' height='40' rx='8' fill='%23121417'/%3E"
       "%3Cpath d='M20 5l15 15-15 15L5 20z' fill='%23FFC20E'/%3E%3Cpath d='M13 22a9 9 0 0 1 14 0M16 18a5 5 0 0 1 8 0' fill='none' stroke='%23121417' stroke-width='3'/%3E%3C/svg%3E")

# ---------------------------------------------------------------- drawings (our own SVG; not manufacturer imagery)
_n = [0]


def uid():
    _n[0] += 1
    return "u%d" % _n[0]


def sign_svg(digits="35", solar=False, label="YOUR SPEED", cls="", live=False):
    i = uid()
    top = -34 if solar else 0
    panel = ('<g><polygon points="44,-30 156,-30 172,-6 28,-6" fill="#1d3a5f" stroke="#0b1422" stroke-width="3"/>'
             '<path d="M62 -30l-6 24M100 -30v24M138 -30l6 24M36 -18h128" stroke="#4d7bb0" stroke-width="1.4"/><path d="M100 -6v10" stroke="#0b1422" stroke-width="6"/></g>') if solar else ""
    return ('<svg class="%s" viewBox="0 %d 200 %d" role="img" aria-label="Illustration of a radar speed sign on a pole" xmlns="http://www.w3.org/2000/svg">'
            '<defs><pattern id="%s" width="5" height="5" patternUnits="userSpaceOnUse"><circle cx="2.5" cy="2.5" r="1.7" fill="#000" opacity=".72"/></pattern></defs>'
            '<rect x="92" y="150" width="16" height="150" fill="#8a929c"/><rect x="92" y="150" width="6" height="150" fill="#aab1ba"/><rect x="80" y="292" width="40" height="8" fill="#5d646d"/>%s'
            '<rect x="22" y="8" width="156" height="150" rx="9" fill="#FFC20E" stroke="#0e0f11" stroke-width="5"/>'
            '<text x="100" y="42" text-anchor="middle" font-family="Big Shoulders Display,Arial Narrow,sans-serif" font-weight="800" font-size="26" letter-spacing="1.5" fill="#0e0f11">%s</text>'
            '<rect x="36" y="54" width="128" height="92" rx="4" fill="#0a0a0b"/>'
            '<text %s x="100" y="130" text-anchor="middle" font-family="DM Mono,Consolas,monospace" font-weight="500" font-size="78" fill="#FF9A1F" style="filter:drop-shadow(0 0 6px rgba(255,154,31,.7))">%s</text>'
            '<rect x="36" y="54" width="128" height="92" rx="4" fill="url(#%s)"/></svg>'
            % (cls, top, 300 - top, i, panel, label, 'id="liveDigits"' if live else "", digits, i))


def beacon_svg():
    return ('<svg viewBox="0 -10 200 310" role="img" aria-label="Illustration of a school zone sign with two flashing beacons" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="92" y="110" width="16" height="190" fill="#8a929c"/><rect x="80" y="292" width="40" height="8" fill="#5d646d"/>'
            '<g stroke="#FFC20E" stroke-width="3" stroke-linecap="round"><path d="M28 14l-12-6M26 30l-14 2M172 14l12-6M174 30l14 2M56 -2l-4-10M144 -2l4-10"/></g>'
            '<circle cx="50" cy="18" r="17" fill="#FFB000" stroke="#0e0f11" stroke-width="4"/><circle cx="150" cy="18" r="17" fill="#FFB000" stroke="#0e0f11" stroke-width="4"/>'
            '<path d="M50 35v20M150 35v20M50 55h100" stroke="#0e0f11" stroke-width="5"/>'
            '<polygon points="100,62 168,112 146,196 54,196 32,112" fill="#C9E21B" stroke="#0e0f11" stroke-width="5" stroke-linejoin="round"/>'
            '<g fill="#0e0f11"><circle cx="82" cy="104" r="8"/><circle cx="118" cy="110" r="7"/><path d="M82 114l-8 30h8v22h6v-22h8l-4-30zM118 119l-6 26h6v21h5v-21h6l-3-26z"/></g></svg>')


def rrfb_svg():
    return ('<svg viewBox="0 -10 200 310" role="img" aria-label="Illustration of a crosswalk sign with a flashing light bar and push button" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="92" y="60" width="16" height="240" fill="#8a929c"/><rect x="80" y="292" width="40" height="8" fill="#5d646d"/>'
            '<polygon points="100,-6 170,64 100,134 30,64" fill="#C9E21B" stroke="#0e0f11" stroke-width="5" stroke-linejoin="round"/>'
            '<g fill="#0e0f11"><circle cx="100" cy="30" r="8"/><path d="M92 42h16l6 22-8 4 6 26h-6l-6-22-6 22h-6l6-26-8-4z"/></g>'
            '<rect x="42" y="140" width="116" height="22" rx="5" fill="#15171a" stroke="#0e0f11" stroke-width="3"/>'
            '<ellipse cx="72" cy="151" rx="15" ry="6" fill="#FFB000"/><ellipse cx="128" cy="151" rx="15" ry="6" fill="#FFB000"/>'
            '<g stroke="#FFC20E" stroke-width="3" stroke-linecap="round"><path d="M50 134l-8-8M72 130v-9M128 130v-9M150 134l8-8"/></g>'
            '<rect x="112" y="200" width="34" height="44" rx="4" fill="#d7dce2" stroke="#0e0f11" stroke-width="3"/><circle cx="129" cy="222" r="9" fill="#FFC20E" stroke="#0e0f11" stroke-width="3"/></svg>')


def stop_svg():
    pts = " ".join("%.1f,%.1f" % (100 + 84 * math.cos(math.radians(22.5 + 45 * k)), 100 + 84 * math.sin(math.radians(22.5 + 45 * k))) for k in range(8))
    dots = "".join('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#fff" stroke="#fff"/>' % (100 + 72 * math.cos(math.radians(22.5 + 45 * k + 22.5)), 100 + 72 * math.sin(math.radians(22.5 + 45 * k + 22.5))) for k in range(8))
    return ('<svg viewBox="0 -10 200 310" role="img" aria-label="Illustration of a flashing STOP sign on a post" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="93" y="150" width="14" height="150" fill="#8a929c"/><rect x="80" y="292" width="40" height="8" fill="#5d646d"/>'
            '<polygon points="%s" fill="#D2231A" stroke="#fff" stroke-width="6"/><polygon points="%s" fill="none" stroke="#0e0f11" stroke-width="3" transform="translate(100 100) scale(1.05) translate(-100 -100)"/>%s'
            '<text x="100" y="124" text-anchor="middle" font-family="Big Shoulders Display,Arial Narrow,sans-serif" font-weight="900" font-size="70" fill="#fff">STOP</text></svg>' % (pts, pts, dots))


def chev_svg():
    return ('<svg viewBox="0 -10 200 310" role="img" aria-label="Illustration of a chevron curve sign" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="93" y="150" width="14" height="150" fill="#8a929c"/><rect x="80" y="292" width="40" height="8" fill="#5d646d"/>'
            '<rect x="45" y="6" width="110" height="150" rx="5" fill="#FFC20E" stroke="#0e0f11" stroke-width="5"/>'
            '<polyline points="72,42 126,81 72,120" fill="none" stroke="#0e0f11" stroke-width="22" stroke-linejoin="miter"/>'
            '<g fill="#fff" stroke="#e08a00" stroke-width="2"><circle cx="58" cy="20" r="5"/><circle cx="142" cy="20" r="5"/><circle cx="58" cy="142" r="5"/><circle cx="142" cy="142" r="5"/></g></svg>')


def pole_svg():
    return ('<svg viewBox="0 0 220 300" role="img" aria-label="Illustration of a pole with a base plate and breakaway joint" xmlns="http://www.w3.org/2000/svg">'
            '<rect x="102" y="20" width="16" height="250" fill="#8a929c"/><rect x="102" y="20" width="6" height="250" fill="#aab1ba"/>'
            '<rect x="70" y="30" width="80" height="54" rx="5" fill="#FFC20E" stroke="#0e0f11" stroke-width="4"/>'
            '<rect x="96" y="212" width="28" height="16" fill="#3b4048" stroke="#0e0f11" stroke-width="2"/>'
            '<rect x="70" y="262" width="80" height="12" fill="#5d646d"/><rect x="84" y="274" width="52" height="26" fill="#9a8f78"/>'
            '<g stroke="#FFC20E" stroke-width="2" fill="none"><path d="M170 220h-38M170 268h-60"/></g>'
            '<g font-family="DM Mono,monospace" font-size="10" fill="#FFC20E"><text x="172" y="218">joint</text><text x="172" y="266">base</text></g></svg>')


def mark(sz=38):
    return ('<svg width="%d" height="%d" viewBox="0 0 40 40" aria-hidden="true"><path d="M20 3l17 17-17 17L3 20z" fill="#FFC20E"/>'
            '<path d="M12 22a11 11 0 0 1 16 0M15.5 18a6 6 0 0 1 9 0" fill="none" stroke="#121417" stroke-width="3.2" stroke-linecap="round"/><circle cx="20" cy="26" r="2.2" fill="#121417"/></svg>' % (sz, sz))


# ---------------------------------------------------------------- data (specs from the Radarsign catalog V26.01; no prices)
RADAR = [
    ("TC-400", "Portable Powerhouse", "Battery or AC", "11 in", "400 ft", "Super-bright amber LED", "Battery 40 lb / AC 20 lb", "Yes", "N/A", "Optional", "Optional", "N/A", "Optional"),
    ("TC-600", "Built to endure", "Solar or AC", "13 in", "600 ft", "Full matrix", "Solar 67 lb / AC 49 lb", "Yes", "Optional", "Optional", "Optional", "Optional", "Optional"),
    ("TC-800", "Command attention", "Solar or AC", "15 in", "800 ft", "Full matrix", "Solar 83 lb / AC 49 lb", "Yes", "Optional", "Optional", "Optional", "Optional", "Optional"),
    ("TC-1100", "Larger presence", "Solar or AC", "18 in", "1100 ft", "Full matrix", "Solar 83 lb / AC 49 lb (as printed)", "Yes", "Optional", "Optional", "Optional", "Optional", "Optional"),
]
RADAR_ROWS = ["Power", "Digit height", "Digit visibility", "LED display", "Weight", "WiFi", "Cellular", "Advanced scheduler", "StreetSmart data", "Custom messaging", "Strobes"]


def radar_table():
    h = "<thead><tr><th></th>" + "".join("<th>%s</th>" % r[0] for r in RADAR) + "</tr></thead>"
    idx = [2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    b = "".join("<tr><th>%s</th>%s</tr>" % (RADAR_ROWS[k], "".join("<td>%s</td>" % r[i] for r in RADAR)) for k, i in enumerate(idx))
    b += "<tr><th>Every model</th><td colspan=4>Stealth mode, Possum Switch, Beamtech Bashplate. MUTCD 11th Edition, as stated in the Radarsign catalog.</td></tr>"
    return '<div class="tw"><table>%s<tbody>%s</tbody></table></div><p class="src" style="margin-top:10px">Source: Radarsign Product Catalog V26.01. The manufacturer can change specs; your written quote lists what ships.</p>' % (h, b)


def other_table():
    rows = [
        ("School-zone flashing beacon (single or dual)", "Solar or AC", "12 in or 8 in lens", "Amber, 5 W, 60 flashes a minute, calendar scheduling, front, top or side mount. Equipment cabinet included.", "MUTCD 11th Ed."),
        ("Beacon bundle (beacons + radar sign)", "Solar or AC", "As above", "Beacons, a radar speed sign and a speed limit sign. Equipment cabinet included.", "MUTCD 11th Ed."),
        ("Integrated beacon system", "Solar or AC", "As above", "Beacons, radar sign and speed limit sign. No equipment cabinet needed.", "MUTCD 11th Ed."),
        ("CrossCommand RRFB crosswalk system", "Solar, AC or battery", "Light bar 24 x 5.125 in; 2 in, 3.5 in or 4.5 in pole", "Radar to 1200 ft, 5 to 127 mph (data only). Walk countdown panels. 3 in ADA push button. Wireless pairing within 150 ft. WiFi; cellular optional.", "MUTCD 11th Ed. Buy America (BABA) compliant, American manufacturing, as stated in the catalog."),
        ("Solar flashing STOP (R1-1)", "Solar, 20 W", "30 in or 36 in", "16 red LEDs, 50 flashes a minute, auto dimming. Up to 14 days backup.", "MUTCD 11th Ed."),
        ("Solar flashing chevrons (W1-8)", "Solar, 20 W", "24 x 30 in or 30 x 36 in", "10 yellow LEDs, flash together or in sequence, auto dimming. Up to 14 days backup.", "MUTCD 11th Ed."),
        ("Solar flashing pedestrian crossing (W11-2)", "Solar, 20 W", "30 in or 36 in", "8 yellow LEDs, 50 flashes a minute, auto dimming.", "MUTCD 11th Ed."),
        ("Solar flashing school crossing (S1-1)", "Solar, 20 W", "30 in or 36 in", "Fluorescent yellow-green sheeting, 10 yellow LEDs, auto dimming.", "MUTCD 11th Ed."),
    ]
    b = "".join("<tr><th>%s</th>%s</tr>" % (r[0], "".join("<td>%s</td>" % c for c in r[1:])) for r in rows)
    return ('<div class="tw"><table><thead><tr><th>Product</th><th>Power</th><th>Size</th><th>Key specs</th><th>Standards, as the catalog states</th></tr></thead><tbody>%s</tbody></table></div>'
            '<p class="src" style="margin-top:10px">Source: Radarsign Product Catalog V26.01. The catalog states Buy America only for the CrossCommand RRFB. For any other product we ask the manufacturer in writing and put the answer on your quote.</p>' % b)


# ---------------------------------------------------------------- shared pieces
PAGES = [("index.html", "Home"), ("speed-signs.html", "Speed signs"), ("school-zone.html", "School zones"), ("crosswalks.html", "Crosswalks"),
         ("flashing-signs.html", "Flashing signs"), ("poles-mounting.html", "Poles"), ("compare.html", "Compare"), ("which-sign.html", "Which sign?"),
         ("funding.html", "Funding"), ("data.html", "Data"), ("faq.html", "FAQ")]


def head(title, desc, page):
    url = BASE + ("" if page == "index.html" else page)
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>%s</title><meta name="description" content="%s"><link rel="canonical" href="%s"><meta name="theme-color" content="#121417">'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s"><meta property="og:type" content="website">'
            '<link rel="icon" href="%s">%s<style>%s</style></head><body>' % (title, desc, url, title, desc, FAV, FONTS, CSS))


def header(cur):
    nav = "".join('<a href="%s"%s>%s</a>' % (p, ' aria-current="page"' if p == cur else "", t) for p, t in PAGES)
    return ('<header class="top"><div class="wrap"><a class="logo" href="./">%s<span>Signalitic Traffic<small>RADAR SPEED SIGNS &amp; TRAFFIC CALMING</small></span></a>'
            '<a class="btn sm" href="quote.html">Request a quote</a></div><nav class="main" aria-label="Site"><div class="wrap">%s</div></nav></header>'
            '<div class="mfr">Manufactured by <b>Radarsign</b>, Alpharetta, Georgia &middot; Supplied, quoted and supported by Signalitic Inc</div>' % (mark(), nav))


FOOT = ('<footer><div class="wrap"><div class="cols"><div><h3>Signalitic Inc</h3>'
        '<p><b>Carl Spoerer, CEO</b><br>477 County Road 2500 N<br>Mahomet, IL 61853<br>'
        '<a href="tel:2178413419" data-f="phoneLink">217-841-3419</a><br><a href="mailto:carl@signalitic.net">carl@signalitic.net</a></p>'
        '<p class="src">SAM.gov UEI <span data-f="uei">X3CHCA59D4G3</span> &middot; CAGE <span data-f="cage">28P83</span> &middot; <span data-f="samShort">Active</span></p></div>'
        '<div><h3>Products</h3><ul><li><a href="speed-signs.html">Radar speed signs</a></li><li><a href="school-zone.html">School-zone beacons</a></li><li><a href="crosswalks.html">Crosswalk RRFB</a></li>'
        '<li><a href="flashing-signs.html">Flashing STOP and warning signs</a></li><li><a href="poles-mounting.html">Poles and mounting</a></li><li><a href="compare.html">Spec comparison</a></li></ul></div>'
        '<div><h3>Help</h3><ul><li><a href="which-sign.html">Which sign fits my street?</a></li><li><a href="funding.html">Funding help</a></li><li><a href="data.html">Data and reports</a></li><li><a href="faq.html">Buyer FAQ</a></li>'
        '<li><a href="quote.html">Request a quote</a></li><li><a href="https://signalitic.net/">Signalitic Inc home</a></li></ul></div></div>'
        '<p class="src" style="margin-top:26px">Radar speed signs, beacons, RRFB and flashing signs are manufactured by Radarsign, Alpharetta, Georgia. Signalitic Inc supplies, quotes and supports them. '
        'Product names and specifications come from the manufacturer\'s published catalog. Signalitic Inc does not manufacture these products. Radarsign, CrossCommand, StreetSmart and the other product names belong to their owners and are used here only to identify the manufacturer\'s products. Signalitic Inc is a reseller, not the manufacturer. No prices are posted: request a quote, answered within 1 business day.</p></div></footer>')

SCRIPT_COMMON = r'''
(function(){
var C=window.SIGNALITIC||{},$=function(s,r){return(r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
function set(k,f){$$('[data-f="'+k+'"]').forEach(f)}
set("uei",function(e){if(C.uei)e.textContent=C.uei});set("cage",function(e){if(C.cage)e.textContent=C.cage});
set("samShort",function(e){e.textContent=C.samActive?"SAM.gov registration active":"SAM.gov registration submitted"});
set("phoneLink",function(e){if(C.phone){e.textContent=C.phone;e.href="tel:"+C.phone.replace(/\D/g,"")}});
var form=$("#qForm");if(!form)return;
var qs={};(location.search||"").replace(/^\?/,"").split("&").forEach(function(kv){var a=kv.split("=");if(a[0]){try{qs[a[0]]=decodeURIComponent((a[1]||"").replace(/\+/g," "))}catch(e){}}});
if(qs.item&&form.elements.item){var s=form.elements.item,ok=false;$$("option",s).forEach(function(o){if(o.value===qs.item||o.text===qs.item){s.value=o.value;ok=true}});if(!ok&&form.elements.notes)form.elements.notes.value=qs.item+": "}
if(qs.notes&&form.elements.notes)form.elements.notes.value=qs.notes;
var msg=$("#qMsg"),btn=form.querySelector("button[type=submit]"),sending=false;
function say(t,bad){msg.textContent=t;msg.className=bad?"err":""}
function v(n){var e=form.elements[n];return e?(e.value||"").trim():""}
form.addEventListener("submit",function(ev){ev.preventDefault();if(sending)return;
 if(!v("item")&&!v("notes")){say("Pick a product or tell us what you need.",true);return}
 if(!v("name")||(!v("email")&&!v("phone"))){say("Add your name and an email or phone so we can answer.",true);return}
 var d=new Date(),p=function(n){return("0"+n).slice(-2)},ref="TRF-"+String(d.getFullYear()).slice(-2)+p(d.getMonth()+1)+p(d.getDate())+"-"+Math.random().toString(36).slice(2,6).toUpperCase();
 var rows=[["Reference",ref],["I am a",v("who")],["Agency",v("agency")],["Product",v("item")],["Quantity",v("qty")],["Power",v("power")],["Mount",v("mount")],["Funding",v("fund")],["Needed by",v("due")],["State and ZIP",v("zip")],["Notes","\n"+v("notes")],["Name and title",v("name")],["Email",v("email")],["Phone",v("phone")]];
 var subject="Traffic RFQ "+ref+(v("agency")?" - "+v("agency"):""),body=rows.map(function(r){return r[0]+": "+r[1]}).join("\n"),to="carl@signalitic.net";
 function toMail(){$("#qFall").hidden=false;$("#qText").value="To: "+to+"\nSubject: "+subject+"\n\n"+body;say("We could not confirm delivery. Your email program will open with the request filled in. Press Send there, or call "+(C.phone||"217-841-3419")+" and give reference "+ref+".",true);location.href="mailto:"+to+"?subject="+encodeURIComponent(subject)+"&body="+encodeURIComponent(body)}
 if(!C.formEndpoint||!window.fetch){toMail();return}
 var data={};rows.forEach(function(r){data[r[0]]=String(r[1]).trim()});data._subject=subject;data._template="table";data._captcha="false";if(v("email")){data._replyto=v("email");data.email=v("email")}
 if(v("website_hp"))return toMail();
 sending=true;btn.disabled=true;say("Sending. This can take up to a minute. Keep this page open.");
 var done=false,t=setTimeout(function(){if(!done){done=true;sending=false;btn.disabled=false;toMail()}},60000);
 fetch(C.formEndpoint,{method:"POST",headers:/script\.google\.com/.test(C.formEndpoint)?{"Content-Type":"text/plain;charset=utf-8"}:{"Content-Type":"application/json","Accept":"application/json"},body:JSON.stringify(data)})
 .then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){if(!j||j.ok===false||!(j.ok||String(j.success)==="true"))throw 0;if(done)return;done=true;clearTimeout(t);$("#qRef").textContent=ref;form.hidden=true;$("#qDone").hidden=false;$("#qDone").focus()})
 .catch(function(){if(done)return;done=true;clearTimeout(t);sending=false;btn.disabled=false;toMail()});
});
var cp=$("#qCopy");if(cp)cp.addEventListener("click",function(){var t=$("#qText");t.select();try{document.execCommand("copy");cp.textContent="Copied"}catch(e){}});
})();
'''


def quote_form():
    prods = ["", "TC-400 radar speed sign (battery or AC)", "TC-600 radar speed sign (solar or AC)", "TC-800 radar speed sign (solar or AC)", "TC-1100 radar speed sign (solar or AC)",
             "School-zone flashing beacons (stand-alone)", "Beacon bundle (beacons + radar sign)", "Integrated beacon system", "CrossCommand RRFB crosswalk system",
             "Solar flashing STOP sign", "Solar flashing chevrons", "Solar flashing pedestrian crossing sign", "Solar flashing school crossing sign", "Poles, posts and mounting",
             "A mix, or not sure yet"]
    po = "".join('<option value="%s">%s</option>' % (p, p or "Select") for p in prods)
    who = "".join("<option>%s</option>" % w for w in ["", "City or village public works", "County highway department", "Police department", "School district", "College or university campus", "Park district", "Township or road district", "Engineer or consultant", "Other"])
    who = who.replace("<option></option>", '<option value="">Select</option>')
    return ('''<form class="qform" id="qForm" novalidate>
<div><label for="q-who">I am with</label><select id="q-who" name="who">%s</select></div>
<div><label for="q-agency">Agency or organization</label><input id="q-agency" name="agency" autocomplete="organization"></div>
<div class="wide"><label for="q-item">What do you need?</label><select id="q-item" name="item">%s</select></div>
<div><label for="q-qty">How many?</label><input id="q-qty" name="qty" inputmode="numeric" placeholder="e.g. 4"></div>
<div><label for="q-power">Power</label><select id="q-power" name="power"><option value="">Not sure</option><option>Solar</option><option>AC (power at the pole)</option><option>Battery (portable)</option></select></div>
<div><label for="q-mount">Mounting</label><select id="q-mount" name="mount"><option value="">Not sure</option><option>New pole</option><option>Existing pole or post</option><option>Portable, moved by crew</option></select></div>
<div><label for="q-fund">Paying with</label><select id="q-fund" name="fund"><option value="">Not sure yet</option><option>Local budget</option><option>Grant (applied or planned)</option><option>Grant (awarded)</option><option>Police or other special fund</option></select></div>
<div><label for="q-zip">State and ZIP of the site</label><input id="q-zip" name="zip" placeholder="IL 61853" autocomplete="postal-code"></div>
<div><label for="q-due">Need by (optional)</label><input id="q-due" name="due" type="date"></div>
<div class="wide"><label for="q-notes">Street, speed limit, school or crosswalk, anything else</label><textarea id="q-notes" name="notes" rows="4" placeholder="e.g. 25 mph street next to an elementary school, power at the pole, two signs facing each way"></textarea></div>
<div><label for="q-name">Your name and title</label><input id="q-name" name="name" autocomplete="name"></div>
<div><label for="q-email">Email</label><input id="q-email" name="email" type="email" autocomplete="email"></div>
<div><label for="q-phone">Phone (optional)</label><input id="q-phone" name="phone" type="tel" autocomplete="tel"></div>
<div class="hp" aria-hidden="true"><label>Leave empty<input name="website_hp" tabindex="-1" autocomplete="off"></label></div>
<div class="wide"><small id="qMsg" role="status">We answer within 1 business day. No prices are posted because each quote is built for your site.</small></div>
<div class="wide"><button class="btn" type="submit">Send quote request</button></div>
<div class="wide" id="qFall" hidden><p><b>Send it yourself.</b> Copy this text and email it to <a href="mailto:carl@signalitic.net">carl@signalitic.net</a>.</p><textarea id="qText" rows="8" readonly style="width:100%%" aria-label="Quote text to copy"></textarea><p><button type="button" class="btn sm" id="qCopy">Copy text</button></p></div>
</form>
<div class="done" id="qDone" tabindex="-1" hidden><h3>Request received</h3><p>Reference <b id="qRef"></b>. Carl Spoerer will answer within 1 business day. Questions sooner: <a href="tel:2178413419" style="color:#fff">217-841-3419</a>.</p></div>''' % (who, po))


def band(text="Tell us the street. We send the quote.", btn="Request a quote", href="quote.html"):
    return '<div class="band"><div class="wrap"><h2>%s</h2><a class="btn" href="%s">%s</a></div></div>' % (text, href, btn)


def page(fn, title, desc, body, script=""):
    html = head(title, desc, fn) + header(fn) + body + FOOT + '<script src="config.js"></script><script>' + SCRIPT_COMMON + script + '</script></body></html>'
    io.open(os.path.join(OUT, fn), "w", encoding="utf-8", newline="\n").write(html)
    print("wrote", fn, len(html))


def phead(crumb, h1, lede):
    return '<div class="page-head"><div class="wrap"><div class="crumb"><a href="./">Traffic</a> / %s</div><h1>%s</h1><p class="lede">%s</p></div></div>' % (crumb, h1, lede)


def exit_(n, t):
    return '<div class="exit"><b>%s</b> %s</div>' % (n, t)


def pcard(href, art, title, text, tags):
    return '<a class="card rv" href="%s"><div class="art">%s</div><div class="body"><div>%s</div><h3>%s</h3><p>%s</p><span class="more">See details</span></div></a>' % (
        href, art, "".join('<span class="tag">%s</span>' % t for t in tags), title, text)


def qlink(item):
    return "quote.html?item=" + item.replace(" ", "+")


# ---------------------------------------------------------------- pages
def build():
    os.makedirs(OUT, exist_ok=True)
    shutil.copyfile(os.path.join(site_root, "config.js"), os.path.join(OUT, "config.js"))

    # HOME
    hero_js = r'''
(function(){var el=document.getElementById("liveDigits");if(!el)return;var seq=[44,41,38,36,33,30,27,25],i=0;
if(window.matchMedia&&matchMedia("(prefers-reduced-motion:reduce)").matches){el.textContent="25";return}
function tick(){el.textContent=seq[i];el.style.fill=seq[i]>25?"#FF9A1F":"#3DDC84";i=(i+1)%seq.length;setTimeout(tick,i===0?2400:850)}tick()})();
'''
    home = ('<section class="hero"><div class="wrap"><div class="rv"><span class="exit" style="background:#fff;color:var(--ink);outline-color:#fff;border-color:var(--ink)"><b>25</b> speed limit</span>'
            '<h1>Slow the street.<br><em>Show every driver.</em></h1>'
            '<p class="lede">Radar speed signs, school-zone beacons, crosswalk beacons and flashing signs for public works, police, school districts and campuses. One supplier. One quote. A named person on the phone.</p>'
            '<div class="cta"><a class="btn" href="quote.html">Request a quote</a><a class="btn ghost" href="which-sign.html">Which sign fits my street?</a></div>'
            '<p class="src" style="color:#9aa3af">Quote answered within 1 business day. Call Carl Spoerer, CEO: 217-841-3419.</p></div>'
            '<div class="hero-sign rv">%s</div></div><div class="road"></div></section>' % sign_svg("44", solar=True, live=True))
    home += ('<section><div class="wrap">%s<h2>Pick your product line</h2><p class="lede">Every line below is made by Radarsign in Georgia. We quote it, supply it and stay on the phone after it ships.</p><div class="grid g3" style="margin-top:28px">' % exit_("01", "Products")
             + pcard("speed-signs.html", sign_svg("35", solar=True), "Radar speed signs", "Four sizes. Solar, AC or battery. Speed and volume logging is an option on every model.", ["TC-400", "TC-600", "TC-800", "TC-1100"])
             + pcard("school-zone.html", beacon_svg(), "School-zone beacons", "Flashing beacons with calendar scheduling. Bundle with a radar sign if you want.", ["Solar", "AC", "Scheduler"])
             + pcard("crosswalks.html", rrfb_svg(), "Crosswalk RRFB", "CrossCommand rapid-flash beacons with a walk countdown. Buy America stated in the catalog.", ["BABA stated", "ADA button"])
             + pcard("flashing-signs.html", stop_svg(), "Flashing STOP and warning signs", "Solar LED STOP, chevrons, pedestrian and school crossing signs.", ["Solar", "LED"])
             + pcard("poles-mounting.html", pole_svg(), "Poles and mounting", "Aluminum breakaway poles and 2x2 posts, from the manufacturer. Tell us the sign and the site.", ["Breakaway", "2x2 post"])
             + '<a class="card rv" href="compare.html"><div class="art" style="align-items:center;padding:0"><span class="big-num" style="font-size:78px">VS</span></div><div class="body"><h3>Compare every spec</h3><p>One table. Every model, every option, read straight from the manufacturer\'s catalog.</p><span class="more">Open the table</span></div></a>'
             + '</div></div></section>')
    home += ('<section class="dark"><div class="wrap">%s<h2>How buying works</h2><div class="steps" style="margin-top:26px">'
             '<div class="step rv"><h3>Tell us the street</h3><p>Speed limit, school or crosswalk, power at the pole or not. Two minutes on the form, or call.</p></div>'
             '<div class="step rv"><h3>Get one clear quote</h3><p>A written line-item quote within 1 business day. Specs from the manufacturer\'s catalog on every line.</p></div>'
             '<div class="step rv"><h3>Order and support</h3><p>Pay by purchase order or government purchase card. Questions after delivery come to us.</p></div></div></div></section>' % exit_("02", "Process"))
    home += ('<section><div class="wrap"><div class="split"><div>%s<h2>Grant money may pay for it</h2><p class="lede">Safe Routes to School, HSIP, Safe Streets and Roads for All and state traffic safety grants can fund signs. Rules differ by state and by year.</p>'
             '<p><a class="btn" href="funding.html">Read the funding guide</a></p></div>'
             '<div class="plain"><h3>Grant-ready quote</h3><ul class="ck"><li>Model, size and power on one page</li><li>MUTCD and Buy America status exactly as the manufacturer states it</li><li>Quote shaped to your application, no padding</li></ul></div></div></div></section>' % exit_("03", "Funding"))
    home += ('<section class="alt" id="quote"><div class="wrap"><div class="qwrap"><div>%s<h2>Request a quote</h2><p class="lede">Answered within 1 business day. No prices are posted because each quote is built for your site.</p>'
             '<p><b>Carl Spoerer, CEO</b><br>Signalitic Inc<br>217-841-3419<br><a href="mailto:carl@signalitic.net">carl@signalitic.net</a><br>477 County Road 2500 N, Mahomet IL 61853</p>'
             '<p class="src">Manufactured by Radarsign, Alpharetta, Georgia. Signalitic Inc supplies, quotes and supports.</p></div><div>%s</div></div></div></section>' % (exit_("04", "Quote"), quote_form()))
    page("index.html", "Radar Speed Signs and Traffic Calming for Public Works | Signalitic Traffic",
         "Radar speed signs, school-zone beacons, crosswalk beacons and flashing signs for city and county public works, police, school districts and campuses. Request a quote, answered in 1 business day.", home, hero_js)

    # SPEED SIGNS
    b = phead("Speed signs", "Radar speed signs", "Show drivers their own speed so they can slow down. Four sizes, three power choices, one quote.")
    b += ('<section><div class="wrap"><div class="split"><div class="art-big">%s</div><div>%s<h2>Four sizes. Pick by road speed.</h2>'
          '<ul class="ck"><li><b>TC-400</b>: 11 in digits, seen from 400 ft. Battery or AC. The movable one.</li><li><b>TC-600</b>: 13 in full-matrix digits, 600 ft. Solar or AC. The everyday street sign.</li>'
          '<li><b>TC-800</b>: 15 in digits, 800 ft. Solar or AC.</li><li><b>TC-1100</b>: 18 in digits, 1100 ft. Solar or AC. Largest model.</li></ul>'
          '<p>Faster roads give drivers less time to read. Bigger digits and longer visibility help. Not sure? <a href="which-sign.html"><b>Use the chooser</b></a>.</p>'
          '<p><a class="btn" href="quote.html?item=TC-600+radar+speed+sign+(solar+or+AC)">Quote this sign</a></p></div></div></div></section>' % (sign_svg("32", solar=True), exit_("01", "Models")))
    b += ('<section class="alt"><div class="wrap">%s<h2>Solar, AC or battery</h2><div class="grid g3" style="margin-top:24px">'
          '<div class="plain"><h3>Solar</h3><p>No trenching and no power bill. Needs open sky. Check shade before you order. Larger displays draw more power.</p><span class="tag">TC-600</span><span class="tag">TC-800</span><span class="tag">TC-1100</span></div>'
          '<div class="plain"><h3>AC</h3><p>Steady power where you have it at the pole. Lighter sign. Ask your electrician what the hookup costs.</p><span class="tag">TC-400</span><span class="tag">TC-600</span><span class="tag">TC-800</span><span class="tag">TC-1100</span></div>'
          '<div class="plain"><h3>Battery</h3><p>TC-400 battery model for portable use. A crew moves it between streets.</p><span class="tag">TC-400</span></div></div>'
          '<p class="src" style="margin-top:14px">Read the <a href="faq.html">solar vs AC answer</a> for the full tradeoff.</p></div></section>' % exit_("02", "Power"))
    b += '<section><div class="wrap">%s<h2>Specs at a glance</h2><p class="lede">Straight from the manufacturer\'s catalog.</p><div style="margin-top:22px">%s</div></div></section>' % (exit_("03", "Specs"), radar_table())
    b += ('<section class="dark"><div class="wrap"><div class="split"><div>%s<h2>Options you can add</h2><ul class="ck"><li>StreetSmart speed and volume data, one-time license per device</li><li>Cellular connection for cloud access</li><li>Advanced scheduler</li><li>Custom messaging</li><li>Strobes</li></ul>'
          '<p>Every model also carries stealth mode, the Possum Switch and the Beamtech Bashplate, as the catalog lists them. Option availability by model is in the table above.</p></div>'
          '<div class="plain"><h3>MUTCD</h3><p>The manufacturer\'s catalog states MUTCD 11th Edition for the radar speed sign section. Your state may have adopted a different edition. Ask your engineer, and we will put the manufacturer\'s statement on your quote.</p></div></div></div></section>' % exit_("04", "Options"))
    page("speed-signs.html", "Radar Speed Signs TC-400 TC-600 TC-800 TC-1100 | Signalitic Traffic",
         "Radar speed signs in four sizes. Solar, AC or battery. Specs and options from the manufacturer's catalog. Request a quote.", b + band())

    # SCHOOL ZONE
    b = phead("School zones", "School-zone flashing beacons", "Flash when the school zone is active. Stay dark when it is not. Set by calendar.")
    b += ('<section><div class="wrap"><div class="split"><div class="art-big">%s</div><div>%s<h2>Three ways to buy</h2><div class="grid">'
          '<div class="plain"><h3>Stand-alone beacons</h3><p>Single or dual beacons on your speed limit sign. Equipment cabinet included.</p></div>'
          '<div class="plain"><h3>Beacon bundle</h3><p>Beacons plus a radar speed sign plus the speed limit sign. Equipment cabinet included.</p></div>'
          '<div class="plain"><h3>Integrated system</h3><p>The same three parts, with no equipment cabinet needed.</p></div></div></div></div></div></section>' % (beacon_svg(), exit_("01", "Options")))
    b += ('<section class="alt"><div class="wrap">%s<h2>What the catalog says</h2><div class="split" style="margin-top:20px"><ul class="ck"><li>Amber, 592 nm, clear UV-stabilized lens</li><li>12 in or 8 in lens</li><li>5 W, 60 flashes a minute, 50%% duty</li><li>Web-interface flash management</li>'
          '<li>Advanced scheduler with calendar</li><li>Front, top or side mount</li><li>Solar or AC</li></ul><div class="plain"><h3>Pick your speed limit sign</h3><p>Choose the regulatory sign that goes with it, for example SCHOOL SPEED LIMIT 25 WHEN FLASHING. Tell us your local wording.</p>'
          '<p>MUTCD 11th Edition, as the catalog states. Check your state\'s adopted edition.</p></div></div>'
          '<p style="margin-top:20px"><a class="btn" href="quote.html?item=School-zone+flashing+beacons+(stand-alone)">Quote school-zone beacons</a></p></div></section>' % exit_("02", "Specs"))
    b += '<section><div class="wrap">%s<h2>Add a school crossing sign</h2><p class="lede">A solar flashing S1-1 school crossing sign has fluorescent yellow-green sheeting and flashing LEDs. See <a href="flashing-signs.html"><b>flashing signs</b></a>.</p><p>Looking at grants? Safe Routes to School may fit. Read the <a href="funding.html"><b>funding guide</b></a>.</p></div></section>' % exit_("03", "Also")
    page("school-zone.html", "School-Zone Flashing Beacons | Signalitic Traffic",
         "School-zone flashing beacons: stand-alone, bundled with a radar speed sign, or integrated. Solar or AC. Request a quote.", b + band())

    # CROSSWALKS
    b = phead("Crosswalks", "CrossCommand crosswalk beacons", "A rapid-flash beacon, a walk countdown and a radar that counts passing speeds. One system.")
    b += ('<section><div class="wrap"><div class="split"><div class="art-big">%s</div><div>%s<h2>What is in the system</h2><ul class="ck"><li>RRFB light bar, single or dual</li><li>Walk-indication countdown panels, starting at 9 seconds</li><li>3 in ADA push button</li>'
          '<li>Radar sees vehicles to 1200 ft, 5 to 127 mph. It records data and does not trigger the beacon.</li><li>Wireless pairing within 150 ft</li><li>WiFi. Cellular optional.</li></ul>'
          '<p><a class="btn" href="quote.html?item=CrossCommand+RRFB+crosswalk+system">Quote a crosswalk</a></p></div></div></div></section>' % (rrfb_svg(), exit_("01", "System")))
    b += ('<section class="alt"><div class="wrap">%s<h2>Power and build</h2><div class="grid g3" style="margin-top:22px"><div class="plain"><h3>Power</h3><p>Solar with a 33 W panel and 7+ days backup. AC 100 to 240 VAC. Or battery, two 9 Ah lead-acid.</p></div>'
          '<div class="plain"><h3>Size</h3><p>Light bar 24 in wide, 5.125 in high. Fits 2 in square, 3.5 in or 4.5 in OD poles.</p></div>'
          '<div class="plain"><h3>Standards</h3><p>The catalog states MUTCD 11th Edition, Buy America (BABA) compliance and American manufacturing, so federally funded projects may use it. Confirm against your own grant terms.</p></div></div>'
          '<p class="src" style="margin-top:14px">Source: Radarsign Product Catalog V26.01, CrossCommand section. Options: extended-walk plaque, backplate, custom powder coat colors by request.</p></div></section>' % exit_("02", "Details"))
    page("crosswalks.html", "CrossCommand RRFB Crosswalk Beacons | Signalitic Traffic",
         "CrossCommand rapid-flash crosswalk beacons with radar data and a walk countdown. Solar, AC or battery. Request a quote.", b + band())

    # FLASHING
    b = phead("Flashing signs", "Flashing STOP and warning signs", "Solar LED signs that get seen. No trenching, no power bill.")
    items = [(stop_svg(), "Flashing STOP (R1-1)", "30 in or 36 in, 0.12 in aluminum. 16 red LEDs, 50 flashes a minute, auto dimming. Up to 14 days backup.", "Solar+flashing+STOP+sign"),
             (chev_svg(), "Flashing chevrons (W1-8)", "24 x 30 in or 30 x 36 in. 10 yellow LEDs. Flash together or in sequence. Up to 14 days backup.", "Solar+flashing+chevrons"),
             (rrfb_svg(), "Flashing pedestrian crossing (W11-2)", "30 in or 36 in. 8 yellow LEDs, 50 flashes a minute, auto dimming.", "Solar+flashing+pedestrian+crossing+sign"),
             (beacon_svg(), "Flashing school crossing (S1-1)", "30 in or 36 in. Fluorescent yellow-green sheeting. 10 yellow LEDs. Auto dimming.", "Solar+flashing+school+crossing+sign")]
    b += '<section><div class="wrap">%s<h2>Four signs</h2><div class="grid g2" style="margin-top:24px">' % exit_("01", "Signs")
    for art, t, d, q in items:
        b += '<div class="card rv"><div class="art">%s</div><div class="body"><h3>%s</h3><p>%s</p><a class="more" href="quote.html?item=%s">Quote this</a></div></div>' % (art, t, d, q)
    b += '</div><p class="src" style="margin-top:16px">Source: Radarsign Product Catalog V26.01. All four: 20 W solar, LiFePO4 battery, MUTCD 11th Edition as the catalog states. Visible 0.6 to 1.0 mile, per the catalog.</p></div></section>'
    page("flashing-signs.html", "Solar Flashing STOP and Warning Signs | Signalitic Traffic",
         "Solar LED flashing STOP, chevron, pedestrian crossing and school crossing signs. Request a quote.", b + band())

    # POLES
    b = phead("Poles", "Poles and mounting", "The sign is half the job. The pole and the mount are the other half.")
    b += ('<section><div class="wrap"><div class="split"><div class="art-big">%s</div><div>%s<h2>What we can quote</h2><ul class="ck"><li>Aluminum breakaway poles</li><li>2x2 posts</li><li>Mounting hardware for your sign. Tell us what you already have.</li></ul>'
          '<p>Tell us the sign, the height you need and the site. We match the pole to the sign weight and the wind, and confirm with the manufacturer.</p><p class="note">Ask for crash-test and breakaway documentation for the exact pole you choose. We request it from the manufacturer and attach it to your quote.</p>'
          '<p><a class="btn" href="quote.html?item=Poles,+posts+and+mounting">Quote poles</a></p></div></div></div></section>' % (pole_svg(), exit_("01", "Poles")))
    b += ('<section class="alt"><div class="wrap">%s<h2>Before you order</h2><div class="grid g3" style="margin-top:22px"><div class="plain"><h3>Who owns the pole?</h3><p>Hanging a sign on a utility pole needs the utility\'s permission. Ask first.</p></div>'
          '<div class="plain"><h3>Which way does it face?</h3><p>One sign per direction of travel. Two lanes the other way need two signs.</p></div>'
          '<div class="plain"><h3>Sun or shade?</h3><p>Solar needs open sky. Check the spot at midday in winter, when the sun is low.</p></div></div>'
          '<p class="src" style="margin-top:12px">We do not install. Your public works crew or a contractor sets the pole.</p></div></section>' % exit_("02", "Checklist"))
    page("poles-mounting.html", "Poles and Mounting for Radar Speed Signs | Signalitic Traffic",
         "Breakaway poles, posts and mounting hardware for radar speed signs and flashing signs. Request a quote.", b + band())

    # COMPARE
    b = phead("Compare", "Every spec, one table", "Read across. All figures are from the manufacturer's catalog.")
    b += '<section><div class="wrap">%s<h2>Radar speed signs</h2><div style="margin-top:22px">%s</div></div></section>' % (exit_("01", "Radar signs"), radar_table())
    b += '<section class="alt"><div class="wrap">%s<h2>Beacons, crosswalks and flashing signs</h2><div style="margin-top:22px">%s</div></div></section>' % (exit_("02", "Everything else"), other_table())
    page("compare.html", "Spec Comparison: Radar Speed Signs, Beacons, RRFB | Signalitic Traffic",
         "Side-by-side specs for Radarsign radar speed signs, school-zone beacons, CrossCommand RRFB and flashing signs.", b + band())

    # CHOOSER
    chooser_js = r'''
(function(){
var P={
 tc400:{n:"TC-400 radar speed sign",u:"speed-signs.html",q:"TC-400 radar speed sign (battery or AC)"},
 tc600:{n:"TC-600 radar speed sign",u:"speed-signs.html",q:"TC-600 radar speed sign (solar or AC)"},
 tc800:{n:"TC-800 radar speed sign",u:"speed-signs.html",q:"TC-800 radar speed sign (solar or AC)"},
 tc1100:{n:"TC-1100 radar speed sign",u:"speed-signs.html",q:"TC-1100 radar speed sign (solar or AC)"},
 beacon:{n:"School-zone flashing beacons",u:"school-zone.html",q:"School-zone flashing beacons (stand-alone)"},
 bundle:{n:"Beacon bundle (beacons + radar sign)",u:"school-zone.html",q:"Beacon bundle (beacons + radar sign)"},
 rrfb:{n:"CrossCommand RRFB crosswalk system",u:"crosswalks.html",q:"CrossCommand RRFB crosswalk system"},
 chev:{n:"Solar flashing chevrons",u:"flashing-signs.html",q:"Solar flashing chevrons"},
 stop:{n:"Solar flashing STOP sign",u:"flashing-signs.html",q:"Solar flashing STOP sign"},
 sc:{n:"Solar flashing school crossing sign",u:"flashing-signs.html",q:"Solar flashing school crossing sign"}
};
var f=document.getElementById("chooser"),out=document.getElementById("out");
function val(n){var e=f.querySelector("input[name="+n+"]:checked");return e?e.value:""}
function run(){
 var w=val("where"),s=val("speed"),p=val("power"),m=val("move"),picks=[],note=[];
 if(!w){out.innerHTML='<h3>Your match</h3><p>Answer the first question to see a match.</p>';return}
 function add(k,why){picks.push([k,why])}
 var pt=(m==="portable");
 if(w==="school"){add("bundle","Flashing beacons tell drivers the zone is active. The radar sign shows each driver their own speed.");add("beacon","Beacons alone, if you only need the flashing and the speed limit sign.");add("sc","A flashing school crossing sign marks the frontage.")}
 if(w==="street"){
  if(s==="40"){add("tc800","Higher speeds give drivers less time to read. 15 in digits are visible from 800 ft.");add("tc1100","The largest display, visible from 1100 ft.");if(pt)note.push("The portable model, the TC-400, has 11 in digits and 400 ft visibility. It suits slower roads. At 40 mph or more, ask us before choosing it.")}
  else if(s==="35"){if(pt){add("tc400","The 11 in TC-400 is the portable model. A crew can move it between streets.");add("tc600","A fixed sign with 13 in digits, visible from 600 ft, if the problem stays put.")}else{add("tc600","13 in full-matrix digits, visible from 600 ft.");add("tc800","Step up to 15 in digits if the road is wide or fast.")}}
  else{if(pt){add("tc400","The 11 in TC-400 is the portable model. A crew can move it between streets.");add("tc600","A fixed sign with 13 in digits, visible from 600 ft, if the problem stays put.")}else{add("tc600","13 in digits, visible from 600 ft. The usual pick for a residential street.")}}
  if(!s)note.push("You did not pick a speed limit, so this assumes 25 mph or less.")}
 if(w==="cross"){add("rrfb","Rapid-flash beacons, a walk countdown and a radar data feed in one system. The catalog states Buy America (BABA) compliance for this product.");add(pt?"tc400":"tc600","A radar speed sign upstream of the crossing shows drivers their speed before they reach it.")}
 if(w==="curve"){add("chev","Flashing chevrons mark a curve and run on solar.");add("stop","If the problem is stop-sign running, a flashing STOP sign gets noticed.")}
 if(w==="campus"){if(pt){add("tc400","Light, movable and available on battery. Your crew can rotate it between spots.");add("tc600","A fixed sign on a pole if the problem stays in one place.")}else{add("tc600","A fixed sign on a pole, 13 in digits, visible from 600 ft.");add("tc400","The TC-400 if you later want to move it. It is available on battery.")}}
 if(pt&&(w==="school"||w==="curve"||w==="cross"))note.push("Only the TC-400 radar sign is made to be moved. Beacons, crosswalk systems and flashing signs are fixed installations.");
 var power="";
 if(p==="ac")power="You have power at the pole. AC models are lighter and need no sun. Ask an electrician what the hookup costs.";
 else if(p==="none")power="No power at the pole. Choose solar, or the TC-400 battery model for portable use. Check that the spot gets open sky.";
 else if(p==="unsure")power="Not sure about power? We can quote solar and AC side by side.";
 if(w==="curve"&&p==="ac")power="The flashing chevron and STOP signs are solar-powered. They need no power at the pole, only open sky.";
 var h='<h3>Your match</h3>';
 picks.slice(0,3).forEach(function(x,i){var d=P[x[0]];h+='<div class="pick"><b class="mono" style="color:#FFC20E">'+(i===0?"BEST FIT":"ALSO CONSIDER")+'</b><h3 style="font-size:28px;color:#fff;margin:.2em 0">'+d.n+'</h3><p class="why">'+x[1]+'</p><a class="btn sm" href="quote.html?item='+encodeURIComponent(d.q).replace(/%20/g,"+")+'">Quote this</a> <a href="'+d.u+'" style="color:#FFC20E">Details</a></div>'});
 note.forEach(function(t){h+='<p class="why">'+t+'</p>'});
 if(power)h+='<p class="why"><b>Power:</b> '+power+'</p>';
 h+='<p class="why src">This is a starting point, not an engineering study. Your engineer or police chief has the final say on where signs go.</p>';
 out.innerHTML=h}
f.addEventListener("change",run);run();
})();
'''
    def opts(name, items):
        return "".join('<label class="opt"><input type="radio" name="%s" value="%s"><span>%s</span></label>' % (name, v, t) for v, t in items)
    b = phead("Which sign?", "Which sign fits your street?", "Four questions. A straight answer. Then a quote.")
    b += ('<section><div class="wrap"><div class="chooser"><form id="chooser"><fieldset><legend>1. Where is the problem?</legend>%s</fieldset>'
          '<fieldset><legend>2. Posted speed limit (for streets)</legend>%s</fieldset><fieldset><legend>3. Power at the pole?</legend>%s</fieldset><fieldset><legend>4. Will you move it?</legend>%s</fieldset></form>'
          '<div class="result" id="out" aria-live="polite"></div></div></div></section>' % (
              opts("where", [("school", "School zone"), ("street", "Neighborhood or collector street"), ("cross", "Crosswalk"), ("curve", "Curve or stop-sign intersection"), ("campus", "Campus, park or movable use")]),
              opts("speed", [("25", "25 mph or less"), ("35", "30 to 35 mph"), ("40", "40 mph or more")]),
              opts("power", [("ac", "Yes, AC power"), ("none", "No power"), ("unsure", "Not sure")]),
              opts("move", [("fixed", "No, fixed on a pole"), ("portable", "Yes, a crew will move it")])))
    page("which-sign.html", "Which Radar Speed Sign Fits Your Street? | Signalitic Traffic",
         "Answer four questions and see which radar speed sign, beacon or crosswalk system fits your street.", b + band(), chooser_js)

    # FUNDING
    b = phead("Funding", "Funding help", "Grants can pay for signs. The rules change by state and by year. Here is how to check.")
    b += ('<section><div class="wrap"><div class="note"><b>Read this first.</b> We are a supplier, not a grant writer or a lawyer. We cannot promise any grant will fund any sign. Program rules, deadlines and money change every cycle. Read the current notice from the agency before you apply.</div>%s'
          '<h2>Programs to look at</h2><div class="grid g2" style="margin-top:22px">' % exit_("01", "Programs"))
    progs = [("Safe Routes to School (SRTS)", "State-run. Pays for projects near schools. Rules vary by state. In Illinois, IDOT's 2025 SRTS guidelines say permanently mounted solar-powered speed feedback signs are funded as infrastructure projects, and portable speed feedback trailers are not funded in that cycle. The same guidelines describe an 80% federal and 20% local match (the local share funded by HSIP) and require a resolution of financial commitment from the roadway authority. Guidelines change each cycle, so read the current one.",
              [("IDOT SRTS funding guidelines, 2025 cycle (PDF)", "https://idot.illinois.gov/content/dam/soi/en/web/idot/documents/transportation-system/memos---letters/safe-routes/2025%20Funding%20Guidelines%20(Final).pdf"), ("IDOT Safe Routes to School program", "https://idot.illinois.gov/programs-and-projects/safety-programs/safe-routes-to-school-program.html")]),
             ("Highway Safety Improvement Program (HSIP)", "Federal money run by each state DOT for safety projects. States usually want crash data and a safety need. Whether a stand-alone speed sign qualifies depends on your state. We have not confirmed it for any state. Ask your DOT.",
              [("FHWA HSIP overview", "https://highways.dot.gov/safety/hsip")]),
             ("Safe Streets and Roads for All (SS4A)", "U.S. DOT discretionary grants. A Vermont regional planning note says several funded SS4A projects included speed feedback signs as part of a larger pedestrian-safety effort. Implementation grants require a safety action plan first, so check the current notice for your path in.",
              [("U.S. DOT SS4A", "https://www.transportation.gov/grants/SS4A"), ("Vermont League of Cities and Towns note", "http://www.vlct.org/node/2892")]),
             ("State traffic safety grants", "Each state has a Highway Safety Office that passes federal highway safety money to local agencies, often through police departments. Priorities change each year. Call your state office and ask what is open.",
              [("NHTSA grant programs", "https://www.nhtsa.gov/highway-safety-grants-program")])]
    for t, d, ls in progs:
        b += '<div class="plain"><h3>%s</h3><p>%s</p><p class="src">Sources: %s</p></div>' % (t, d, " &middot; ".join('<a href="%s" rel="noopener">%s</a>' % (u, n) for n, u in ls))
    b += '</div></div></section>'
    b += ('<section class="dark"><div class="wrap">%s<h2>What we do for your application</h2><div class="grid g3" style="margin-top:22px"><div class="plain"><h3>Quote shaped to fit</h3><p>Model, size, power and options on separate lines, so you can match them to your budget form.</p></div>'
          '<div class="plain"><h3>Specs in writing</h3><p>MUTCD and Buy America status exactly as the manufacturer states it. If the catalog is silent, we ask the manufacturer and say so.</p></div>'
          '<div class="plain"><h3>A person who answers</h3><p>Call Carl Spoerer at 217-841-3419 with a question while you write the application.</p></div></div></div></section>' % exit_("02", "Our part"))
    b += ('<section><div class="wrap">%s<h2>Before you apply</h2><ul class="ck"><li>Find the current notice of funding for the program</li><li>Check that signs are an eligible item in your state</li><li>Check the Buy America rule that applies to your money</li><li>Check whether the sign must be permanent or may be portable</li>'
          '<li>Ask for the quote early. Many applications need one</li></ul></div></section>' % exit_("03", "Checklist"))
    page("funding.html", "Funding Radar Speed Signs: SRTS, HSIP, SS4A, State Grants | Signalitic Traffic",
         "Grant programs that may fund radar speed signs and school-zone beacons, with sources and honest caveats. Get a grant-ready quote.", b + band("Need a quote for your application?"))

    # DATA
    b = phead("Data", "Data and reports", "A sign that counts is worth more than a sign that only flashes.")
    b += ('<section><div class="wrap"><div class="split"><div>%s<h2>What the sign can record</h2><p class="lede">With StreetSmart, a sign logs speed and traffic volume. You can take the numbers to a council meeting or a police chief.</p><ul class="ck"><li>Speed and volume data</li><li>StreetSmart: one-time license per device, no recurring software fee</li>'
          '<li>Cellular connection is separate and optional</li><li>WiFi on every radar model</li></ul><p class="src">Source: Radarsign Product Catalog V26.01.</p></div>'
          '<div class="plain"><h3>Why data helps</h3><p>A before and after count shows whether the sign works. Grant reports often ask for it. Engineers often use the 85th percentile speed, the speed that 85 of 100 drivers stay at or under. Ask us which views the software gives, and we confirm with the manufacturer.</p></div></div></div></section>' % exit_("01", "Data"))
    b += ('<section class="alt"><div class="wrap">%s<h2>Questions to ask any supplier</h2><div class="grid g2" style="margin-top:20px"><div class="plain"><h3>Who owns the data?</h3><p>Ask in writing. We will get the manufacturer\'s answer onto your quote.</p></div>'
          '<div class="plain"><h3>Any yearly fee?</h3><p>Software license and cellular data are separate items. The catalog says StreetSmart has no recurring software fee. Cellular is extra.</p></div>'
          '<div class="plain"><h3>How do I get the data out?</h3><p>WiFi on the sign, or cellular for the cloud. Pick based on whether a crew can visit the sign.</p></div>'
          '<div class="plain"><h3>What can I show the public?</h3><p>Ask for a sample report before you buy.</p></div></div></div></section>' % exit_("02", "Ask"))
    page("data.html", "Radar Sign Data and Reports | Signalitic Traffic",
         "What speed and volume data a radar speed sign records, what to ask about software fees, and how to use the numbers.", b + band())

    # FAQ
    qa = [("Solar or AC?", "<p>Solar means no trenching and no power bill. It needs open sky: trees or roofs that shade the panel make it need a bigger panel, and bigger displays draw more power. AC is steady and the sign is lighter, but someone must bring power to the pole, and wired power can mean trenching and metering. Compare the whole cost, including the electrician.</p><p class=\"src\">Source: <a href=\"https://themunicipal.com/2015/10/choosing-the-right-safety-sign-ac-vs-solar-power\">The Municipal</a>, on choosing AC or solar power for signs.</p>"),
          ("What does the warranty cover?", "<p>Warranty terms are the manufacturer's. Ask us for the terms in writing and we put them on your quote. Ask whether the batteries are covered, because some makers cover batteries for less time than the sign.</p>"),
          ("How does mounting work?", "<p>Signs mount on a pole or post. You can use an existing pole, a new aluminum breakaway pole or a 2x2 post. Utility poles need the utility's permission. The TC-400 is made for portable use. See <a href=\"poles-mounting.html\">poles and mounting</a>.</p>"),
          ("Do the signs collect data?", "<p>They can. StreetSmart speed and volume software is an option on every model. The catalog describes a one-time license per device and no recurring software fee. Cellular is separate. See <a href=\"data.html\">data and reports</a>.</p>"),
          ("Is it MUTCD compliant?", "<p>The manufacturer's catalog states MUTCD 11th Edition for each product line. States adopt MUTCD editions on their own schedule, so check yours. Some features, such as strobes and certain messages, may not fit every state's rules.</p>"),
          ("What about Buy America?", "<p>The catalog states Buy America (BABA) compliance only for the CrossCommand RRFB. For other products we ask the manufacturer in writing. Tell us if your funding requires it.</p>"),
          ("Who makes the signs?", "<p>Radarsign, in Alpharetta, Georgia. Signalitic Inc supplies, quotes and supports. We do not make the signs.</p>"),
          ("How do I pay?", "<p>Purchase order or government purchase card. Ask us about other terms.</p>"),
          ("Do you install?", "<p>No. Your crew or a contractor installs. We help you plan the pole, the power and the placement.</p>"),
          ("How fast is a quote?", "<p>Within 1 business day. Call 217-841-3419 if it is urgent.</p>")]
    b = phead("FAQ", "Buyer FAQ", "Short answers to what public works crews ask us.")
    b += '<section><div class="wrap" style="max-width:860px">' + "".join("<details%s><summary>%s</summary><div class=\"a\">%s</div></details>" % (" open" if i == 0 else "", q, a) for i, (q, a) in enumerate(qa)) + "</div></section>"
    page("faq.html", "Radar Speed Sign Buyer FAQ | Signalitic Traffic",
         "Answers on solar vs AC, warranty, mounting, data, MUTCD and Buy America for radar speed signs.", b + band("Still have a question?", "Ask Carl", "quote.html"))

    # QUOTE
    b = phead("Quote", "Request a quote", "Tell us about the street. Carl Spoerer answers within 1 business day.")
    b += ('<section><div class="wrap"><div class="qwrap"><div><div class="plain"><h3>Contact</h3><p><b>Carl Spoerer, CEO</b><br>Signalitic Inc<br><a href="tel:2178413419" data-f="phoneLink">217-841-3419</a><br><a href="mailto:carl@signalitic.net">carl@signalitic.net</a><br>477 County Road 2500 N<br>Mahomet, IL 61853</p>'
          '<p class="src">SAM.gov UEI <span data-f="uei">X3CHCA59D4G3</span> &middot; CAGE <span data-f="cage">28P83</span></p></div>'
          '<p class="src" style="margin-top:14px">Manufactured by Radarsign, Alpharetta, Georgia. Signalitic Inc supplies, quotes and supports. No prices are posted.</p></div><div>%s</div></div></div></section>' % quote_form())
    page("quote.html", "Request a Quote | Signalitic Traffic",
         "Request a quote for radar speed signs, school-zone beacons, RRFB or flashing signs. Answered within 1 business day.", b)

    # sitemap (build.py regenerates sitemap.xml from its own list; re-run this script after a full build)
    sm = os.path.join(site_root, "docs", "sitemap.xml")
    if os.path.exists(sm):
        x = io.open(sm, encoding="utf-8").read()
        x = "\n".join(l for l in x.split("\n") if "/traffic/" not in l)
        today = datetime.date.today().isoformat()
        add = "".join("  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n" % (BASE, "" if fn == "index.html" else fn, today) for fn, _ in PAGES + [("quote.html", "")])
        x = x.replace("</urlset>", add + "</urlset>")
        io.open(sm, "w", encoding="utf-8", newline="\n").write(x)


if __name__ == "__main__":
    build()

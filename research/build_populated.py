#!/usr/bin/env python3
"""Populate Hello Arvada preview pages from research CSVs (Dec 26, 2026 research).
Directory (14 categories + /directory/), 7 food guides, oldest restaurants,
plus home/guides/join/thanks counts + Kern copy and llms.txt.
Preview/noindex/banner stay. Run: python3 research/build_populated.py
then python3 research/seo_aeo.py (AIO/AEO/schema/sitemap/llms final pass).
"""
import csv, html, json, re
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECKED = "Dec 26, 2026"
BANNER = "PREVIEW — Hello Arvada is not launched yet. Not for sharing."
BANNER_PARTIAL = "PREVIEW — Hello Arvada is not launched yet. Some sections are still placeholder. Not for sharing."
CTA_TEXT = ("We ranked Arvada&rsquo;s best restaurants the boring way, by actual reviews. "
            "Tracked down 12 local legends still standing, going back to 1933. "
            "Found 38 top-rated local pros worth calling. Free when you join. "
            "Then once a month, one short email: new spots opening, best things to do, "
            "stuff worth your time. No spam.")
CTA = f"""<div class="wrap">
        <div class="news-cta">
          <h2>The Arvada guide I wish <span class="hl">somebody had handed me</span></h2>
          <p>{CTA_TEXT}</p>
          <a class="btn" href="/join/">Get the free guide</a>
          <div class="fine">Free &middot; Monthly &middot; No spam &middot; Unsubscribe anytime</div>
        </div>
        <div class="hub-back">
          <a href="/guides/">&larr; All Arvada guides</a> &middot; <a href="/">Back to the Hello Arvada hub</a>
        </div>
      </div>"""

def esc(s): return html.escape(str(s), quote=False)
def num(s): return f"{int(s):,}" if str(s).strip().isdigit() else str(s)

def load(name):
    with open(ROOT / "research" / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

DIR = load("directory-candidates.csv")
GUIDES = load("guides-sources.csv")
OLDEST = load("oldest-restaurants.csv")
PASS = [r for r in DIR if r["verdict"].startswith("pass")]
assert len(PASS) == 41, len(PASS)
UNIQUE = sorted(set(r["business"] for r in PASS))
assert len(UNIQUE) == 38, len(UNIQUE)
DUAL = [b for b, c in Counter(r["business"] for r in PASS).items() if c > 1]
assert sorted(DUAL) == ["Caring Transitions of North West Denver",
                        "Hyper Flow Service Company", "Spartan Plumbing"], DUAL

# slug, csv category, label, trade phrase, hero rows, picker blurb
CATS = [
 ("plumbers", "plumbers", "Plumbers", "plumbers", ["Best Plumbers", "in Arvada"], "Water where it shouldn't be, or not where it should."),
 ("electricians", "electricians", "Electricians", "electricians", ["Best Electricians", "in Arvada"], "Panels, lighting, and repairs."),
 ("hvac", "hvac", "HVAC pros", "HVAC pros", ["Best HVAC Pros", "in Arvada"], "Furnace out in January, AC out in July. Start here."),
 ("handyman", "handyman", "Handyman", "handyman pros", ["Best Handyman", "in Arvada"], "The list of small jobs that never quite gets done."),
 ("general-contractors", "general-contractors", "General contractors", "general contractors", ["Best General", "Contractors in Arvada"], "Kitchens, baths, basements, and bigger remodels."),
 ("painters", "painters", "Painters", "painters", ["Best Painters", "in Arvada"], "Inside, outside, and the cabinets in between."),
 ("appliance-repair", "appliance-repair", "Appliance repair", "appliance repair pros", ["Best Appliance", "Repair in Arvada"], "Fridge, washer, dryer, oven. Fix before you replace."),
 ("sewer-line-drain", "sewer-drain", "Sewer & drain", "sewer & drain pros", ["Best Sewer & Drain", "in Arvada"], "Backups, scopes, and the line under the yard."),
 ("landscapers", "landscapers", "Landscapers", "landscapers", ["Best Landscapers", "in Arvada"], "Yards, patios, and outdoor living. Landscapers only."),
 ("pest-control", "pest-control", "Pest control", "pest control pros", ["Best Pest Control", "in Arvada"], "Ants, spiders, mice, and whatever moved in."),
 ("movers", "movers", "Movers", "movers", ["Best Movers", "in Arvada"], "Across town or across the state, without the dread."),
 ("senior-move-managers", "senior-move-managers", "Senior move managers", "senior move managers", ["Best Senior Move", "Managers in Arvada"], "Downsizing help that treats the house like a home."),
 ("estate-sales", "estate-sales", "Estate sales", "estate sale companies", ["Best Estate Sales", "in Arvada"], "Selling what's in the house, handled properly."),
 ("cleanout-hauling", "cleanout-hauling", "Cleanout & hauling", "cleanout & hauling pros", ["Best Cleanout &", "Hauling in Arvada"], "Garages, basements, and whole-house clearouts."),
]
BYCAT = defaultdict(list)
for r in PASS: BYCAT[r["category"]].append(r)
assert len(CATS) == 14 and all(BYCAT[c[1]] for c in CATS)
CAT_COUNT = {c[0]: len(BYCAT[c[1]]) for c in CATS}

def hero(kicker, rows, sub, ticker, actions):
    t = '<span class="dot">&#9733;</span>'.join(f"<span>{esc(x)}</span>" for x in ticker[:7])
    r = "\n            ".join(f'<span class="row{" row-cream" if i == 1 else ""}">{esc(x)}</span>'
                            for i, x in enumerate(rows))
    a = "\n            ".join(f'<a class="btn{" alt" if i else ""}" href="{h}">{esc(l)}</a>'
                            for i, (l, h) in enumerate(actions))
    return f"""<div class="hero" id="top">
        <div class="wrap hero-in">
          <div class="hero-meta">
            <span class="dateline">Arvada, Colorado</span>
            <span class="edition">{esc(kicker)}</span>
            <span class="edition">Checked {CHECKED}</span>
          </div>
          <h1>
            {r}
          </h1>
          <p class="hero-sub">{sub}</p>
          <div class="hero-actions">
            {a}
          </div>
        </div>
        <div class="ticker" aria-hidden="true">{t}</div>
      </div>"""

def section(no, title, sub, body, sid):
    return f"""<section class="block wrap" id="{sid}">
        <div class="sec-head"><span class="no">{esc(no)}</span><h2>{esc(title)}</h2></div>
        {f'<p class="sec-sub">{sub}</p>' if sub else ''}
        {body}
      </section>"""

def faq(pairs):
    items = "\n".join(f'<div class="faq"><h3 class="faq-title">{esc(q)}</h3>'
                      f'<div class="faq-body"><p>{a}</p></div></div>' for q, a in pairs)
    return section("FAQ", "Quick answers", "", items, "faq")

def replace_page(slug, main, desc, jsonld, banner=BANNER, title=None):
    path = ROOT / slug / "index.html" if slug else ROOT / "index.html"
    page = path.read_text(encoding="utf-8")
    head, rest = page.split("<main>", 1)
    _, tail = rest.split("</main>", 1)
    d = html.escape(desc, quote=True)
    head = re.sub(r'(<meta name="description" content=")[^"]*(")', rf"\g<1>{d}\g<2>", head)
    head = re.sub(r'(<meta property="og:description" content=")[^"]*(")', rf"\g<1>{d}\g<2>", head)
    if title:
        t = html.escape(title, quote=True)
        head = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", head, flags=re.S)
        head = re.sub(r'(<meta property="og:title" content=")[^"]*(")', rf"\g<1>{t}\g<2>", head)
    head = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", head, flags=re.S)
    blocks = "\n".join('<script type="application/ld+json">\n    '
                       + json.dumps(j, indent=2, ensure_ascii=False) + "\n    </script>"
                       for j in jsonld)
    head = head.replace("</head>", "    " + blocks + "\n  </head>")
    head = re.sub(r'(<div class="preview-banner" role="note">).*?(</div>)',
                  rf"\g<1>{banner}\g<2>", head, flags=re.S)
    assert "noindex" in head and "PREVIEW" in head, slug
    path.write_text(head + "<main>\n      " + main + "\n    </main>" + tail, encoding="utf-8")
    print("built", slug or "(home)")

def webpage(name, desc, slug):
    return {"@context": "https://schema.org", "@type": "WebPage", "name": name,
            "url": f"https://helloarvada.co/{slug}/" if slug else "https://helloarvada.co/",
            "description": desc,
            "isPartOf": {"@type": "WebSite", "name": "Hello Arvada",
                         "url": "https://helloarvada.co/"}}

def postal(address, locality):
    return {"@type": "PostalAddress", "streetAddress": address,
            "addressLocality": locality, "addressRegion": "CO", "addressCountry": "US"}

# ---------------- Directory ----------------
# Reader-facing notes, from CSV evidence/note only. No invented services/prices.
NOTES = {
 "Beams to Basements Contractors": "Arvada-based and an Arvada Chamber member, per our check. Its own site lists Arvada first among the towns it serves.",
 "Faros Construction Services": "Based in Denver, with its own Arvada service page naming Olde Town, Candelas, and Leyden Rock.",
 "Cillessen Construction Company": "Based in Wheat Ridge; its own portfolio shows an Arvada pop-top renovation.",
 "Controlling Systems": "Based in Denver and serving Arvada.",
 "Coffman & Company": "Arvada-based. Note: some listings show a different phone number; the number here is the one on the company's own website.",
 "Cub Creek Heating & A/C": "Arvada-based, with BBB A+ accreditation noted in our check.",
 "Lou's Heating & Cooling": "Based in Lakewood and serving Arvada, with BBB A+ accreditation noted in our check.",
 "Spartan Plumbing": "Arvada-based. Also on our <a href=\"/sewer-line-drain/\">sewer &amp; drain list</a> — same business, counted once in the directory total.",
 "Dearborn Plumbing and Drains": "Arvada-based, with an Angi record and BBB A accreditation noted in our check.",
 "Hyper Flow Service Company": "Based in Denver and serving Arvada. Also on our <a href=\"/sewer-line-drain/\">sewer &amp; drain list</a> — same business, counted once in the directory total.",
 "Sewer Lines Only": "Based in Lakewood and serving Arvada; sewer work is the whole business, right there in the name.",
 "Table Mountain Electric Inc": "Based in Wheat Ridge and serving Arvada, with a strong Thumbtack record alongside Google.",
 "Allstar Electrical Services": "Based in Denver and serving Arvada.",
 "YK Electric": "Arvada-based, with BBB A+ and no complaints noted in our check.",
 "Denver Rapid Appliance Repair": "Based in Denver and serving Arvada, strong on both Google and Yelp.",
 "Best Service Company Appliance Repair": "Based in Denver and serving Arvada; the biggest Google review base on this list.",
 "Always Affordable Appliance Repair": "Arvada-based.",
 "Junk King Denver": "Based in Commerce City and serving Arvada; a very large Google review base.",
 "The Junk Trunk": "Based in Denver and serving Arvada.",
 "Junk Monkeys Junk Removal": "Arvada-based, with a 5.0 Google rating across a big review base.",
 "Cransten Handyman and Remodeling": "Based in Denver and serving Arvada, with a HomeAdvisor record alongside Google.",
 "Handyman Connection of Golden": "Based in Golden and serving Arvada. Listed on its ratings like everyone else here — no Featured label, no paid placement on this page.",
 "Colorado Native Landscapes & Design": "Arvada-based landscaping and design-build. Landscaping only on this list — no snow-removal framing.",
 "C&H Landscaping": "Based in Lakewood and serving Arvada, with a Houzz record alongside Google.",
 "System Pavers": "Based in Denver and serving Arvada; hardscape and paver work is the focus, so read it as that kind of landscaper.",
 "Denver Small Moves LLC": "Arvada-based despite the name, strong on both Google and Yelp.",
 "The Other Side Movers": "Based in Denver and serving Arvada.",
 "Local Moving LLC": "Based in Denver and serving Arvada, with a big Google review base.",
 "Colorado Commercial & Residential Painting": "Arvada office, with Google, Yelp, and GuildQuality records in our check.",
 "Paint Denver": "Based in Denver and serving Arvada.",
 "Kind Home Painting Company": "Based in Denver and serving Arvada.",
 "Side by Side Pest Control, LLC": "Arvada-based per its BBB address in our check.",
 "A.P. Pest Control": "Based in Denver and serving Arvada, 5.0 on both Google and Yelp in our check.",
 "Whitmore Pest & Wildlife Control": "Based in Denver and serving Arvada; the Google count here is its Denver profile, not a multi-location total.",
 "Caring Transitions of North West Denver": "Arvada-based. Also on our <a href=\"/senior-move-managers/\">senior move managers list</a> — same business, counted once in the directory total, not twice.",
 "Colorado Estate Sales": "Based in Lakewood and serving Arvada.",
 "Square One Move Organizers": "Based in Westminster and serving Arvada. Listed on its ratings and accreditation like everyone else here — no preferred-partner label on this page.",
 "A Move Handled With Care LLC": "Based in Centennial and serving Arvada. Listed on its ratings and accreditation like everyone else here — no preferred-partner label on this page.",
}
# Spartan/Hyper notes differ by page direction
NOTES_BY_CAT = {
 ("sewer-drain", "Spartan Plumbing"): "Arvada-based. Also on our <a href=\"/plumbers/\">plumbers list</a> — same business, counted once in the directory total.",
 ("sewer-drain", "Hyper Flow Service Company"): "Based in Denver and serving Arvada. Also on our <a href=\"/plumbers/\">plumbers list</a> — same business, counted once in the directory total.",
 ("senior-move-managers", "Caring Transitions of North West Denver"): "Arvada-based. Also on our <a href=\"/estate-sales/\">estate sales list</a> — same business, counted once in the directory total, not twice.",
}

def exception_note(r):
    if r["verdict"] != "pass-exception":
        return ""
    other = r["other"]
    if "NASMM" in other:
        backup = "its NASMM credential/accreditation"
    elif "BBB A+" in other or "BBB A" in other:
        backup = "its BBB record"
    elif "CRTS" in other:
        backup = "its NASMM/CRTS credentials"
    else:
        backup = "its Google record alone, so do extra diligence before hiring"
    return (f" <strong>Flagged exception:</strong> a second-platform rating was thin or "
            f"not verified in our {CHECKED} check, so this listing also leans on {backup}.")

def clean_other(r):
    o = r["other"]
    o = o.replace("Other 4.7/48 (per Denver research Dec 24, 2026)",
                  "Another review platform 4.7 (48 reviews) in our check")
    o = o.replace("BBB A+ (per earlier research; BBB profile shows not accredited)",
                  "BBB A+ rating noted; BBB profile shows not accredited")
    o = o.replace("NASMM member emblem + CRTS on own site", "NASMM member + CRTS credential")
    o = o.replace("Angi/DexKnows reviews mentioned on own site, no numeric rating",
                  "Angi/DexKnows reviews mentioned on its own site; no numeric rating verified")
    return o

def rating_break(r):
    parts = []
    if r["google_rating"]:
        parts.append(f"<b>Google</b> {esc(r['google_rating'])} ({num(r['google_reviews'])} reviews)")
    if r["yelp_rating"] and r["yelp_reviews"]:
        parts.append(f"<b>Yelp</b> {esc(r['yelp_rating'])} ({num(r['yelp_reviews'])} reviews)")
    elif r["yelp_reviews"]:
        parts.append(f"<b>Yelp</b> rating not verified in this check ({num(r['yelp_reviews'])} reviews)")
    if r["other"]:
        parts.append(f"<b>Also checked</b> {esc(clean_other(r))}")
    return " &middot; ".join(parts)

def base_label(r):
    return "Based in Arvada" if r["base_city"] == "Arvada" else f"Serving Arvada from {r['base_city']}"

def dir_card(r):
    addr = f"{esc(r['address'])} &middot; " if r["address"] else ""
    note = NOTES_BY_CAT.get((r["category"], r["business"]), NOTES.get(r["business"], esc(base_label(r)) + "."))
    tel = "+1" + re.sub(r"\D", "", r["phone"])
    return f"""<li class="rank-card">
            <div class="rank-num" aria-hidden="true">&#9733;</div>
            <div class="rank-body">
              <div class="rank-name">{esc(r['business'])}</div>
              <div class="rank-addr">{addr}{esc(base_label(r))}</div>
              <span class="rank-comp">Google <strong>{esc(r['google_rating'])}</strong></span>
              <div class="rank-break">{rating_break(r)}</div>
              <p class="rank-note">{note}{exception_note(r)}</p>
              <p class="rank-note"><a href="tel:{tel}">Call {esc(r['phone'])}</a> &middot; <a href="{esc(r['website'])}" target="_blank" rel="noopener">Website</a> &middot; Phone from the business&rsquo;s own website.</p>
            </div>
          </li>"""

HONEST = {
 "handyman": "<strong>Honest short list: just 2.</strong> Only two handyman pros cleared the review check for Arvada this round, so that is the whole list. No padding, no invented third name.",
 "estate-sales": "<strong>Honest short list: just 2, both flagged.</strong> Estate sales is thin on verifiable review platforms, so both listings here carry a flagged-exception note explaining what the listing leans on. Read those notes before you call.",
 "senior-move-managers": "<strong>Honest short list: 3, all flagged.</strong> Senior move managers rarely have a second numeric review platform, so all three listings lean partly on NASMM credentials, flagged on each card. No preferred-partner labels here — nobody has an agreement that earns one.",
}

def build_category(slug, csvcat, label, trade, rows, blurb):
    items = BYCAT[csvcat]
    n = len(items)
    names = ", ".join(r["business"] for r in items)
    desc = (f"Best {label} in Arvada, Colorado: {n} top-rated {trade} serving Arvada, "
            f"picked from customer reviews ({names}), with ratings and phone numbers "
            f"from each business's own website. Checked {CHECKED}.")
    sub = (f"{n} top-rated {trade} serving Arvada, picked from customer reviews. "
           f"Compare ratings, check where each pro is based, then call.")
    based = sum(1 for r in items if r["base_city"] == "Arvada")
    serving = n - based
    where = (f"{based} based in Arvada and {serving} serving Arvada from a nearby town, labeled on every card."
             if based and serving else
             (f"All {n} are based in Arvada." if based else f"All {n} serve Arvada from a nearby town, labeled on every card."))
    honest = f'<div class="race-box">{HONEST[slug]}</div>' if slug in HONEST else ""
    method = f"""<div class="full-method" id="method"><h3>How this list works</h3>
          <p>Short version: we checked customer reviews across Google and a second platform where one could be verified (Yelp, Angi, Thumbtack, Houzz, HomeAdvisor, GuildQuality), plus BBB or credential records where they exist. Phone numbers come from each business&rsquo;s own website, never lead-gen tracking numbers. Where a second-platform rating was thin or unverified, the card says so and names what the listing leans on instead. No Featured spots, no preferred labels, no pay-to-rank on this page.</p>
          <p>Ratings checked {CHECKED}. These things change, ya know — counts move, so treat the numbers as a dated snapshot, and do your own due diligence before hiring.</p></div>"""
    main = hero("Directory · Top-Rated Pros", rows, sub,
                [f"{n} top-rated {trade}", "Customer reviews", "Arvada, Colorado", f"Checked {CHECKED}"],
                [("See the list", "#ranking"), ("Get listed", "/directory/join/")])
    main += section("No. 01", f"Best {label} in Arvada: the list",
                    "Here&rsquo;s our vetted list based on composite reviews. Make sure to do your own due diligence. "
                    + where,
                    honest + '<ol class="rank-list">\n' + "\n".join(dir_card(r) for r in items) + "\n</ol>",
                    "ranking")
    main += section("No. 02", "How this list works", "", method, "method-sec")
    main += faq([
        (f"How were these {trade} picked?",
         f"From customer reviews checked {CHECKED}: Google plus a second platform where one could be verified, with BBB or credential records as a backup signal. Flagged exceptions say so on the card. The list stays short on purpose — {n} here, no padding."),
        ("Are they all based in Arvada?",
         where + " Serving-Arvada pros earned their spot the same way; the label is there so you know who is local and who drives in."),
        ("Is anyone Featured or preferred here?",
         "No. There are no Featured spots or preferred-partner labels on this page, and nobody paid to be listed or ranked."),
        ("Where do the phone numbers come from?",
         "Each business&rsquo;s own website, checked Dec 26, 2026 — never lead-gen tracking numbers."),
    ])
    main += CTA
    itemlist = {"@context": "https://schema.org", "@type": "ItemList",
                "name": f"Best {label} in Arvada", "description": desc, "numberOfItems": n,
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "item": {"@type": "LocalBusiness", "name": r["business"],
                              "telephone": r["phone"], "url": r["website"],
                              "description": f"{base_label(r)}. Google {r['google_rating']} ({r['google_reviews']} reviews)"
                                             + (f"; Yelp {r['yelp_rating']} ({r['yelp_reviews']} reviews)" if r["yelp_rating"] else "")
                                             + (f"; {clean_other(r)}" if r["other"] else "") + ".",
                              "address": postal(r["address"] or r["base_city"], r["base_city"])}}
                    for i, r in enumerate(items)]}
    replace_page(slug, main, desc, [itemlist, webpage(f"Best {label} in Arvada | Hello Arvada", desc, slug)])

for cat in CATS:
    build_category(*cat)

# Directory index
desc_dir = (f"Find local pros serving Arvada, Colorado: 38 top-rated pros across 14 categories "
            f"(41 category listings; three pros appear in two categories), picked from customer "
            f"reviews, with ratings and own-website phone numbers. Checked {CHECKED}.")
picker = "\n".join(
    f'<a class="pick" href="/{slug}/"><span class="p-for">{CAT_COUNT[slug]} pros</span>'
    f'<h3>{esc(label)}</h3><p>{esc(blurb)}</p><span class="p-price">See the list</span></a>'
    for slug, _, label, _, _, blurb in CATS)
main = hero("Directory", ["Find Local Pros", "Serving", "Arvada"],
            "38 top-rated pros serving Arvada across 14 categories, picked from customer reviews. "
            "That is 41 category listings — three pros (Spartan Plumbing, Hyper Flow Service Company, and "
            "Caring Transitions of North West Denver) appear in two categories each and are counted once. "
            "No Featured spots, no preferred labels, no pay-to-rank.",
            ["14 categories", "38 pros", "41 listings", "Arvada, Colorado", f"Checked {CHECKED}"],
            [("See the categories", "#guide"), ("Get listed", "/directory/join/")])
main = main.replace('<div class="ticker"', '<div class="sticker" aria-hidden="true">14 trades<br />38 pros</div>\n        <div class="ticker"', 1)
main += section("No. 01", "Who to call in Arvada",
                "Here&rsquo;s our vetted list based on composite reviews. Make sure to do your own due diligence. "
                "Each list runs 2 to 4 pros — honest counts, including a short handyman list and a short estate-sales list.",
                f'<div class="picker" aria-label="Directory categories">{picker}</div>', "guide")
main += section("No. 02", "How this directory works", "",
                f"""<div class="full-method" id="method"><h3>How the checking works</h3>
          <p>We checked customer reviews across Google and a second platform where one could be verified, plus BBB or credential records where they exist. Phone numbers come from each business&rsquo;s own website, never lead-gen tracking numbers. Every card labels where the pro is based — Arvada, or serving Arvada from a nearby town. Where a second-platform rating was thin or unverified, the card flags it and names what the listing leans on. Landscapers only; there is no snow-removal category.</p>
          <p>Counts, so nobody has to guess: 14 categories, 41 category listings, 38 unique pros. Spartan Plumbing and Hyper Flow Service Company sit on both the plumbers and sewer &amp; drain lists; Caring Transitions of North West Denver sits on both estate sales and senior move managers. Each is counted once in the 38.</p>
          <p>Ratings checked {CHECKED}. These things change, ya know.</p></div>""", "method-sec")
main += faq([
    ("How many pros are in the directory?",
     "38 unique pros across 14 categories, shown as 41 category listings because three pros appear in two categories each. Each category list runs 2 to 4 pros."),
    ("Is anyone Featured or preferred?",
     "No. No Featured spots and no preferred-partner labels anywhere in the directory, and nobody paid to be listed."),
    ("Run a home-services business serving Arvada?",
     "Listings are free while we build the directory, and every pro passes the same review check. <a href=\"/directory/join/\">Sign up to be considered</a>."),
])
main += CTA
dir_schema = {"@context": "https://schema.org", "@type": "ItemList",
              "name": "Find Local Pros Serving Arvada", "description": desc_dir,
              "numberOfItems": 38,
              "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                   "item": {"@type": "WebPage", "name": label,
                                            "url": f"https://helloarvada.co/{slug}/",
                                            "description": f"{CAT_COUNT[slug]} top-rated {trade} serving Arvada, picked from customer reviews."}}
                                  for i, (slug, _, label, trade, _, _) in enumerate(CATS)]}
replace_page("directory", main, desc_dir,
             [dir_schema, webpage("Find Local Pros Serving Arvada | Hello Arvada", desc_dir, "directory")])

# ---------------- Food guides ----------------
# guide key, slug, label, hero rows, intro, watch intro / caveat boxes
FOOD = [
 ("best_restaurants", "best-restaurants", "Best Restaurants", ["Best Restaurants", "in Arvada"],
  "Ten Arvada restaurants ranked by the numbers, not by fame. Spice Room (composite 4.887) is the runaway #1 — the gap to #2 GB Fish &amp; Chips (4.571) is the biggest on this list, so no photo-finish talk here.",
  "One seriously killer place sits below the ranking, unranked on purpose: its review listings conflict with each other, so ranking it on those numbers would be pretending."),
 ("pizza", "best-pizza", "Best Pizza", ["Best Pizza", "in Arvada"],
  "Nine Arvada pizzerias where pizza is the core business, ranked by actual reviews. Benny Blancos (4.645) leads Randi&rsquo;s (4.483), a place that has been at it since March 1977.",
  "One seriously killer Italian spot sits below the ranking, unranked on purpose: its review listings conflict with each other, so ranking it on those numbers would be pretending."),
 ("coffee", "best-coffee", "Best Coffee", ["Best Coffee", "in Arvada"],
  "Honest short list: just 4 Arvada coffee shops cleared the two-platform bar. Sweet Bloom Coffee (4.673) leads, and we would rather show you 4 real ones than pad it to 10.",
  "One seriously killer shop sits below the ranking: high ratings, but the non-Google review base is still thin."),
 ("breakfast", "best-breakfast", "Best Breakfast", ["Best Breakfast", "in Arvada"],
  "Ten Arvada breakfast spots, donut shop to diner. OMG Donuts (4.599) leads, and #3 and #4 sit in a dead tie at 4.500 — treat that as a tie, not a verdict.",
  None),
 ("burgers", "best-burgers", "Best Burgers", ["Best Burgers", "in Arvada"],
  "Eight Arvada burger spots, and read the fine print: the top of this list is taverns and a pizza place that also do burgers, so their scores cover the whole menu, not burgers only. The Arvada Tavern (4.430) leads Bada Bing Grill (4.424) by 0.006 — that is a tie wearing a ranking&rsquo;s clothes.",
  None),
 ("tacos", "best-tacos", "Best Tacos", ["Best Tacos", "in Arvada"],
  "Honest short list: 6 ranked taco spots in Arvada. Wapos Cantina (4.600) leads, with Teocalli Cocina (4.515) right behind it in Olde Town.",
  "One seriously killer spot sits below the ranking: a 4.8 Google rating, but the second-platform base is tiny."),
 ("mexican", "best-mexican-food", "Best Mexican Food", ["Best Mexican Food", "in Arvada"],
  "Twelve Arvada Mexican restaurants ranked — no trimming it to a fake Top 10. Tequila Jalisco (4.680) leads Wapos Cantina (4.600).",
  "One seriously killer spot sits below the ranking: a 4.8 Google rating, but the second-platform base is tiny."),
]

# Reader notes cleaned from CSV notes; internal research language removed.
FOOD_NOTES = {
 "Spice Room": "The clear #1 on the composite, with the deepest high-rated review base in Arvada.",
 "GB Fish & Chips": "Fish and chips done right, and a critic pick in the summaries we checked.",
 "Stone Cellar Bistro": "Opened June 2022, so this ranking is built on a young review base that already runs deep.",
 "Lot One": "New American / gastropub cooking on the west side of town.",
 "The Arvada Tavern": "First Arvada liquor license, April 7, 1933; reset under new owners in 2012. A legend that also ranks — see the oldest-restaurants guide.",
 "Bada Bing Grill": "Greek, Italian, and American under one roof; also on the burgers list.",
 "Yak and Yeti Restaurant and Brewpub": "Arvada location opened 2008; the business itself started in Westminster in 2003. Historic building, younger restaurant — both things can be true.",
 "The Butchery": "Steaks, chops, and seafood, in the former Old Neighborhood space since about 2016.",
 "School House Kitchen and Libations": "In the historic 1882 schoolhouse building; the restaurant itself is much newer than the building.",
 "The Grandview Tavern & Grill": "Trading since 2004 in the 1898 Barth Building, reopened April 2026 under a new chef-owner. Flag: much of the Yelp base predates the reopening, so read the score as part history, part current form.",
 "Vinny and Marie's Italian": "<strong>Duplicate-listing caveat:</strong> Google and Yelp both show more than one listing for this place with different review counts (Google mirrors ranged from 53 to 632 reviews in our check; Yelp showed 4.8 to 4.9 across listings). The figures here are the ones we used — 4.9 (632) and 4.8 (94) — but until the listings settle into one, this stays unranked no matter how killer the numbers look.",
 "Benny Blancos Pizza Arvada": "Relocated to Arvada in 2024; the business has Denver history going back to 2001, and the Denver location is closed.",
 "Randi's Pizza & Italian Restaurant": "Opened March 1977, per its own site. A genuine Arvada old-timer that still ranks #2.",
 "Goombas Pizza Grinder": "Ranked on Yelp + TripAdvisor only: no cleanly labeled Google rating and count could be verified in this check, so Google is excluded from its composite rather than guessed. The Ralston Road location is closed; this is the Wadsworth Bypass spot.",
 "Abo's Pizza": "Ranked on Google + TripAdvisor; Yelp showed reviews but no capturable star rating in this check, so Yelp is excluded rather than guessed.",
 "Homegrown Tap & Dough": "Pizza-led in Olde Town; also on the burgers list for the burgers on its menu.",
 "Beau Jo's Arvada": "The brand dates to 1973, but the Arvada opening year is unverified, so we do not claim Arvada tenure from the brand date.",
 "Arvada Villa Italian": "Family-owned since 1960 — a legend on the oldest list that still earns a ranked pizza spot.",
 "Massino's Pizzeria": "West Arvada pizza, ranked on a three-platform composite.",
 "Santeramo's Pizza & Italian Restaurant": "Founding year is in dispute — 1976 in Yelp owner info, 1977 on its own site — so the oldest-restaurants guide flags it rather than picking one.",
 "Sweet Bloom Coffee": "The roastery is in Lakewood; this Arvada address is the cafe, and it leads the list.",
 "Red Silo Coffee Roasters": "Roaster and cafe; the TripAdvisor count in its composite is tiny and older, which the weighting already accounts for.",
 "La Dolce Vita": "Opened 1993 and family-run in Olde Town. On the oldest list too.",
 "Corvus Coffee Roasters": "Arvada cafe from the Denver roaster. One source lists a Ralston Road address; the W 58th Ave address here is the one we verified.",
 "House of Js Coffee": "Seriously killer numbers — 4.8 on Google, 4.7 on Yelp — but the non-Google base is under 100 reviews, so it sits here until that base grows.",
 "OMG Donuts": "Donuts leading a breakfast list. The reviews say it earns it.",
 "Bread Winner's Cafe and Catering": "Catering business since 1992; the Olde Town restaurant opened in 2012, per its own site.",
 "First Watch (W 52nd Ave)": "Ranked on Google + TripAdvisor; the Arvada Yelp star rating could not be cleanly captured in this check, so Yelp is excluded rather than guessed. This is the W 52nd Ave location.",
 "Bonfire Burritos (Olde Town Arvada)": "Opened May 2025 in the former Arby&rsquo;s; Golden-based, breakfast tacos and burritos. Also on the tacos list.",
 "Snooze, an A.M. Eatery": "The Arvada location&rsquo;s numbers only — not the Westminster location&rsquo;s Yelp base.",
 "George's Cafe": "Since 2004 and open under new ownership after the founders retired; a December 2026 Yelp review confirms it is trading.",
 "Home Cookin Cafe": "Since 1978 per the source we checked — single-source founding year, flagged on the oldest list.",
 "Morning Story": "Ranked on a three-platform composite with more than 1,300 reviews behind it.",
 "Santiago's Mexican Restaurant": "Breakfast burritos and green chile are the draw; also on the Mexican list. Ranked on Google + TripAdvisor — the Arvada Yelp rating was not verified.",
 "Jack's Bar and Grill & Steamers Coffeehouse": "Family-owned, and employs adults with developmental disabilities. Ranked on Yelp + TripAdvisor; no verified Google rating and count in this check. Also on the burgers list.",
 "Bad Daddy's Burger Bar": "The Arvada location&rsquo;s numbers only — not the Northglenn Yelp base.",
 "Red Robin": "Flag: the Yelp figure in its composite looks stale (a 2023-era update in the source), so read this score with that in mind.",
 "Five Guys": "The chain, ranked where the Arvada reviews put it: below the local taverns.",
 "Wapos Cantina": "Olde Town cantina leading both the tacos and Mexican conversations — #1 here, #2 there.",
 "Teocalli Cocina": "100% gluten-free Mexican in Olde Town; also #3 on the Mexican list.",
 "Cochino Taco": "Opened November 2021. Arvada numbers only — not the Englewood Yelp base. Some listings show 7700 Ralston Rd; 7702 is the address we verified.",
 "Lady Nomada": "Also on the Mexican list, same composite.",
 "Fuzzy's Taco Shop": "Olde Town location of the chain, ranked where its big review base puts it.",
 "Spicy Kitchen Mexican Grill": "Seriously killer — 4.8 on Google and 4.9 on Yelp — but the Yelp base is 16 reviews, so it stays unranked until the second platform grows up.",
 "Tequila Jalisco Family Restaurant": "Family restaurant leading the Mexican list on a two-platform composite.",
 "Cochino Taco ": "",
 "Monterrey House": "Business since 1948 in Denver/Edgewater; in Arvada since about 1995 per quoted copy. Do not read it as Arvada since 1948 — the oldest guide flags this too.",
 "Coronados Mexican Food": "24-hour spot in an old Taco Bell building.",
 "El Tequileno Family Mexican Restaurant": "Multi-location family restaurant; these are the Arvada numbers.",
 "Las Potrancas (W 64th Ave)": "This is the W 64th Ave location; the second Arvada location on Wadsworth Blvd was not separately verified.",
 "El Tapatio": "Cantina chain location, ranked where its very large review base puts it.",
}

def food_break(r):
    parts = []
    for key, label in (("google", "Google"), ("yelp", "Yelp"), ("tripadvisor", "TripAdvisor")):
        if r[key + "_rating"] and r[key + "_reviews"]:
            parts.append(f"<b>{label}</b> {esc(r[key+'_rating'])} ({num(r[key+'_reviews'])} reviews)")
    return " &middot; ".join(parts)

def food_card(r, watch=False):
    note = FOOD_NOTES.get(r["name"], "")
    if not note:
        note = f"Ranked on {num(r['total_reviews_used'])} reviews across {esc(r['platforms_verified'])} platforms in our {CHECKED} check."
    comp = (f'<span class="rank-comp">One to watch, unranked</span>' if watch else
            f'<span class="rank-comp">Composite <strong>{esc(r["composite_weighted_rating"])}</strong></span>')
    num_html = "&#9733;" if watch else esc(r["rank"])
    return f"""<li class="rank-card">
            <div class="rank-num" aria-hidden="true">{num_html}</div>
            <div class="rank-body">
              <div class="rank-name">{esc(r['name'])}</div>
              <div class="rank-addr">{esc(r['address'])}</div>
              {comp}
              <div class="rank-break">{food_break(r)}</div>
              <p class="rank-note">{note}</p>
            </div>
          </li>"""

LEFT_OFF = {
 "best_restaurants": "",
 "pizza": "Left off for now: Parry&rsquo;s Pizzeria &amp; Taphouse (Google-only verified for this location, so unranked rather than guessed).",
 "coffee": "Closed and excluded: The Bluegrass Coffee &amp; Bourbon Lounge (Olde Town last day Oct 31, 2026) and Hunter Bay Coffee Roasters (cafe last day Nov 6, 2026) — neither is listed as open. Left off for now: Lost Coffee and 6550 Coffee, each with only one verified platform in this check.",
 "breakfast": "The second First Watch location (W 64th Ave) is not ranked: no verified Google rating for that address in this check, and its Yelp base is 3.2.",
 "burgers": "Closed and excluded: Steuben&rsquo;s Arvada, Illegal Burger (treated as closed until verified in person — sources conflict), Larkburger / Lark Spot, and The Mighty Colorado Burger. Jim&rsquo;s Burger Haven is in Westminster, not Arvada proper, so it is not ranked here however good the six-inch burger is.",
 "tacos": "Left off for now: Don Carlos Taco Shop #3, Tacos y Mariscos El Guti, and Carniceria Taqueria La Pasadita — each missing a second verified platform rating in this check.",
 "mexican": "Left off for now: Agave Blue Cantina, opened early 2026 in Candelas — too new for verified Google/Yelp numbers in this check. Worth a recheck in a few months.",
}

for key, slug, label, rows, intro, watch_intro in FOOD:
    ranked = sorted([r for r in GUIDES if r["guide"] == key and r["rank_status"] == "ranked"],
                    key=lambda r: int(r["rank"]))
    watch = [r for r in GUIDES if r["guide"] == key and r["rank_status"] == "ones_to_watch"]
    n, w = len(ranked), len(watch)
    desc = (f"The {n} best-rated {label.replace('Best ', '').lower()} spots in Arvada, Colorado, "
            f"ranked by a review-count-weighted composite of Google, Yelp, and TripAdvisor ratings"
            + (f", plus {w} one{'s' if w != 1 else ''} to watch" if w else "")
            + f". Checked {CHECKED}.")
    if key == "best_restaurants":
        desc = (f"The {n} best restaurants in Arvada, Colorado, ranked by a review-count-weighted "
                f"composite of Google, Yelp, and TripAdvisor ratings, plus {w} one to watch. Checked {CHECKED}.")
    sub = intro
    main = hero("Guides · Best Of", rows, sub,
                [f"{n} ranked", "Composite reviews"] + (["Ones to watch"] if w else []) +
                ["Arvada, Colorado", f"Checked {CHECKED}"],
                [("See the ranking", "#ranking"), ("How the scores work", "#method")])
    main += section("No. 01", f"{label} in Arvada: the ranking",
                    f"{n} ranked, Arvada locations only, one location per business. Composite = "
                    f"review-count-weighted average across the platforms with verified data. A place needed "
                    f"verified ratings on <strong>at least 2 platforms</strong> to rank — honest count, no invented Top 10.",
                    '<ol class="rank-list">\n' + "\n".join(food_card(r) for r in ranked) + "\n</ol>",
                    "ranking")
    if watch:
        watch_body = ('<ol class="rank-list">\n' + "\n".join(food_card(r, watch=True) for r in watch) + "\n</ol>")
        watch_sub = ("Seriously killer places that don&rsquo;t qualify for the ranking yet — high on one platform, "
                     "thin or unverified on the others. Labeled, below the ranking, never mixed in. " + (watch_intro or ""))
    else:
        watch_body = ('<div class="race-box"><strong>No ones to watch this round.</strong> Nobody in the '
                      f'{CHECKED} check met the seriously-killer-but-thin bar for this guide, so we did not invent one.</div>')
        watch_sub = ("Seriously killer places that don&rsquo;t qualify for the ranking yet would sit here, labeled "
                     "and below the ranking. This round, there are none.")
    main += section("No. 02", "Ones to watch", watch_sub, watch_body, "ones-to-watch")
    method = f"""<div class="full-method" id="method"><h3>How the scores work</h3>
          <p>Short version: composite = review-count-weighted average of Google, Yelp, and TripAdvisor ratings, using only the platforms with a verified rating and count for that Arvada location. A place needs at least 2 verified platforms to rank. <strong>Ones to watch</strong> sit below the ranking, clearly labeled: seriously killer places that are high on one platform but thin or unverified on the others. Small composite gaps are ties in real life — review counts move daily.</p>
          {f"<p>{LEFT_OFF[key]}</p>" if LEFT_OFF[key] else ""}
          <p>Ratings checked {CHECKED}. These things change, ya know.</p></div>"""
    main += section("No. 03", "Methodology", "", method, "method-sec")
    top = ranked[0]
    main += faq([
        (f"What is the #1 pick for {label.lower()} in Arvada?",
         f"{esc(top['name'])} ({esc(top['address'])}), composite {esc(top['composite_weighted_rating'])} "
         f"across {num(top['total_reviews_used'])} reviews checked {CHECKED}."),
        ("What does &ldquo;one to watch&rdquo; mean?",
         "A seriously killer place that does not qualify for the ranking yet — high on one platform, thin or "
         "unverified on the others, or (Vinny and Marie&rsquo;s) stuck with conflicting duplicate listings. "
         "Ones to watch are labeled and never mixed into the ranking."
         if w else
         "A seriously killer place that does not qualify for the ranking yet. This guide has none this round — "
         "nobody met that bar in the Dec 26, 2026 check."),
        ("How are the scores calculated?",
         "Review-count-weighted average of Google, Yelp, and TripAdvisor ratings, at least 2 verified platforms "
         f"to rank, Arvada locations only. Checked {CHECKED}."),
    ])
    main += CTA
    itemlist = {"@context": "https://schema.org", "@type": "ItemList",
                "name": f"{label} in Arvada", "description": desc, "numberOfItems": n,
                "itemListElement": [
                    {"@type": "ListItem", "position": int(r["rank"]),
                     "item": {"@type": "Restaurant", "name": r["name"],
                              "address": postal(r["address"], "Arvada"),
                              "description": (f"Hello Arvada composite {r['composite_weighted_rating']} across "
                                              f"{int(r['total_reviews_used']):,} Google, Yelp, and TripAdvisor "
                                              f"reviews checked {CHECKED}; per-platform ratings on the card.")}}
                    for r in ranked]}
    replace_page(slug, main, desc,
                 [itemlist, webpage(f"{label} in Arvada — Hello Arvada", desc, slug)])

# ---------------- Oldest restaurants ----------------
assert len(OLDEST) == 12
desc_old = (f"The 12 oldest restaurants and food legends in Arvada, Colorado, in chronological order "
            f"from 1933, every one verified still open {CHECKED}, with founding-date caveats on the cards.")
SINCE = {
 "The Arvada Tavern": "1933",
 "Arvada Villa Italian": "1960",
 "Rheinlander Bakery": "1963",
 "Santeramo's Pizza & Italian Restaurant": "1976 or 1977 (sources conflict)",
 "Randi's Pizza & Italian Restaurant": "March 1977",
 "Home Cookin Cafe": "1978 (single-source year)",
 "La Dolce Vita": "1993",
 "Monterrey House": "about 1995 in Arvada (business since 1948 elsewhere)",
 "George's Cafe": "2004",
 "The Grandview Tavern & Grill": "2004 (reopened April 2026)",
 "Yak and Yeti Restaurant and Brewpub": "2008 in Arvada (business founded 2003 in Westminster)",
 "Bread Winner's Cafe and Catering": "2012 restaurant (catering business since 1992)",
}
OLD_NOTES = {
 "The Arvada Tavern": "First Arvada liquor license, April 7, 1933, and the longest-running bar claim in town. Honest caveat: it reset under new owners in 2012 after a 2010–2012 run as Red Jack&rsquo;s Saloon, so 1933 is the license and the roots, not an unbroken same-name run.",
 "Arvada Villa Italian": "Family-owned pizza and Italian since 1960. Still ranks on the pizza list, which is not bad for a 66-year-old.",
 "Rheinlander Bakery": "German bakery and deli since 1963 — honest label: not a full dinner restaurant. Owners Loren and Luke Naftz since 2021.",
 "Santeramo's Pizza & Italian Restaurant": "<strong>Founding-year conflict, flagged not fudged:</strong> Yelp owner info says since 1976, its own site says since 1977. Either way it sits here in the order; we are not picking a winner without better evidence.",
 "Randi's Pizza & Italian Restaurant": "Opened March 1977, per its own site — which is why it sits right after Santeramo&rsquo;s, whichever of 1976 or 1977 is right.",
 "Home Cookin Cafe": "Since 1978 per the source we checked. Flag: that founding year is single-source, so treat it as the best available date, not gospel.",
 "La Dolce Vita": "Coffeehouse opened 1993, family-run in Olde Town. Also #3 on the coffee list.",
 "Monterrey House": "<strong>Read the date honestly:</strong> the business dates to 1948 in Denver/Edgewater, but the Arvada chapter starts about 1995 per quoted copy — a weak, single-source Arvada year. It is not &ldquo;Arvada since 1948,&rdquo; and this list does not present it that way.",
 "George's Cafe": "Since 2004, open under new ownership after the founders retired; a December 2026 review confirms it is trading.",
 "The Grandview Tavern & Grill": "Trading since 2004 in the 1898 Barth Building, reopened April 2026 under a new chef-owner. The building&rsquo;s age is not the restaurant&rsquo;s tenure, and the card does not pretend otherwise.",
 "Yak and Yeti Restaurant and Brewpub": "Arvada location opened 2008; the business was founded in Westminster in 2003. The historic building is not the tenure either.",
 "Bread Winner's Cafe and Catering": "In business since 1992 as a catering company; the Olde Town restaurant opened in 2012, per its own site. One source says established 1989 — the business&rsquo;s own site wins here, and the disagreement is noted.",
}
old_cards = []
for r in OLDEST:
    old_cards.append(f"""<li class="rank-card">
            <div class="rank-num" aria-hidden="true">{esc(r['chronological_rank'])}</div>
            <div class="rank-body">
              <div class="rank-name">{esc(r['name'])}</div>
              <div class="rank-addr">{esc(r['address'])}</div>
              <span class="rank-comp">Since <strong>{esc(SINCE[r['name']])}</strong></span>
              <div class="rank-break"><b>Verified still open</b> {CHECKED}</div>
              <p class="rank-note">{OLD_NOTES[r['name']]}</p>
            </div>
          </li>""")
main = hero("Guides · Arvada History", ["12 Oldest Arvada", "Restaurant Legends"],
            "Twelve Arvada tables in chronological order, from The Arvada Tavern&rsquo;s 1933 liquor license "
            "to a 2012 Olde Town restaurant with 1992 roots — every one verified still open on Dec 26, 2026. "
            "Where the founding date is shaky, the card says so.",
            ["1933", "1960", "1963", "Olde Town", "Still open", f"Checked {CHECKED}"],
            [("See the list", "#ranking"), ("How dates were decided", "#method")])
main += section("No. 01", "Oldest first: 1933 to 2012",
                "Chronological order by when the Arvada chapter began, not a quality ranking. Two places tie at "
                "2004, so both carry No. 9 and the next is No. 11. A bakery/deli and a coffeehouse are included "
                "and labeled as what they are.",
                '<div class="race-box"><strong>Read the dates honestly.</strong> Building age is not restaurant '
                'tenure (Grandview, Yak and Yeti), a brand date is not an Arvada date (Monterrey House), and one '
                'founding year is in open dispute (Santeramo&rsquo;s, 1976 vs 1977). Every caveat is on its card.</div>'
                '<ol class="rank-list">\n' + "\n".join(old_cards) + "\n</ol>", "ranking")
main += section("No. 02", "How this list was built", "",
                f"""<div class="full-method" id="method"><h3>How dates were decided</h3>
          <p>Sorted by the year the Arvada location or chapter began. Where the business is older than its Arvada presence, both dates are shown. Every place was verified still open on {CHECKED}, and date disagreements are flagged on the cards instead of smoothed over. These things change, ya know — a legend can close, so check before you make a pilgrimage.</p></div>""",
                "method-sec")
main += faq([
    ("What is the oldest restaurant in Arvada?",
     "The Arvada Tavern, with roots in the first Arvada liquor license on April 7, 1933 — with the caveat that "
     "it reset under new owners in 2012 after a run as Red Jack&rsquo;s Saloon. The oldest continuously "
     "family-run table on the list is Arvada Villa Italian, since 1960."),
    ("Why is a bakery on a restaurant list?",
     "Rheinlander Bakery (since 1963) is a German bakery and deli, labeled as such on its card. It has fed "
     "Arvada longer than almost anyone, so it earns the spot with the honest label attached."),
    ("Are they all still open?",
     f"Yes — all 12 were verified still open on {CHECKED}."),
])
main += CTA
old_schema = {"@context": "https://schema.org", "@type": "ItemList",
              "name": "Oldest Restaurants in Arvada", "description": desc_old, "numberOfItems": 12,
              "itemListElement": [
                  {"@type": "ListItem", "position": int(r["chronological_rank"]),
                   "item": {"@type": "Restaurant", "name": r["name"],
                            "address": postal(r["address"], "Arvada"),
                            "description": f"Arvada since {SINCE[r['name']]}. Verified still open {CHECKED}."}}
                  for r in OLDEST]}
replace_page("oldest-restaurants-in-arvada", main, desc_old,
             [old_schema, webpage("Oldest Restaurants in Arvada — Hello Arvada", desc_old,
                                  "oldest-restaurants-in-arvada")])

# ---------------- Home / guides hub / join / thanks ----------------
def patch(path, fn):
    s = path.read_text(encoding="utf-8")
    s2 = fn(s)
    assert "noindex" in s2 and "PREVIEW" in s2, path
    path.write_text(s2, encoding="utf-8")
    print("patched", path.relative_to(ROOT))

def set_meta(s, desc):
    d = html.escape(desc, quote=True)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', rf"\g<1>{d}\g<2>", s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', rf"\g<1>{d}\g<2>", s)
    return s

def set_banner(s, banner):
    return re.sub(r'(<div class="preview-banner" role="note">).*?(</div>)',
                  rf"\g<1>{banner}\g<2>", s, flags=re.S)

HOME_DESC = ("Hello Arvada — Arvada, Colorado community hub: 38 top-rated pros across 14 categories, "
             "best-of food guides ranked by actual reviews, and 12 restaurant legends since 1933. Preview.")
def home_patch(s):
    s = set_meta(s, HOME_DESC)
    s = set_banner(s, BANNER_PARTIAL)
    s = re.sub(r'("description":")[^"]*(")', rf"\g<1>{HOME_DESC}\g<2>", s, count=1)
    for slug, _, label, _, _, _ in CATS:
        s = re.sub(rf'(<a class="cat" href="/{slug}/"><span class="name">.*?</span><span class="go">).*?(</span></a>)',
                   rf"\g<1>{CAT_COUNT[slug]} pros &middot; See the list &rarr;\g<2>", s)
    s = re.sub(r'<details class="how">.*?</details>',
               '<details class="how">\n    <summary>How this directory works</summary>\n'
               '    <p>38 top-rated pros serving Arvada across 14 categories — 41 category listings, because '
               'three pros appear in two categories each and are counted once. Lists run 2 to 4 pros, picked from '
               'customer reviews checked Dec 26, 2026, landscapers only (no snow category). No Featured or '
               'preferred labels; nobody paid to be listed. If you contact a pro through this directory, we may '
               'earn a referral fee.</p>\n  </details>', s, flags=re.S)
    s = s.replace("three or four trusted pros per trade", "two to four trusted pros per trade")
    # Hero wordmap: neighborhood names only, matching Lakewood/Denver pattern
    # (17 names, same class sequence). No businesses, no city name (Patrick, Dec 28, 2026).
    wordmap = """<div class="wordmap" aria-hidden="true">
    <span class="a">Olde Town</span><span class="d">Five Parks</span><span class="c">Candelas</span>
    <span class="b">Leyden Rock</span><span class="e">Lake Arbor</span><span class="d">Scenic Heights</span>
    <span class="c">Westwoods</span><span class="b">Ralston Valley</span><span class="a">Allendale</span>
    <span class="d">Fruitdale</span><span class="c">Arvada West</span><span class="b">Whisper Creek</span>
    <span class="e">Club Crest</span><span class="a">Meadowglen</span><span class="d">Lamar Heights</span>
    <span class="c">Alta Vista</span><span class="b">Pomona Lakes</span>
  </div>"""
    s = re.sub(r'<div class="wordmap" aria-hidden="true">.*?</div>', wordmap, s, flags=re.S)
    cards = {
     "best-pizza": ("Best pizza in Arvada", "9 ranked pizzerias plus 1 one to watch. Benny Blancos leads at 4.645."),
     "best-restaurants": ("Best restaurants", "10 ranked by actual reviews, plus 1 one to watch. Spice Room leads at 4.887."),
     "best-breakfast": ("Best breakfast", "10 ranked, donut shop to diner. OMG Donuts leads at 4.599."),
     "best-coffee": ("Best coffee", "Honest short list: 4 ranked plus 1 one to watch. Sweet Bloom leads at 4.673."),
    }
    for slug, (t, p) in cards.items():
        s = re.sub(rf'<a class="guide" href="/{slug}/">.*?</a>',
                   f'<a class="guide" href="/{slug}/"><h3>{t}</h3><p>{p}</p>'
                   f'<span class="read">Read the guide &rarr;</span></a>', s, flags=re.S)
    best = """<section id="best-of">
  <div class="sec-head"><span class="sec-num">No. 08</span><h2 class="poster">Best places to eat</h2></div>
  <p class="sec-lede">Ranked by the numbers, not by fame — Google, Yelp, and TripAdvisor ratings weighted by how many reviews sit behind each one, plus ones to watch. Checked Dec 26, 2026.</p>
  <ol class="best">
    <li><span class="rank">1</span><div><h3>Spice Room</h3><p>7355 Ralston Rd Unit H, Arvada, CO 80002 — the runaway #1.</p></div><span class="score">4.887</span></li>
    <li><span class="rank">2</span><div><h3>GB Fish &amp; Chips</h3><p>7401 Ralston Rd, Arvada, CO 80002.</p></div><span class="score">4.571</span></li>
    <li><span class="rank">3</span><div><h3>Stone Cellar Bistro</h3><p>7605 Grandview Ave, Arvada, CO 80002 — opened June 2022.</p></div><span class="score">4.546</span></li>
  </ol>"""
    s = re.sub(r'<section id="best-of">.*?</ol>', best, s, flags=re.S)
    s = re.sub(r'(<div class="close">.*?<p>)<strong>The Arvada guide.*?</p>',
               rf"\g<1><strong>The Arvada guide I wish somebody had handed me.</strong> {CTA_TEXT}</p>",
               s, flags=re.S)
    return s
patch(ROOT / "index.html", home_patch)

GUIDE_CARDS = [
 ("oldest-restaurants-in-arvada", "Oldest Restaurants in Arvada", "12 legends in chronological order since 1933, verified still open Dec 26, 2026, caveats on the cards."),
 ("best-restaurants", "Best Restaurants in Arvada", "10 ranked by composite reviews, plus 1 one to watch. Spice Room leads at 4.887."),
 ("best-pizza", "Best Pizza in Arvada", "9 ranked pizzerias, plus 1 one to watch. Benny Blancos leads at 4.645."),
 ("best-coffee", "Best Coffee in Arvada", "4 ranked — honest short list — plus 1 one to watch. Sweet Bloom leads at 4.673."),
 ("best-breakfast", "Best Breakfast in Arvada", "10 ranked, no ones to watch this round. OMG Donuts leads at 4.599."),
 ("best-burgers", "Best Burgers in Arvada", "8 ranked, whole-menu scores flagged. The Arvada Tavern leads at 4.430."),
 ("best-tacos", "Best Tacos in Arvada", "6 ranked, plus 1 one to watch. Wapos Cantina leads at 4.600."),
 ("best-mexican-food", "Best Mexican Food in Arvada", "12 ranked, plus 1 one to watch. Tequila Jalisco leads at 4.680."),
]
PLACEHOLDER_GUIDES = [
 ("moving-to-arvada", "Moving to Arvada"), ("new-resident-101", "New Resident 101"),
 ("things-to-do-in-arvada", "Things to Do in Arvada"),
 ("things-to-do-this-weekend", "Things to Do This Weekend"),
 ("olde-town-arvada", "Olde Town Arvada spotlight"), ("parks-trails", "Parks & Trails"),
 ("farmers-markets", "Farmers Markets"), ("arvada-for-seniors", "Arvada for Seniors"),
 ("best-neighborhoods", "Best Neighborhoods in Arvada"), ("best-schools", "Best Schools in Arvada"),
 ("best-gyms", "Best Gyms in Arvada"), ("best-med-spa", "Best Med Spas in Arvada"),
 ("best-dog-parks", "Best Dog Parks in Arvada"), ("best-hikes", "Best Hikes Near Arvada"),
 ("best-day-trips", "Best Day Trips from Arvada"),
]
desc_guides = ("Arvada guides: 7 food guides with 59 ranked entries and ones to watch, plus 12 oldest "
               f"restaurants since 1933, checked {CHECKED}. Other guides are still placeholder in preview.")
cards_html = "\n".join(
    [f'<a class="guide" href="/{slug}/"><h3>{esc(t)}</h3><p>{esc(p)}</p><span class="read">Read the guide &rarr;</span></a>'
     for slug, t, p in GUIDE_CARDS] +
    [f'<a class="guide" href="/{slug}/"><h3>{esc(t)}</h3><p>PLACEHOLDER — Arvada guide, research pending.</p><span class="read">Read the guide &rarr;</span></a>'
     for slug, t in PLACEHOLDER_GUIDES])
main = hero("Guides", ["Arvada", "Guides"],
            "The food guides are real: 7 ranked lists, 59 ranked entries, ones to watch labeled below each "
            "ranking, plus 12 restaurant legends since 1933. The rest of this hub is still placeholder in "
            "preview — labeled as such, nothing invented.",
            ["Best-of lists", "Ones to watch", "12 legends", "Arvada, Colorado", f"Checked {CHECKED}"],
            [("See the guides", "#guide"), ("Get the free guide", "/join/")])
main += section("No. 01", "All Arvada guides",
                "Food and legends first — those are checked and populated. Placeholder cards say so.",
                f'<div class="guides">{cards_html}</div>', "guide")
main += CTA
guides_schema = {"@context": "https://schema.org", "@type": "ItemList", "name": "Arvada Guides",
                 "description": desc_guides, "numberOfItems": len(GUIDE_CARDS),
                 "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                      "item": {"@type": "WebPage", "name": t,
                                               "url": f"https://helloarvada.co/{slug}/",
                                               "description": p}}
                                     for i, (slug, t, p) in enumerate(GUIDE_CARDS)]}
replace_page("guides", main, desc_guides,
             [guides_schema, webpage("Arvada Guides | Hello Arvada", desc_guides, "guides")],
             banner=BANNER_PARTIAL)

desc_join = ("Join Hello Arvada — the free Arvada guide (ranked restaurants, 12 legends since 1933, "
             "38 top-rated pros) plus one free email a month. Local events, new spots, best-of lists, who to call.")
join_main = hero("Join · Free", ["Join Hello", "Arvada"],
                 "<strong>The Arvada guide I wish somebody had handed me.</strong> Free when you join. Then once "
                 "a month, one short email: new spots opening, best things to do, stuff worth your time. "
                 "No spam, unsubscribe anytime.",
                 ["Monthly email", "Free Arvada guide", "12 legends since 1933", "38 pros", "Who to call"],
                 [("Sign up free", "#signup"), ("What you get", "#what")])
join_main += section("No. 01", "The Arvada guide I wish somebody had handed me",
    "Look. Arvada&rsquo;s got about a thousand &ldquo;best of&rdquo; lists and most of them are written by people who&rsquo;ve never eaten here.</p>"
    "<p class=\"sec-sub\">So we did it the boring way. Pulled the actual reviews, weighted them by how many people bothered to write one, and ranked them: 10 best restaurants, 9 pizzerias, 12 Mexican spots, 10 breakfasts, 8 burger places, 6 taco spots, and an honest 4 coffee shops — plus the seriously killer ones to watch that don&rsquo;t qualify for the rankings yet.</p>"
    "<p class=\"sec-sub\">Then we tracked down the 12 oldest restaurant legends still standing — The Arvada Tavern going back to its 1933 liquor license, Arvada Villa Italian since 1960, Rheinlander Bakery since 1963 — and checked every single one is still open. Then the local pros worth calling when something breaks: 38 top-rated pros across 14 categories, picked from customer reviews.</p>"
    "<p class=\"sec-sub\">Put it all in one free guide. Yours when you join, download on the next page.</p>"
    "<p class=\"sec-sub\">After that, one short email a month. New spots, best things to do, stuff worth your time. That&rsquo;s it. No daily spam, no &ldquo;just bumping this to the top of your inbox&rdquo; nonsense. Arvada gets the guide plus the monthly, and that&rsquo;s the deal.</p>"
    "<p class=\"sec-sub\">Enter your email, get the guide, go eat somewhere good this weekend.</p>"
    "<p class=\"sec-sub\">P.S. The legends list alone is worth it. Places that have been feeding Arvada since 1933 don&rsquo;t stay open by accident. Go while they&rsquo;re still here.", "", "what")
join_main += section("No. 02", "Sign up", "",
    """<div class="race-box" id="signup"><strong>Free guide, right away.</strong>
    Sign up and the next page gives you the free Arvada guide download, plus one email a month after that.</div>
    <form method="post" action="https://api.web3forms.com/submit" aria-label="Hello Arvada monthly signup">
      <input type="hidden" name="access_key" value="44b76cc7-6481-4822-9b1e-736439a4554d">
      <input type="hidden" name="subject" value="Hello Arvada Monthly Signup">
      <input type="hidden" name="redirect" value="https://helloarvada.co/join/thanks/">
      <input type="hidden" name="source" value="join-page">
      <input type="checkbox" name="botcheck" class="hidden" style="display:none">
      <p><label>Email address<br><input type="email" name="email" required placeholder="you@example.com"></label></p>
      <p><button class="btn" type="submit">Sign up free</button></p>
      <div class="fine">Free &middot; Monthly &middot; No spam &middot; Unsubscribe anytime</div>
    </form>""", "signup-sec")
join_main += faq([
    ("How often will you email me?",
     "Once a month, plus the free guide download right after you sign up. That is the whole deal."),
    ("What is in the free guide?",
     "The ranked picks from our 7 food guides, the 12 oldest restaurant legends since 1933, the ones to "
     "watch, and the directory: 38 top-rated pros across 14 categories. Only checked, real content — "
     "no placeholder sections dressed up as finished."),
    ("Is it really free?",
     "Yes. The guide and the monthly email are free; local businesses support the site. No spam, unsubscribe anytime."),
])
join_main += CTA
replace_page("join", join_main, desc_join,
             [webpage("Join Hello Arvada | Hello Arvada", desc_join, "join")])

desc_thanks = ("Thanks for joining Hello Arvada. Download the free Arvada guide — ranked restaurants, "
               "12 legends since 1933, 38 top-rated pros — and get one email a month.")
thanks_main = hero("Thanks", ["Thanks —", "you're in"],
                   "<strong>Here is your free guide.</strong> Download it now: ranked restaurants, pizza, coffee, "
                   "breakfast, tacos, Mexican, and burgers; 12 local legends since 1933; and 38 top-rated "
                   "local pros across 14 categories.",
                   ["Hello Arvada", "Free guide", "12 legends since 1933", "38 pros", "Monthly email"],
                   [("Download the free guide (PDF)", "/guide/hello-arvada-guide.pdf"),
                    ("See the guides", "/guides/")])
thanks_main += section("No. 01", "What happens next", "",
    """<div class="race-box"><strong>Download the free Arvada guide (PDF):</strong>
    <a href="/guide/hello-arvada-guide.pdf" download>hello-arvada-guide.pdf</a> — ranked picks, ones to watch,
    the 12 legends, and who to call, compiled from the guides checked Dec 26, 2026.</div>
    <p class="sec-sub">After that, one email a month: new spots opening, best things to do, stuff worth your time. No spam, unsubscribe anytime. Questions? <a href="mailto:hello@helloarvada.co">hello@helloarvada.co</a> (mailbox set up at launch — this site is still in preview).</p>""",
    "guide")
thanks_main += CTA
replace_page("join/thanks", thanks_main, desc_thanks,
             [webpage("Thanks, you are on the list | Hello Arvada", desc_thanks, "join/thanks")])

# CTA sweep on every remaining page (placeholder pages keep their placeholder body,
# but the guide offer now states the real contents).
OLD_CTA = ("We&rsquo;re ranking the best restaurants the boring way, by actual reviews. "
           "Tracking down the local legends still standing. Finding the local pros worth calling. "
           "Free when you join. Then once a month, one short email: new spots opening, best things "
           "to do, stuff worth your time. No spam.")
for html_path in sorted(ROOT.rglob("*.html")):
    s = html_path.read_text(encoding="utf-8")
    if OLD_CTA in s:
        html_path.write_text(s.replace(OLD_CTA, CTA_TEXT), encoding="utf-8")
        print("cta swept", html_path.relative_to(ROOT))

# llms.txt: populated counts, preview status, page list preserved
llms = (ROOT / "llms.txt").read_text(encoding="utf-8")
pages_part = llms[llms.index("## Pages"):]
(ROOT / "llms.txt").write_text(f"""# Hello Arvada (helloarvada.co) — PREVIEW, not launched

Arvada, Colorado community hub: local guides, best-of lists ranked by actual reviews, and a directory of top-rated home pros. Domain not bought yet; site is noindexed with a preview banner. Directory, 7 food guides, and oldest-restaurants guide populated from research checked Dec 26, 2026; remaining guides are still placeholder.

Hello Arvada is part of Hello Directories. One free guide plus one monthly email (new spots, best things to do). No spam.

Best-of rankings use a Google + Yelp + TripAdvisor composite weighted by review count (minimum 2 verified platforms), with ones to watch labeled below the ranking: 10 restaurants, 9 pizza, 4 coffee, 10 breakfast, 8 burgers, 6 tacos, 12 Mexican — 59 ranked entries. Oldest restaurants: 12 legends in chronological order since 1933, verified still open Dec 26, 2026, founding caveats on the cards.
Directory: 38 top-rated pros serving Arvada across 14 categories (41 category listings; three pros appear in two categories and are counted once), picked from customer reviews, landscapers only. No Featured or preferred labels; nobody paid to be listed.

{pages_part}""", encoding="utf-8")
print("llms.txt updated")
print("DONE counts: directory 41 listings / 38 unique;",
      {c[0]: CAT_COUNT[c[0]] for c in CATS})

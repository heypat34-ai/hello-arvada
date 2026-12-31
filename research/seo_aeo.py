#!/usr/bin/env python3
"""Hello Arvada AIO/AEO/SEO/schema pass (Dec 28, 2026 rule: guides/directories
built for AI Overview/AEO + schema/SEO advantage). Idempotent final pass:
run AFTER research/build_populated.py, before any launch step.

What it does, sitewide: og:site_name/locale/image dims+alt, Twitter cards,
theme-color, one @graph per page (Organization with parentOrganization
Hello Directories, WebSite, WebPage/CollectionPage, BreadcrumbList, plus
ItemList/Article/FAQPage where the visible page earns them), visible
breadcrumbs, trimmed meta descriptions, shortened over-long titles.

Ratings rule: NO AggregateRating anywhere. Food composites are Hello
Arvada's own review-count-weighted score, not a review aggregate; directory
ratings are third-party (Google etc.). Both stay visible on the cards with
sources, and in schema only as plain description text.

Placeholder pages get entity/breadcrumb schema only: no FAQPage/Article/
ItemList until their content is real. Preview noindex/banner/robots stay.
"""
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://helloarvada.co"
CHECKED = "Dec 28, 2026"
CHECKED_ISO = "2026-12-26"  # machine-readable only; visible dates stay US style

# slug -> (question, TL;DR answer-first HTML, related [(href, anchor)])
GUIDES = {
 "best-restaurants": ("What are the best restaurants in Arvada?",
   "<strong>Spice Room is #1</strong> (composite 4.887), ahead of GB Fish &amp; Chips (4.571) and Stone Cellar Bistro (4.546). 10 restaurants ranked by a review-count-weighted Google + Yelp + TripAdvisor composite (at least 2 verified platforms), plus 1 one to watch below the ranking.",
   [("/best-pizza/", "Best pizza in Arvada"), ("/best-mexican-food/", "Best Mexican food in Arvada"), ("/oldest-restaurants-in-arvada/", "12 oldest Arvada restaurant legends")]),
 "best-pizza": ("What is the best pizza in Arvada?",
   "<strong>Benny Blancos Pizza Arvada is #1</strong> (composite 4.645), ahead of Randi’s Pizza &amp; Italian Restaurant (4.483) and Goombas Pizza Grinder. 9 pizzerias ranked by actual reviews, plus 1 one to watch.",
   [("/best-restaurants/", "Best restaurants in Arvada"), ("/best-burgers/", "Best burgers in Arvada"), ("/oldest-restaurants-in-arvada/", "12 oldest Arvada restaurant legends")]),
 "best-coffee": ("What is the best coffee shop in Arvada?",
   "<strong>Sweet Bloom Coffee is #1</strong> (composite 4.673), ahead of Red Silo Coffee Roasters and La Dolce Vita. Honest short list: 4 coffee shops ranked by actual reviews, plus 1 one to watch.",
   [("/best-breakfast/", "Best breakfast in Arvada"), ("/best-restaurants/", "Best restaurants in Arvada"), ("/guides/", "All Arvada guides")]),
 "best-breakfast": ("What is the best breakfast in Arvada?",
   "<strong>OMG Donuts is #1</strong> (composite 4.599), ahead of Bread Winner’s Cafe and Catering and First Watch (W 52nd Ave). 10 breakfast spots ranked by actual reviews; no ones to watch this round.",
   [("/best-coffee/", "Best coffee in Arvada"), ("/best-restaurants/", "Best restaurants in Arvada"), ("/oldest-restaurants-in-arvada/", "12 oldest Arvada restaurant legends")]),
 "best-burgers": ("What are the best burgers in Arvada?",
   "<strong>The Arvada Tavern is #1</strong> (composite 4.430), effectively tied with Bada Bing Grill (4.424), a 0.006 gap is a tie in real life. 8 burger spots ranked by actual reviews; top scores cover whole menus, flagged on the cards.",
   [("/best-restaurants/", "Best restaurants in Arvada"), ("/best-pizza/", "Best pizza in Arvada"), ("/oldest-restaurants-in-arvada/", "12 oldest Arvada restaurant legends")]),
 "best-tacos": ("What are the best tacos in Arvada?",
   "<strong>Wapos Cantina is #1</strong> (composite 4.600), ahead of Teocalli Cocina (4.515) and Bonfire Burritos (Olde Town Arvada). Honest short list: 6 taco spots ranked by actual reviews, plus 1 one to watch.",
   [("/best-mexican-food/", "Best Mexican food in Arvada"), ("/best-restaurants/", "Best restaurants in Arvada"), ("/guides/", "All Arvada guides")]),
 "best-mexican-food": ("What is the best Mexican food in Arvada?",
   "<strong>Tequila Jalisco Family Restaurant is #1</strong> (composite 4.680), ahead of Wapos Cantina (4.600) and Teocalli Cocina. 12 Mexican restaurants ranked by actual reviews, plus 1 one to watch.",
   [("/best-tacos/", "Best tacos in Arvada"), ("/best-restaurants/", "Best restaurants in Arvada"), ("/guides/", "All Arvada guides")]),
 "oldest-restaurants-in-arvada": ("What is the oldest restaurant in Arvada?",
   "<strong>The Arvada Tavern is the oldest</strong>, with roots in the first Arvada liquor license on April 7, 1933 (reset under new owners in 2012, caveat on its card). 12 legends in chronological order to 2012, every one verified still open Dec 28, 2026.",
   [("/best-restaurants/", "Best restaurants in Arvada"), ("/best-pizza/", "Best pizza in Arvada"), ("/guides/", "All Arvada guides")]),
}
# slug -> (label, trade, related)
CATS = {
 "plumbers": ("Plumbers", "plumbers", [("/sewer-line-drain/", "Best sewer &amp; drain pros in Arvada"), ("/hvac/", "Best HVAC pros in Arvada"), ("/directory/", "All 14 directory categories")]),
 "electricians": ("Electricians", "electricians", [("/handyman/", "Best handyman pros in Arvada"), ("/general-contractors/", "Best general contractors in Arvada"), ("/directory/", "All 14 directory categories")]),
 "hvac": ("HVAC Companies", "HVAC pros", [("/plumbers/", "Best plumbers in Arvada"), ("/appliance-repair/", "Best appliance repair in Arvada"), ("/directory/", "All 14 directory categories")]),
 "handyman": ("Handyman Services", "handyman pros", [("/painters/", "Best painters in Arvada"), ("/general-contractors/", "Best general contractors in Arvada"), ("/directory/", "All 14 directory categories")]),
 "general-contractors": ("General Contractors", "general contractors", [("/painters/", "Best painters in Arvada"), ("/handyman/", "Best handyman pros in Arvada"), ("/directory/", "All 14 directory categories")]),
 "painters": ("Painters", "painters", [("/handyman/", "Best handyman pros in Arvada"), ("/general-contractors/", "Best general contractors in Arvada"), ("/directory/", "All 14 directory categories")]),
 "appliance-repair": ("Appliance Repair", "appliance repair pros", [("/hvac/", "Best HVAC pros in Arvada"), ("/handyman/", "Best handyman pros in Arvada"), ("/directory/", "All 14 directory categories")]),
 "sewer-line-drain": ("Sewer & Drain Pros", "sewer & drain pros", [("/plumbers/", "Best plumbers in Arvada"), ("/cleanout-hauling/", "Best cleanout &amp; hauling in Arvada"), ("/directory/", "All 14 directory categories")]),
 "landscapers": ("Landscapers", "landscapers", [("/pest-control/", "Best pest control in Arvada"), ("/cleanout-hauling/", "Best cleanout &amp; hauling in Arvada"), ("/directory/", "All 14 directory categories")]),
 "pest-control": ("Pest Control", "pest control pros", [("/landscapers/", "Best landscapers in Arvada"), ("/cleanout-hauling/", "Best cleanout &amp; hauling in Arvada"), ("/directory/", "All 14 directory categories")]),
 "movers": ("Movers", "movers", [("/senior-move-managers/", "Best senior move managers in Arvada"), ("/cleanout-hauling/", "Best cleanout &amp; hauling in Arvada"), ("/directory/", "All 14 directory categories")]),
 "senior-move-managers": ("Senior Move Managers", "senior move managers", [("/estate-sales/", "Best estate sales in Arvada"), ("/movers/", "Best movers in Arvada"), ("/directory/", "All 14 directory categories")]),
 "estate-sales": ("Estate Sale Companies", "estate sale companies", [("/senior-move-managers/", "Best senior move managers in Arvada"), ("/cleanout-hauling/", "Best cleanout &amp; hauling in Arvada"), ("/directory/", "All 14 directory categories")]),
 "cleanout-hauling": ("Cleanout & Hauling", "cleanout & hauling pros", [("/movers/", "Best movers in Arvada"), ("/estate-sales/", "Best estate sales in Arvada"), ("/directory/", "All 14 directory categories")]),
}
DESCRIPTIONS = {
 '': 'Hello Arvada is your guide to Arvada, Colorado: best restaurants ranked by actual reviews, things to do, 12 restaurant legends since 1933, and 38 top-rated local pros.',
 'directory': "38 top-rated local pros in Arvada, Colorado across 14 categories, picked from customer reviews, with ratings and phone numbers from each business's own website.",
 'guides': 'Arvada, Colorado guides ranked by actual reviews: 59 entries across 7 food guides, ones to watch, and 12 oldest restaurants since 1933.',
 'join': 'Get the free Hello Arvada guide to Arvada, Colorado: ranked restaurants, 12 legends since 1933, 38 top-rated pros, plus one short email a month. No spam.',
 'oldest-restaurants-in-arvada': 'The 12 oldest restaurants in Arvada, Colorado, from 1933 to 2012, every one verified still open, with founding-date caveats on each card.',
 'best-day-trips': 'Best day trips from Arvada, Colorado: Golden, Red Rocks, Boulder, Georgetown Loop Railroad, Evergreen Lake, Estes Park, and Denver by G Line. Hours, fees, and rules.',
 'best-hikes': 'Best hikes near Arvada, Colorado: Two Ponds and Ralston Creek in town, plus North Table Mountain, White Ranch, Mount Galbraith, and Apex. Miles, hours, and fees.',
 'best-neighborhoods': 'The 6 best neighborhoods in Arvada, Colorado, from Village of Five Parks to Olde Town, plus value ones to watch.',
}
# Dec 29, 2026 heading sweep: every title carries city + state + intent.
TITLES = {
 '': 'Hello Arvada | Arvada, Colorado Guides, Restaurants and Local Pros',
 'ai-snapshot': 'Free AI Snapshot for Arvada, Colorado Businesses | Hello Arvada',
 'ai-snapshot/thanks': 'Thanks, snapshot requested | Hello Arvada',
 'appliance-repair': 'Best Appliance Repair in Arvada, Colorado | Hello Arvada',
 'arvada-for-seniors': 'Arvada, Colorado for Seniors: Programs, Tax Help and Downsizing | Hello Arvada',
 'arvada-housing-market': 'Arvada, Colorado Housing Market: Home Prices and Days on Market | Hello Arvada',
 'arvada-property-taxes': 'Arvada, Colorado Property Taxes Explained: Rates and Due Dates | Hello Arvada',
 'best-breakfast': 'Best Breakfast in Arvada, Colorado | Hello Arvada',
 'best-burgers': 'Best Burgers in Arvada, Colorado | Hello Arvada',
 'best-coffee': 'Best Coffee Shops in Arvada, Colorado | Hello Arvada',
 'best-day-trips': 'Best Day Trips from Arvada, Colorado | Hello Arvada',
 'best-dog-parks': 'Best Dog Parks in Arvada, Colorado | Hello Arvada',
 'best-gyms': 'Best Gyms in Arvada, Colorado | Hello Arvada',
 'best-hikes': 'Best Hikes Near Arvada, Colorado | Hello Arvada',
 'best-med-spa': 'Best Med Spas in Arvada, Colorado | Hello Arvada',
 'best-mexican-food': 'Best Mexican Food in Arvada, Colorado | Hello Arvada',
 'best-neighborhoods': 'Best Neighborhoods in Arvada, Colorado | Hello Arvada',
 'best-pizza': 'Best Pizza in Arvada, Colorado | Hello Arvada',
 'best-restaurants': 'Best Restaurants in Arvada, Colorado | Hello Arvada',
 'best-schools': 'Best Schools in Arvada, Colorado | Hello Arvada',
 'best-tacos': 'Best Tacos in Arvada, Colorado | Hello Arvada',
 'cleanout-hauling': 'Best Cleanout & Hauling in Arvada, Colorado | Hello Arvada',
 'cost-to-sell-a-house-in-arvada': 'How Much Does It Cost to Sell a House in Arvada, Colorado? | Hello Arvada',
 'directory': 'Top-Rated Local Pros in Arvada, Colorado | Hello Arvada',
 'directory/join': 'Get Your Business Listed in Arvada, Colorado | Hello Arvada',
 'directory/join/thanks': 'Thanks, directory signup received | Hello Arvada',
 'downsizing-in-arvada': 'Downsizing in Arvada, Colorado: Costs, Taxes and Timing | Hello Arvada',
 'electricians': 'Best Electricians in Arvada, Colorado | Hello Arvada',
 'estate-sales': 'Best Estate Sale Companies in Arvada, Colorado | Hello Arvada',
 'farmers-markets': 'Farmers Markets in Arvada, Colorado | Hello Arvada',
 'general-contractors': 'Best General Contractors in Arvada, Colorado | Hello Arvada',
 'guides': 'Arvada, Colorado Guides: Best Restaurants, Things to Do and Local Pros | Hello Arvada',
 'handyman': 'Best Handyman Services in Arvada, Colorado | Hello Arvada',
 'how-long-to-sell-a-house-in-arvada': 'How Long Does It Take to Sell a House in Arvada, Colorado? | Hello Arvada',
 'hvac': 'Best HVAC Companies in Arvada, Colorado | Hello Arvada',
 'join': 'Join Hello Arvada: Free Arvada, Colorado Guide and Monthly Email',
 'join/thanks': 'Thanks, you are on the list | Hello Arvada',
 'landscapers': 'Best Landscapers in Arvada, Colorado | Hello Arvada',
 'movers': 'Best Movers in Arvada, Colorado | Hello Arvada',
 'moving-to-arvada': 'Moving to Arvada, Colorado: Homes, Neighborhoods and Schools | Hello Arvada',
 'new-resident-101': 'Moving to Arvada, Colorado: New Resident Guide | Hello Arvada',
 'olde-town-arvada': 'Olde Town Arvada, Colorado: Shops, Restaurants and History | Hello Arvada',
 'oldest-restaurants-in-arvada': '12 Oldest Restaurants in Arvada, Colorado | Hello Arvada',
 'painters': 'Best Painters in Arvada, Colorado | Hello Arvada',
 'parks-trails': 'Parks and Trails in Arvada, Colorado | Hello Arvada',
 'pest-control': 'Best Pest Control in Arvada, Colorado | Hello Arvada',
 'plumbers': 'Best Plumbers in Arvada, Colorado | Hello Arvada',
 'privacy': 'Hello Arvada Privacy Policy',
 'real-estate': 'Arvada, Colorado Real Estate: Housing Market, Selling Costs and Downsizing | Hello Arvada',
 'sell-your-house-fast': 'Sell Your House Fast in Arvada, Colorado | Hello Arvada',
 'selling-your-home-in-arvada': 'Selling Your Home in Arvada, Colorado: A Step-by-Step Guide | Hello Arvada',
 'senior-downsizing': 'Senior Downsizing in Arvada, Colorado: A Step-by-Step Guide | Hello Arvada',
 'senior-downsizing/first-christmas-in-a-smaller-place': 'The First Christmas After Downsizing in Arvada, Colorado | Hello Arvada',
 'senior-move-managers': 'Best Senior Move Managers in Arvada, Colorado | Hello Arvada',
 'sewer-line-drain': 'Best Sewer & Drain Pros in Arvada, Colorado | Hello Arvada',
 'terms': 'Hello Arvada Terms of Use',
 'things-to-do-in-arvada': 'Things to Do in Arvada, Colorado | Hello Arvada',
 'things-to-do-this-weekend': 'Things to Do in Arvada, Colorado This Weekend | Hello Arvada',
}
GUIDE_SLUGS = set(GUIDES) | {"best-neighborhoods", "best-schools", "best-gyms",
    "best-med-spa", "best-dog-parks", "best-hikes", "best-day-trips",
    "moving-to-arvada", "new-resident-101", "things-to-do-in-arvada",
    "things-to-do-this-weekend", "olde-town-arvada", "parks-trails",
    "farmers-markets", "arvada-for-seniors"}
REALESTATE_SLUGS = {"arvada-housing-market", "arvada-property-taxes",
    "cost-to-sell-a-house-in-arvada", "how-long-to-sell-a-house-in-arvada",
    "sell-your-house-fast", "selling-your-home-in-arvada",
    "downsizing-in-arvada", "senior-downsizing"}

def esc(s): return html.escape(str(s), quote=True)
def text_of(fragment):
    t = re.sub(r"<[^>]+>", " ", fragment)
    return " ".join(html.unescape(t).split())

def slug_of(path):
    r = str(path.parent.relative_to(ROOT))
    return "" if r == "." else r

def crumbs(slug, title):
    """[(name, url-or-None)] Home first, current last (no url)."""
    name = re.split(r"\s+[|—]\s+", title)[0].strip()
    trail = [("Hello Arvada", BASE + "/")]
    if slug in GUIDE_SLUGS:
        trail.append(("Arvada Guides", BASE + "/guides/"))
    elif slug in CATS or slug.startswith("directory/"):
        trail.append(("Directory", BASE + "/directory/"))
        if slug == "directory/join/thanks":
            trail.append(("Get Listed", BASE + "/directory/join/"))
    elif slug in REALESTATE_SLUGS:
        trail.append(("Arvada Real Estate", BASE + "/real-estate/"))
    elif slug == "join/thanks":
        trail.append(("Join Hello Arvada", BASE + "/join/"))
    elif slug.startswith("senior-downsizing/"):
        trail.append(("Senior Downsizing in Arvada, Colorado", BASE + "/senior-downsizing/"))
    elif slug == "ai-snapshot/thanks":
        trail.append(("Free AI Snapshot", BASE + "/ai-snapshot/"))
    trail.append((name, None))
    return trail

def fix_address(item):
    a = item.get("address")
    if not isinstance(a, dict):
        return
    street = a.get("streetAddress", "")
    m = re.match(r"^(.*?),\s*([^,]+),\s*CO\s+(\d{5})$", street)
    if m:
        a["streetAddress"] = m.group(1)
        a["addressLocality"] = m.group(2)
        a["postalCode"] = m.group(3)
    a.setdefault("addressRegion", "CO")
    a.setdefault("addressCountry", "US")

def clean_itemlist(ld, slug):
    """Strip AggregateRating; keep ratings as sourced description text."""
    ld = json.loads(json.dumps(ld))
    ld.pop("@context", None)
    ld["@id"] = f"{BASE}/{slug}/#itemlist" if slug else BASE + "/#itemlist"
    ld["itemListOrder"] = "https://schema.org/ItemListOrderAscending"
    for entry in ld.get("itemListElement", []):
        item = entry.get("item", {})
        rating = item.pop("aggregateRating", None)
        fix_address(item)
        if slug == "best-coffee" and item.get("@type") == "Restaurant":
            item["@type"] = "CafeOrCoffeeShop"
        if item.get("@type") == "LocalBusiness":
            item["areaServed"] = {"@type": "City", "name": "Arvada",
                                  "address": {"@type": "PostalAddress",
                                              "addressLocality": "Arvada",
                                              "addressRegion": "CO",
                                              "addressCountry": "US"}}
            tel = re.sub(r"\D", "", item.get("telephone", ""))
            if len(tel) == 10:
                item["telephone"] = f"+1-{tel[:3]}-{tel[3:6]}-{tel[6:]}"
        if rating and slug in GUIDES:
            note = (f"Hello Arvada composite {rating['ratingValue']} across "
                    f"{int(rating['reviewCount']):,} Google, Yelp, and TripAdvisor "
                    f"reviews; per-platform ratings on the card.")
            item["description"] = note
    return ld

def faq_schema(page_html):
    pairs = re.findall(
        r'<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>', page_html, re.S)
    pairs = [(text_of(q), text_of(a)) for q, a in pairs]
    pairs = [(q, a) for q, a in pairs if "PLACEHOLDER" not in q + a]
    if not pairs:
        return None
    return {"@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}}
                           for q, a in pairs]}

def tldr_block(question, answer_html):
    return f"""<section class="wrap tldr-wrap" aria-label="Quick answer">
        <div class="tldr-box">
          <h2 class="tldr-q">TL;DR: {esc(question)}</h2>
          <p>{answer_html}</p>
        </div>
      </section>
      """

def related_block(links):
    items = " · ".join(f'<a href="{h}">{a}</a>' for h, a in links)
    return f"""<section class="block wrap related-sec" aria-label="Related guides">
        <div class="sec-head"><span class="no">Next</span><h2>Keep exploring Arvada</h2></div>
        <p class="sec-sub">{items}</p>
      </section>
      """

def process(path):
    slug = slug_of(path)
    url = BASE + (f"/{slug}/" if slug else "/")
    s = path.read_text(encoding="utf-8")
    orig = s

    # --- title / description ---
    title = text_of(re.search(r"<title>(.*?)</title>", s, re.S).group(1))
    if slug in TITLES:
        title = TITLES[slug]
        s = re.sub(r"<title>.*?</title>", f"<title>{esc(title)}</title>", s, flags=re.S)
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
                   rf"\g<1>{esc(title)}\g<2>", s)
    desc = text_of(re.search(r'<meta name="description" content="([^"]*)"', s).group(1))
    desc = desc.replace("ranked by a review-count-weighted composite of Google, Yelp, and TripAdvisor",
                        "ranked by actual reviews")
    if slug in DESCRIPTIONS:
        desc = DESCRIPTIONS[slug]
    elif slug in GUIDES and slug != "oldest-restaurants-in-arvada":
        label = re.split(r"\s+[|—]\s+", title)[0]
        n = len(re.findall(r'class="rank-card"', s.split('id="ones-to-watch"')[0])) - 0
        watch = 1 if "plus 1 one to watch" in desc else 0
        noun = {"best-restaurants":"restaurants","best-pizza":"pizza places","best-coffee":"coffee shops","best-breakfast":"breakfast spots","best-burgers":"burger spots","best-tacos":"taco spots","best-mexican-food":"Mexican restaurants"}[slug]
        desc = (f"The {n} best {noun} in Arvada, Colorado, ranked by a review-count-weighted "
                f"Google, Yelp, and TripAdvisor composite"
                + (", plus 1 one to watch" if watch else "")
                + ".")
    elif slug in CATS:
        label, trade, _ = CATS[slug]
        n = len(re.findall(r'class="rank-card"', s))
        desc = (f"Best {label} in Arvada, Colorado: {n} top-rated {trade} serving Arvada, "
                f"picked from customer reviews. Ratings + phone numbers.")
    assert len(desc) <= 170, (slug, len(desc), desc)
    for pat in (r'(<meta name="description" content=")[^"]*(")',
                r'(<meta property="og:description" content=")[^"]*(")'):
        s = re.sub(pat, rf"\g<1>{esc(desc)}\g<2>", s)

    # --- social / head extras (idempotent: strip ours, re-add) ---
    s = re.sub(r'\s*<meta (?:property="og:(?:site_name|locale|image:alt|image:width|image:height)"|name="(?:twitter:[^"]+|theme-color)") content="[^"]*" ?/>', "", s)
    og_type = "article" if slug in GUIDES else "website"
    s = re.sub(r'(<meta property="og:type" content=")[^"]*(")', rf"\g<1>{og_type}\g<2>", s)
    extras = "\n".join([
        '    <meta property="og:site_name" content="Hello Arvada" />',
        '    <meta property="og:locale" content="en_US" />',
        '    <meta property="og:image:width" content="1200" />',
        '    <meta property="og:image:height" content="630" />',
        '    <meta property="og:image:alt" content="Hello Arvada: Arvada, Colorado guides and local pros" />',
        '    <meta name="twitter:card" content="summary_large_image" />',
        f'    <meta name="twitter:title" content="{esc(title)}" />',
        f'    <meta name="twitter:description" content="{esc(desc)}" />',
        f'    <meta name="twitter:image" content="{BASE}/og-image.png?v=20261229" />',
        '    <meta name="twitter:image:alt" content="Hello Arvada: Arvada, Colorado guides and local pros" />',
        '    <meta name="theme-color" content="#532236" />',
    ])
    s = re.sub(r'(<meta property="og:image" content="[^"]*" ?/>)', rf"\g<1>\n{extras}", s, count=1)
    s = s.replace("/assets/scher.css?v=20261230", "/assets/scher.css?v=20261230").replace("/assets/scher.css?v=20261230", "/assets/scher.css?v=20261230")

    # --- visible breadcrumb (not home) ---
    trail = crumbs(slug, title)
    s = re.sub(r'\s*<nav class="breadcrumb[^"]*"[^>]*>.*?</nav>\s*', "\n      ", s, flags=re.S)
    if slug:
        parts = []
        for name, href in trail:
            parts.append(f'<a href="{href.replace(BASE, "") or "/"}">{esc(name)}</a>'
                         if href else f'<span aria-current="page">{esc(name)}</span>')
        nav = ('<nav class="breadcrumb wrap" aria-label="Breadcrumb">'
               + ' <span aria-hidden="true">&gt;</span> '.join(parts) + "</nav>\n      ")
        s = s.replace("<main>\n<", "<main>\n      <", 1)
        s = s.replace("<main>\n      ", "<main>\n      " + nav, 1)
        assert 'class="breadcrumb' in s, slug

    # --- TL;DR answer-first + related links (populated pages only) ---
    s = re.sub(r'\s*<section class="wrap tldr-wrap".*?</section>\s*', "\n      ", s, flags=re.S)
    s = re.sub(r'\s*<section class="block wrap related-sec".*?</section>\s*', "\n      ", s, flags=re.S)
    tldr = related = None
    if slug in GUIDES:
        q, a, links = GUIDES[slug]
        tldr, related = tldr_block(q, a), related_block(links)
    elif slug in CATS:
        label, trade, links = CATS[slug]
        names = [text_of(x) for x in re.findall(r'<div class="rank-name">(.*?)</div>', s, re.S)]
        joined = ", ".join(names[:-1]) + f", and {names[-1]}" if len(names) > 1 else names[0]
        a = (f"<strong>{len(names)} top-rated {trade} serving Arvada:</strong> {esc(joined)}. "
             f"Picked from customer reviews, Google plus a second platform where "
             f"verified, flagged on the card where not. No Featured spots, nobody paid to be listed. "
             f"Phone numbers come from each business’s own website.")
        tldr = tldr_block(f"Who are the best {trade} in Arvada?", a)
        related = related_block(links)
    elif slug == "directory":
        a = ("<strong>38 top-rated pros across 14 categories</strong> (41 category listings; three pros "
             "appear in two categories and count once), picked from customer reviews. "
             "Landscapers only, no Featured or preferred labels, nobody paid to be listed.")
        tldr = tldr_block("Who should you call in Arvada?", a)
    # TL;DR homepage-only like Lakewood/Denver (Patrick Dec 28, 2026); never insert on guides.
    if related:
        s, n = re.subn(r'(<div class="wrap">\s*<div class="news-cta">)', related + r"\g<1>", s, count=1)
        assert n == 1, slug

    # --- schema @graph ---
    old_blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    itemlist = None
    for b in old_blocks:
        d = json.loads(b)
        for node in (d.get("@graph", [d]) if isinstance(d, dict) else []):
            if isinstance(node, dict) and node.get("@type") == "ItemList":
                itemlist = clean_itemlist(node, slug)
    if itemlist:
        itemlist["description"] = desc
    org = {"@type": "Organization", "@id": BASE + "/#organization",
           "name": "Hello Arvada", "url": BASE + "/",
           "logo": BASE + "/assets/favicon.png", "image": BASE + "/og-image.png?v=20261229",
           "description": "Arvada, Colorado community hub: local guides, best-of lists ranked by actual reviews, and a directory of top-rated home pros.",
           "parentOrganization": {"@type": "Organization", "name": "Hello Directories"},
           "areaServed": {"@type": "City", "name": "Arvada",
                          "address": {"@type": "PostalAddress", "addressLocality": "Arvada",
                                      "addressRegion": "CO", "addressCountry": "US"}}}
    website = {"@type": "WebSite", "@id": BASE + "/#website", "name": "Hello Arvada",
               "url": BASE + "/", "inLanguage": "en-US",
               "publisher": {"@id": BASE + "/#organization"}}
    page_type = "CollectionPage" if (slug in CATS or slug in ("directory", "guides")) else "WebPage"
    webpage = {"@type": page_type, "@id": url + "#webpage", "url": url,
               "name": title, "description": desc, "inLanguage": "en-US",
               "isPartOf": {"@id": BASE + "/#website"},
               "about": {"@type": "City", "name": "Arvada",
                         "address": {"@type": "PostalAddress", "addressLocality": "Arvada",
                                     "addressRegion": "CO", "addressCountry": "US"}},
               "primaryImageOfPage": BASE + "/og-image.png?v=20261229"}
    if slug in GUIDES or slug in CATS or slug in ("directory", "guides", "join", "join/thanks"):
        webpage["dateModified"] = CHECKED_ISO
    if itemlist:
        webpage["mainEntity"] = {"@id": itemlist["@id"]}
    graph = [org, website, webpage]
    if slug:
        graph.append({"@type": "BreadcrumbList", "@id": url + "#breadcrumb",
                      "itemListElement": [
                          {"@type": "ListItem", "position": i + 1, "name": name,
                           **({"item": href} if href else {})}
                          for i, (name, href) in enumerate(trail)]})
        webpage["breadcrumb"] = {"@id": url + "#breadcrumb"}
    if slug in GUIDES:
        graph.append({"@type": "Article", "@id": url + "#article",
                      "headline": re.split(r"\s+[|—]\s+", title)[0],
                      "description": desc, "image": BASE + "/og-image.png?v=20261229",
                      "dateModified": CHECKED_ISO, "inLanguage": "en-US",
                      "author": {"@id": BASE + "/#organization"},
                      "publisher": {"@id": BASE + "/#organization"},
                      "mainEntityOfPage": {"@id": url + "#webpage"},
                      "about": {"@type": "City", "name": "Arvada"}})
    if itemlist:
        graph.append(itemlist)
    faq = faq_schema(s)
    if faq:
        faq["@id"] = url + "#faq"
        graph.append(faq)
    block = ('<script type="application/ld+json">\n    '
             + json.dumps({"@context": "https://schema.org", "@graph": graph},
                          indent=2, ensure_ascii=False)
             + "\n    </script>")
    s = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", s, flags=re.S)
    s = re.sub(r"\s*</head>", "\n  </head>", s, count=1)
    s = s.replace("</head>", "    " + block + "\n  </head>", 1)
    s = s.replace('</div><section class="wrap tldr-wrap"', '</div>\n      <section class="wrap tldr-wrap"')
    s = s.replace('</section><section class="block wrap related-sec"', '</section>\n      <section class="block wrap related-sec"')

    assert "noindex" in s and "PREVIEW" in s, slug
    assert "AggregateRating" not in s, slug
    if s != orig:
        path.write_text(s, encoding="utf-8")
    print("seo", slug or "(home)", "faq" if faq else "-", "itemlist" if itemlist else "-")

for p in sorted(ROOT.rglob("index.html")):
    process(p)
print("DONE")

# --- sitemap.xml + llms.txt (preview: thanks pages excluded) ---
def site_files():
    slugs = sorted(slug_of(p) for p in ROOT.rglob("index.html"))
    public = [s for s in slugs if not s.endswith("thanks")]
    urls = [BASE + (f"/{s}/" if s else "/") for s in public]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          "<!-- PREVIEW sitemap for helloarvada.co (domain not bought, site noindexed).",
          "     Thanks pages excluded. Submit only at launch, after placeholder",
          "     pages are populated or removed (see LAUNCH-PACKET.md). -->",
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{u}</loc><lastmod>{CHECKED_ISO}</lastmod></url>" for u in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap.xml").write_text("\n".join(sm) + "\n", encoding="utf-8")

    guide_lines = [
        "- Best restaurants in Arvada, Colorado: Spice Room #1 (composite 4.887), 10 ranked + 1 one to watch: " + BASE + "/best-restaurants/",
        "- Best pizza in Arvada, Colorado: Benny Blancos Pizza Arvada #1 (4.645), 9 ranked + 1 one to watch: " + BASE + "/best-pizza/",
        "- Best coffee shops in Arvada, Colorado: Sweet Bloom Coffee #1 (4.673), 4 ranked + 1 one to watch: " + BASE + "/best-coffee/",
        "- Best breakfast in Arvada, Colorado: OMG Donuts #1 (4.599), 10 ranked: " + BASE + "/best-breakfast/",
        "- Best burgers in Arvada, Colorado: The Arvada Tavern #1 (4.430), 8 ranked: " + BASE + "/best-burgers/",
        "- Best tacos in Arvada, Colorado: Wapos Cantina #1 (4.600), 6 ranked + 1 one to watch: " + BASE + "/best-tacos/",
        "- Best Mexican food in Arvada, Colorado: Tequila Jalisco Family Restaurant #1 (4.680), 12 ranked + 1 one to watch: " + BASE + "/best-mexican-food/",
        "- 12 oldest restaurants in Arvada, Colorado: 12 legends in chronological order since 1933, verified still open Dec 28, 2026: " + BASE + "/oldest-restaurants-in-arvada/",
    ]
    cat_lines = [f"- Best {label} in Arvada, Colorado: {BASE}/{slug}/"
                 for slug, (label, _t, _r) in CATS.items()]
    llms = f"""# Hello Arvada (helloarvada.co): PREVIEW, not launched

Arvada, Colorado community hub: local guides, best-of lists ranked by actual reviews, and a directory of top-rated home pros. Directory, 7 food guides, oldest-restaurants guide, neighborhood and school guides, things-to-do guides, senior and real-estate guides.

Hello Arvada is part of Hello Directories. One free guide plus one monthly email (new spots, best things to do). No spam.

## How rankings work
Best-of rankings use a Google + Yelp + TripAdvisor composite weighted by review count (minimum 2 verified platforms), with ones to watch labeled below the ranking: 10 restaurants, 9 pizza, 4 coffee, 10 breakfast, 8 burgers, 6 tacos, 12 Mexican, 59 ranked entries. Composite scores are Hello Arvada's own calculation, not a platform rating; per-platform ratings and counts are on each card. Oldest restaurants: 12 legends in chronological order since 1933, verified still open Dec 28, 2026, founding caveats on the cards.
Directory: 38 top-rated pros serving Arvada across 14 categories (41 category listings; three pros appear in two categories and are counted once), picked from customer reviews, landscapers only. No Featured or preferred labels; nobody paid to be listed. Phone numbers come from each business's own website.

## Guides
{chr(10).join(guide_lines)}
- All Arvada, Colorado guides: {BASE}/guides/

## Directory (38 pros, 14 categories)
- Top-rated local pros in Arvada, Colorado: {BASE}/directory/
{chr(10).join(cat_lines)}

## Pages
{chr(10).join('- ' + u for u in urls)}
"""
    (ROOT / "llms.txt").write_text(llms, encoding="utf-8")
    print("sitemap + llms:", len(urls), "urls")

site_files()

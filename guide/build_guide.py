#!/usr/bin/env python3
"""Build guide/hello-arvada-guide.pdf from populated Hello Arvada content.
Compiled Dec 26, 2026 from research CSVs (directory, 7 food guides, oldest
restaurants — all checked Dec 26, 2026). Only real, checked content: no
neighborhoods/things-to-do sections until that research exists.
Run: ~/workspace/.venv-vault/bin/python guide/build_guide.py
(that venv has reportlab, as used for Hello Denver's guide)
"""
import csv, html, os
from collections import defaultdict
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, HRFlowable)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def load(name):
    with open(os.path.join(ROOT, "research", name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
DIR, GUIDES, OLDEST = load("directory-candidates.csv"), load("guides-sources.csv"), load("oldest-restaurants.csv")
PASS = [r for r in DIR if r["verdict"].startswith("pass")]
assert len(PASS) == 41 and len(set(r["business"] for r in PASS)) == 38
BYCAT = defaultdict(list)
for r in PASS: BYCAT[r["category"]].append(r)

BURGUNDY = HexColor("#532236"); NAVY = HexColor("#1B4174"); CREAM = HexColor("#FAF3E3")
SUNSET = HexColor("#E8871E"); SUNSET_TEXT = HexColor("#A64D00"); INK = HexColor("#241A1E"); MUTED = HexColor("#5C4F4A")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hello-arvada-guide.pdf")
esc = lambda s: html.escape(str(s), quote=False)

def S(name, **kw):
    base = dict(fontName="Helvetica", textColor=INK, alignment=TA_LEFT, leading=15)
    base.update(kw); return ParagraphStyle(name, **base)
h1 = S("h1", fontName="Helvetica-Bold", fontSize=30, leading=32, textColor=BURGUNDY)
h2 = S("h2", fontName="Helvetica-Bold", fontSize=16, leading=19, textColor=BURGUNDY, spaceBefore=6, spaceAfter=4)
body = S("body", fontSize=10, leading=13.5, spaceAfter=6)
small = S("small", fontSize=8.5, leading=11.5, textColor=MUTED, spaceAfter=4)
card_t = S("ct", fontName="Helvetica-Bold", fontSize=11, leading=13)
card_n = S("cn", fontSize=9, leading=12)

def cards(items):
    rows = [[Paragraph(f'<font color="#A64D00"><b>{i}</b></font>', card_t),
             Paragraph(f"{esc(n)}<br/><font color=\"#1B4174\" size=\"8.5\">{esc(a)}</font><br/>{note}", card_n)]
            for i, (n, a, note) in enumerate(items, 1)]
    t = Table(rows, colWidths=[0.35 * inch, 6.65 * inch])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), white),
        ("BOX", (0, 0), (-1, -1), 0.75, BURGUNDY),
        ("INNERGRID", (0, 0), (-1, -1), 0.4, HexColor("#E0CFA8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
    return t

def section(title, intro, items, source):
    return [Paragraph(title, h2), Paragraph(intro, body), cards(items),
            Spacer(1, 6), Paragraph(source, small)]

def ranked(guide, n=None):
    rows = sorted([r for r in GUIDES if r["guide"] == guide and r["rank_status"] == "ranked"],
                  key=lambda r: int(r["rank"]))
    return rows[:n] if n else rows

def pick(r, note=""):
    return (r["name"], r["address"],
            f"Composite {r['composite_weighted_rating']} across {int(r['total_reviews_used']):,} reviews. {note}".strip())

def footer(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(CREAM); canvas.rect(0, 0, LETTER[0], LETTER[1], fill=1, stroke=0)
    canvas.setFillColor(MUTED); canvas.setFont("Helvetica", 8)
    canvas.drawString(0.75 * inch, 0.5 * inch,
                      "hello. arvada  ·  helloarvada.co  ·  Hello Arvada is part of Hello Directories.  PREVIEW")
    canvas.drawRightString(LETTER[0] - 0.75 * inch, 0.5 * inch, f"{doc.page}")
    canvas.restoreState()

story = [Spacer(1, 1.1 * inch),
    Paragraph('<font color="#532236">hello</font><font color="#E8871E">.</font> <font color="#1B4174">arvada</font>',
              S("logo", fontName="Helvetica-Bold", fontSize=20)),
    Spacer(1, 0.25 * inch),
    Paragraph("The Hello Arvada<br/>Local Guide", h1),
    Spacer(1, 0.15 * inch),
    Paragraph("Best restaurants, pizza, coffee, breakfast, tacos, Mexican, and burgers — ranked the "
              "boring way, by actual reviews. Twelve local legends still standing, going back to 1933. "
              "And who to call when something at home breaks: 38 top-rated pros across 14 categories.",
              S("sub", fontSize=13, leading=18)),
    Spacer(1, 0.3 * inch),
    Paragraph("Free guide · Compiled Dec 26, 2026 · helloarvada.co · PREVIEW", card_n),
    Paragraph("Food rankings are review-count-weighted composites of Google, Yelp, and TripAdvisor "
              "ratings checked Dec 26, 2026 — Arvada locations only, one location per business, at least "
              "2 verified platforms to rank, ones to watch labeled and unranked. Legends verified still "
              "open Dec 26, 2026. Directory pros picked from customer reviews checked Dec 26, 2026. "
              "Ratings and counts move, so check before you go. Full guides with scores and caveats live "
              "at helloarvada.co/guides/.", small),
    PageBreak()]

r = ranked("best_restaurants", 5)
story += section("Best restaurants in Arvada",
    "Ten ranked on the site; here is the top five. Spice Room is the runaway #1 — no photo-finish talk. "
    "One to watch, unranked: Vinny and Marie's Italian, seriously killer numbers (4.9 Google, 4.8 Yelp) "
    "stuck behind conflicting duplicate listings, so we do not rank it until the listings settle.",
    [pick(r[0], "The clear #1."), pick(r[1], "Fish and chips done right."),
     pick(r[2], "Opened June 2022."), pick(r[3], "New American / gastropub."),
     pick(r[4], "First Arvada liquor license, 1933; reset under new owners in 2012.")],
    "Source: helloarvada.co/best-restaurants/, ratings checked Dec 26, 2026. Full Top 10 on the site.")
story += [Spacer(1, 0.12 * inch)]
r = ranked("pizza", 5)
story += section("Best pizza in Arvada",
    "Nine ranked pizzerias where pizza is the core business. Vinny and Marie's Italian is the one to "
    "watch here too, for the same duplicate-listing reason.",
    [pick(r[0], "Relocated to Arvada in 2024."), pick(r[1], "Opened March 1977."),
     pick(r[2], "Ranked on Yelp + TripAdvisor; no verified Google figure to guess from."),
     pick(r[3]), pick(r[4], "Pizza-led in Olde Town.")],
    "Source: helloarvada.co/best-pizza/, ratings checked Dec 26, 2026.")
story += [PageBreak()]

r = ranked("coffee")
story += section("Best coffee in Arvada",
    "Honest short list: just 4 ranked, because only 4 cleared the two-platform bar. One to watch: "
    "House of Js Coffee (12650 W 64th Ave Unit G) — 4.8 on Google, 4.7 on Yelp, non-Google base still "
    "thin. Closed and left out on purpose: The Bluegrass Coffee &amp; Bourbon Lounge and Hunter Bay "
    "Coffee Roasters, both closed fall 2026.",
    [pick(r[0], "Arvada cafe; roastery in Lakewood."), pick(r[1], "Roaster and cafe."),
     pick(r[2], "Opened 1993, family-run."), pick(r[3], "Arvada cafe from the Denver roaster.")],
    "Source: helloarvada.co/best-coffee/, ratings checked Dec 26, 2026.")
story += [Spacer(1, 0.12 * inch)]
r = ranked("breakfast", 5)
story += section("Best breakfast in Arvada",
    "Ten ranked on the site, donut shop to diner, and no ones to watch this round — nobody met the bar, "
    "so we did not invent one. #3 and #4 on the full list tie at 4.500.",
    [pick(r[0], "Donuts leading a breakfast list; the reviews say it earns it."),
     pick(r[1], "Catering since 1992; restaurant opened 2012."),
     pick(r[2], "W 52nd Ave location."), pick(r[3], "Opened May 2025; breakfast tacos and burritos."),
     pick(r[4], "Arvada location's numbers only.")],
    "Source: helloarvada.co/best-breakfast/, ratings checked Dec 26, 2026.")
story += [PageBreak()]

r = ranked("tacos")
story += section("Best tacos in Arvada",
    "Honest short list: 6 ranked. One to watch: Spicy Kitchen Mexican Grill (9606 Ralston Rd) — 4.8 on "
    "Google, 4.9 on Yelp, but only 16 Yelp reviews, so unranked until that base grows.",
    [pick(x) for x in r],
    "Source: helloarvada.co/best-tacos/, ratings checked Dec 26, 2026.")
story += [Spacer(1, 0.12 * inch)]
r = ranked("mexican", 5)
story += section("Best Mexican food in Arvada",
    "Twelve ranked on the site — no trimming to a fake Top 10. Spicy Kitchen is the one to watch here too.",
    [pick(r[0]), pick(r[1]), pick(r[2], "100% gluten-free."), pick(r[3], "Opened Nov 2021."), pick(r[4])],
    "Source: helloarvada.co/best-mexican-food/, ratings checked Dec 26, 2026.")
story += [PageBreak()]

r = ranked("burgers", 5)
story += section("Best burgers in Arvada",
    "Eight ranked, with the fine print up front: the top is taverns and a pizza place that also do "
    "burgers, so their scores cover the whole menu, not burgers only. #1 leads #2 by 0.006 — a tie "
    "wearing a ranking's clothes. Closed spots (Steuben's Arvada, Illegal Burger, Larkburger, The "
    "Mighty Colorado Burger) are excluded, not listed as open.",
    [pick(r[0]), pick(r[1], "Greek, Italian, and American."),
     pick(r[2], "Pizza-led; burgers on the menu."), pick(r[3]),
     pick(r[4], "Reopened Apr 2026; much of the Yelp base predates the reopening.")],
    "Source: helloarvada.co/best-burgers/, ratings checked Dec 26, 2026.")
story += [Spacer(1, 0.12 * inch),
    Paragraph("Ones to watch, all in one place", h2),
    Paragraph("Seriously killer, labeled, and unranked on purpose — high on one platform, thin or "
              "conflicting on the others. Vinny and Marie's Italian (6408 Wadsworth Blvd; duplicate "
              "Google/Yelp listings with different counts — the caveat is the point), House of Js "
              "Coffee (12650 W 64th Ave Unit G), and Spicy Kitchen Mexican Grill (9606 Ralston Rd). "
              "Breakfast and burgers have none this round.", body),
    PageBreak()]

SINCE = {"The Arvada Tavern": "1933", "Arvada Villa Italian": "1960", "Rheinlander Bakery": "1963",
         "Santeramo's Pizza & Italian Restaurant": "1976 or 1977*",
         "Randi's Pizza & Italian Restaurant": "Mar 1977", "Home Cookin Cafe": "1978†",
         "La Dolce Vita": "1993", "Monterrey House": "c. 1995 in Arvada‡",
         "George's Cafe": "2004", "The Grandview Tavern & Grill": "2004",
         "Yak and Yeti Restaurant and Brewpub": "2008 in Arvada",
         "Bread Winner's Cafe and Catering": "2012 restaurant"}
story += [Paragraph("Restaurant legends, oldest first", h2),
    Paragraph("Twelve Arvada legends in chronological order, every one verified still open "
              "Dec 26, 2026. Building age is not restaurant tenure, and a brand date is not an "
              "Arvada date — the caveats below the table are part of the list.", body)]
rows = [[Paragraph(f'<font color="#A64D00"><b>{esc(x["chronological_rank"])}</b></font>', card_t),
         Paragraph(f"<b>{esc(x['name'])}</b> — since {esc(SINCE[x['name']])}<br/>"
                   f"<font color=\"#1B4174\" size=\"8.5\">{esc(x['address'])}</font>", card_n)]
        for x in OLDEST]
t = Table(rows, colWidths=[0.35 * inch, 6.65 * inch])
t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), white),
    ("BOX", (0, 0), (-1, -1), 0.75, BURGUNDY),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, HexColor("#E0CFA8")),
    ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8)]))
story += [t, Spacer(1, 6),
    Paragraph("* Santeramo's founding year conflicts: 1976 in Yelp owner info, 1977 on its own site. "
              "† Home Cookin Cafe's 1978 is single-source. ‡ Monterrey House dates to 1948 in "
              "Denver/Edgewater; its Arvada chapter is about 1995, single-source — not Arvada since "
              "1948. The Arvada Tavern reset under new owners in 2012 after Red Jack's Saloon "
              "(2010–2012). Rheinlander is a bakery/deli, La Dolce Vita a coffeehouse — labeled, "
              "not dressed up as dinner restaurants. Grandview (1898 building, reopened Apr 2026) "
              "and Yak and Yeti (business founded 2003 in Westminster) carry building/brand dates "
              "that are not their Arvada tenure. Bread Winner's catering business dates to 1992; "
              "the restaurant opened in 2012.", small),
    Paragraph("Source: helloarvada.co/oldest-restaurants-in-arvada/, verified Dec 26, 2026.", small),
    PageBreak()]

CAT_LABELS = [("plumbers", "Plumbers"), ("electricians", "Electricians"), ("hvac", "HVAC pros"),
              ("handyman", "Handyman"), ("general-contractors", "General contractors"),
              ("painters", "Painters"), ("appliance-repair", "Appliance repair"),
              ("sewer-drain", "Sewer &amp; drain"), ("landscapers", "Landscapers"),
              ("pest-control", "Pest control"), ("movers", "Movers"),
              ("senior-move-managers", "Senior move managers"), ("estate-sales", "Estate sales"),
              ("cleanout-hauling", "Cleanout &amp; hauling")]
story += [Paragraph("Who to call", h2),
    Paragraph("The Hello Arvada directory lists <b>38 top-rated pros</b> serving Arvada across "
              "<b>14 categories</b>, picked from customer reviews checked Dec 26, 2026. That is 41 "
              "category listings: Spartan Plumbing and Hyper Flow Service Company sit on both the "
              "plumbers and sewer &amp; drain lists, and Caring Transitions of North West Denver sits "
              "on both estate sales and senior move managers — each counted once in the 38. Lists run "
              "2 to 4 pros, honest counts included: handyman and estate sales are short at 2 each, and "
              "flagged exceptions on the site say what a listing leans on where a second-platform "
              "rating was thin. No Featured spots, no preferred labels, nobody paid to be listed. "
              "Ratings, base-city labels, and phone numbers from each business's own website are at "
              "helloarvada.co/directory/.", body)]
rows = []
for i in range(0, len(CAT_LABELS), 2):
    cells = []
    for csvcat, label in CAT_LABELS[i:i + 2]:
        names = ", ".join(esc(x["business"]) for x in BYCAT[csvcat])
        cells.append(Paragraph(f"<b>{label}</b> · {len(BYCAT[csvcat])} pros<br/>"
                               f"<font color=\"#5C4F4A\" size=\"8.5\">{names}</font>", card_n))
    rows.append(cells)
t = Table(rows, colWidths=[3.5 * inch, 3.5 * inch])
t.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 0.75, BURGUNDY),
    ("INNERGRID", (0, 0), (-1, -1), 0.4, HexColor("#E0CFA8")),
    ("BACKGROUND", (0, 0), (-1, -1), white), ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 9)]))
story += [t, Spacer(1, 8),
    Paragraph("Counts checked Dec 26, 2026. Do your own due diligence before hiring; each category "
              "page shows the ratings behind the list.", small),
    Spacer(1, 0.15 * inch),
    Paragraph("Every ranked pick, at a glance", h2),
    Paragraph("The full 59 ranked entries across the 7 food guides, composite scores in parentheses. "
              "Addresses, platform breakdowns, and caveats are on the site.", body)] + [
    Paragraph(f"<b>{label} ({len(ranked(key))}):</b> " + " · ".join(
        f"{esc(x['name'])} ({x['composite_weighted_rating']})" for x in ranked(key)), small)
    for key, label in [("best_restaurants", "Restaurants"), ("pizza", "Pizza"),
                       ("coffee", "Coffee"), ("breakfast", "Breakfast"),
                       ("burgers", "Burgers"), ("tacos", "Tacos"), ("mexican", "Mexican")]] + [
    Paragraph("How the rankings work", h2),
    Paragraph("Composite = review-count-weighted average of Google, Yelp, and TripAdvisor ratings, "
              "using only platforms with a verified rating and count for that Arvada location. At "
              "least 2 verified platforms to rank; ones to watch are seriously killer places that "
              "are thin or conflicting on the other platforms, labeled and unranked. Closed places "
              "are excluded, never listed as open. Small gaps are ties in real life.", body),
    Paragraph("One email a month", h2),
    Paragraph("That is the deal: this guide, plus one free email a month with new spots opening, "
              "best things to do, and stuff worth your time. No spam, unsubscribe anytime. You are "
              "on the list because you signed up at helloarvada.co/join/.", body),
    Paragraph("Run an Arvada business? The free AI Snapshot shows whether ChatGPT and Google AI "
              "name your business when residents ask who to call, and who they name instead: "
              "helloarvada.co/ai-snapshot/.", body),
    Spacer(1, 0.12 * inch),
    HRFlowable(width="100%", color=BURGUNDY, thickness=1.2),
    Paragraph("Hello Arvada is part of Hello Directories. Guide compiled Dec 26, 2026 from "
              "helloarvada.co guides and directory, all checked Dec 26, 2026. Preview edition — "
              "the site is not launched yet. Found something closed or changed? Email "
              "hello@helloarvada.co once the mailbox is live at launch and we will fix it.", small)]

doc = SimpleDocTemplate(OUT, pagesize=LETTER, leftMargin=0.75 * inch, rightMargin=0.75 * inch,
                        topMargin=0.7 * inch, bottomMargin=0.75 * inch,
                        title="The Hello Arvada Local Guide (Preview)", author="Hello Arvada")
doc.build(story, onFirstPage=footer, onLaterPages=footer)
print("built", OUT)

#!/usr/bin/env python3
"""Expand Arvada non-guide FAQs to 6 and sync FAQPage schema. Idempotent.
Answers use facts already on each page or plain hiring advice. No checked dates."""
import html, json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def hire(trade, extra):
    return [
      (f"What should I ask before hiring {trade} in Arvada?",
       "Ask for the scope in writing, the total price or how it will be calculated, who will actually do the work, and what warranty comes with it. " + extra),
      ("Should I get more than one quote?",
       "Yes, when the job is big enough to matter. Give each pro the same scope so the quotes can be compared fairly, and do not choose on price alone if one quote leaves out work the others include."),
    ]

ADD = {
 "appliance-repair": hire("an appliance repair pro", "Also ask whether the repair makes sense for the appliance's age and whether parts are available before you approve the work."),
 "cleanout-hauling": hire("a cleanout or hauling pro", "Also ask what they will and will not take, whether donation or recycling is included, and whether disposal fees are in the price."),
 "electricians": hire("an electrician", "For panel or wiring work, also ask about permits and inspection, and confirm the license for the work being done."),
 "estate-sales": hire("an estate sale company", "Also ask how their commission and fees work, how items are priced, and what happens to anything that does not sell."),
 "general-contractors": hire("a general contractor", "Also ask about permits, the payment schedule, who pulls them, and how changes to the job get priced before extra work starts."),
 "handyman": hire("a handyman", "Also bring a written list of the small jobs so the visit is used well, and ask which items need a licensed trade instead."),
 "hvac": hire("an HVAC pro", "If replacement comes up, also ask how the new system was sized for your home and what the repair-versus-replace math looks like."),
 "landscapers": hire("a landscaper", "Also be clear whether you want ongoing maintenance, a one-time cleanup, or a new installation, because those are different jobs with different pricing. This list is landscapers only, not snow removal."),
 "movers": hire("a mover", "Also ask whether the estimate is binding, what is included in the inventory, and how stairs, long carries, and packing change the price."),
 "painters": hire("a painter", "Also ask what prep is included, how many coats, what paint will be used, and what the touch-up warranty covers."),
 "pest-control": hire("a pest control pro", "Also ask what treatment is planned, how often they come back, and what you, kids, and pets need to do before and after treatment."),
 "plumbers": hire("a plumber", "Also ask whether a camera inspection is needed, whether permits apply, and what warranty covers parts and labor."),
 "senior-move-managers": hire("a senior move manager", "Also ask how sorting, packing, floor planning, and donation or disposal are handled, and who is on site on move day."),
 "sewer-line-drain": hire("a sewer or drain pro", "Also ask to see the camera footage and whether repair, lining, or full replacement is being quoted, because those are very different jobs."),
 "arvada-for-seniors": [
  ("Where can Arvada seniors exercise or take classes?",
   "Apex Park and Recreation District runs active-adult programming at the Apex Community Recreation Center on Wadsworth Boulevard, and the larger Apex Center on W. 72nd Ave. has pools, gyms, ice rinks, and fitness classes. Ask each center which insurance-based programs it accepts."),
  ("Is downsizing in Arvada always cheaper?",
   "Not always. Townhomes and condos had a much lower median price than single-family homes, but HOA dues, property taxes, insurance, and selling costs decide the real monthly math. Price the whole month before you fall for a smaller place."),
  ("Who helps with transportation, benefits, or caregiver questions?",
   "Start with the DRCOG Area Agency on Aging at 303-480-6700. It is the front door for transportation, housing, Medicare and benefits questions, caregiver support, and food resources for Jefferson County older adults."),
 ],
 "arvada-housing-market": [
  ("Are Arvada home prices rising or falling?",
   "Single-family prices were basically flat through 2026. The Nov 2026 city median was $655,000, down 0.8% from Nov 2025, while the Jan-Nov 2026 median was $675,000, unchanged from the same stretch of 2025. One month in one city can swing, so read both numbers together."),
  ("Is it a buyer's or seller's market in Arvada?",
   "It depends on the home type. Metro buyers have more inventory to choose from and concessions are common, while correctly priced Arvada single-family homes still moved in about five weeks at the median in November. Townhomes and condos are the softer segment."),
  ("What does the median price mean for my home?",
   "Less than most people think. A median is the middle sale in a month, not a value for your address. Your price comes from comparable Arvada sales adjusted for condition and location."),
 ],
 "arvada-property-taxes": [
  ("How is my Arvada property tax bill calculated?",
   "Your home's actual value, set by the Jefferson County Assessor, times the state assessment rate, times the mill levies at your exact address. The levies are why two similar Arvada homes can pay very different bills."),
  ("What is a metro district, and why does it matter?",
   "A metro district levy repays infrastructure in newer neighborhoods, and it can be the biggest swing factor on the bill. Check the taxing authorities for any parcel in the Jefferson County Assessor and Treasurer searches before you buy."),
  ("Is there a disabled veteran property-tax exemption?",
   "Yes. It is the same size as the senior exemption for veterans with a 100% permanent and total service-connected disability. Apply through the Jefferson County Assessor."),
 ],
 "cost-to-sell-a-house-in-arvada": [
  ("Is real estate commission negotiable in Colorado?",
   "Yes. Commission is the big line on the settlement statement and it is negotiable. Interview more than one broker and compare the rate and the pricing and marketing plan in writing."),
  ("How do I compare offers on net proceeds?",
   "Subtract brokerage compensation, concessions, repairs, title and closing costs, and tax proration from the price. Decide your concession stance before offers arrive so you are comparing net dollars, not headline prices."),
  ("What is the documentary fee on an Arvada sale?",
   "Colorado's documentary fee is $0.01 per $100 of price, about $66 on a $655,000 sale. It is tiny next to commission and concessions."),
 ],
 "directory": [
  ("How were the pros in this directory picked?",
   "From customer reviews: Google plus a second platform where one could be verified, with BBB or credential records as a backup signal. Every card labels whether the pro is based in Arvada or serves Arvada from a nearby town."),
  ("Why are the lists so short?",
   "On purpose. Each category runs 2 to 4 pros, with no padding. A short list you can actually call beats a long list nobody checked."),
  ("Where do the phone numbers come from?",
   "Each business's own website, never lead-gen tracking numbers. Call the pro directly and do your own due diligence before hiring."),
 ],
 "downsizing-in-arvada": [
  ("Should I buy first or sell first when downsizing?",
   "It depends on your cash, your health, and your tolerance for two moves. Some people buy first for certainty, some sell first for cash in hand, and some rent in between. City medians are planning inputs, not promises."),
  ("Does moving affect the senior property-tax exemption?",
   "It can. The exemption requires owning and occupying the home for 10 consecutive years, so a move can reset that clock at the new home. Ask the Jefferson County Assessor how a move affects your situation before selling."),
  ("Who can help with the move itself?",
   "Senior move managers, estate-sale companies, and cleanout help are all in our Arvada directory. Sorting and letting go of stuff is usually the hard part, not the truck."),
 ],
 "how-long-to-sell-a-house-in-arvada": [
  ("What makes an Arvada home sell faster?",
   "Pricing to comparable sales instead of above them, fixing safety and obvious maintenance items, decluttering, good photos, and easy showings. In November, single-family sellers still received 98.2% of list price at the median."),
  ("How long does closing take after an offer is accepted?",
   "Your contract sets the closing date, and contract-to-close time is on top of days on market and any prep before listing. Plan the whole timeline, not just the market time."),
  ("Does a median of 36 days mean my home will sell in 36 days?",
   "No. A median means half sold faster and half slower. Price, condition, and neighborhood move you within that spread."),
 ],
 "join": [
  ("When do I get the free Arvada guide?",
   "Right after you sign up. The download is on the next page, and then one short email a month follows."),
  ("Can I unsubscribe?",
   "Anytime. No spam, no daily emails, and no just-bumping-this-to-the-top-of-your-inbox nonsense. Arvada gets the guide plus the monthly, and that is the deal."),
  ("Who is this for?",
   "People who live in or near Arvada and want the best restaurants, the oldest legends still standing, and local pros worth calling, without reading a thousand best-of lists written by people who have never eaten here."),
 ],
 "moving-to-arvada": [
  ("What are the best neighborhoods in Arvada?",
   "It depends on what you want. Olde Town is the walkable historic core by the G Line station, and most of the rest of Arvada is classic suburb with planned neighborhoods. Our neighborhoods guide ranks six by fit, with value ones to watch."),
  ("Which school district serves Arvada?",
   "Most Arvada addresses are in Jeffco Public Schools, but district boundaries do not follow the city line everywhere. Check the exact address with the district before you buy for a school."),
  ("Is Arvada in Jefferson County?",
   "Mostly, with a small Adams County edge. Confirm the county, school district, water provider, and taxing districts for any specific address, because they are not the same across the whole city."),
 ],
 "new-resident-101": [
  ("How do I register to vote in Arvada?",
   "Register at GoVoteColorado.gov. You must have lived in Colorado at least 22 days before an election, and registering or updating your address by the 8th day before Election Day is what gets a ballot mailed to you."),
  ("Where is the library in Arvada?",
   "Jefferson County Public Library serves Arvada. The Arvada Library has been closed for redesign with service at the Arvada Balsam Temporary Library, and Standley Lake Library is at 8485 Kipling St. Confirm current locations and hours before you go."),
  ("What do trash and recycling cost in Arvada?",
   "Monthly rates run $13.77 for a 35-gallon cart to $23.25 for a 95-gallon cart, with a $6.29 minimum-service option, billed on the bi-monthly City utility bill. Trash is weekly and recycling is every two weeks."),
 ],
 "real-estate": [
  ("How much does it cost to sell a house in Arvada?",
   "Yes, that range includes title, closing fees, and taxes. Roughly 6.5-8.5% of price if you pay both sides' brokerage compensation: about 5.47% for brokerage (a Colorado survey average, and negotiable) plus 1-3% for the owner's title policy, your share of the closing fee, recording, HOA paperwork, and the property-tax proration credit. Colorado has no transfer tax, just a documentary fee of about $66 on a $655,000 sale, usually the buyer's by custom. Buyer concessions, repairs, and prep work are on top of that range. Our cost-to-sell guide works the math on the city median."),
  ("How long does it take to sell in Arvada?",
   "The Nov 2026 city median was 36 days on market for single-family homes and 72 days for townhomes and condos, plus prep before listing and contract-to-close after acceptance."),
  ("Why do you show Denver metro numbers on an Arvada page?",
   "Because most headlines quote the metro, and the metro median measures a different place and a different mix of homes. We label city numbers city and metro numbers metro so the two never get blended."),
 ],
 "sell-your-house-fast": [
  ("What is the fastest way to sell without giving the house away?",
   "Price it as the best value in its price band, fix safety and obvious maintenance items, declutter, photograph well, and make showings easy. Fast is a price, not a trick."),
  ("How do I compare a cash offer with listing?",
   "Compare written net dollars and the closing date. Subtract compensation, title and closing, tax proration, concessions, repairs, and payoff from each path, then decide if the speed is worth the discount."),
  ("Do I still need disclosures if I sell fast?",
   "Yes. Colorado's standard contract process includes a seller's property disclosure. Answer it completely and honestly, including known defects and HOA or metro-district obligations."),
 ],
 "selling-your-home-in-arvada": [
  ("How should I price my Arvada home?",
   "From comparable Arvada sales adjusted for condition and location, not from a metro median or an automated estimate. Ask any broker you interview to show the comparable sales behind their suggested list price."),
  ("What should I fix before listing?",
   "Safety and obvious maintenance items first, then declutter and photograph well. Big remodels right before a sale rarely pay back dollar for dollar."),
  ("How do I compare offers?",
   "On net: price minus compensation, concessions, repairs, title and closing costs, and tax proration. Decide your concession stance before offers arrive."),
 ],
 "senior-downsizing": [
  ("Is staying in my home an option?",
   "Sometimes it is the right one. Low-income seniors and people with disabilities may qualify for critical home repairs and accessibility modifications through Brothers Redevelopment, and Arvada Fire offers home safety visits. Sometimes the right downsize is a safer current home."),
  ("Who helps with sorting, estate sales, and cleanout?",
   "Senior move managers, estate-sale help, and cleanout services are in our Arvada directory. For benefits, transportation, and caregiver questions, start with the DRCOG Area Agency on Aging."),
  ("How long will the whole downsizing move take?",
   "Longer than the sale alone. City single-family homes had a median of 36 days on market in Nov 2026, and your total timeline also includes prep, contract-to-close, sorting, and the move itself."),
 ],
}

def text_of(fragment):
    return html.unescape(re.sub(r"<[^>]+>", "", fragment)).strip()

for slug, pairs in ADD.items():
    path = ROOT / slug / "index.html"
    page = path.read_text(encoding="utf-8")
    existing = [text_of(q) for q in re.findall(r"<summary[^>]*>(.*?)</summary>", page, re.S)]
    new = [(q, a) for q, a in pairs if q not in existing]
    if new:
        items = "\n".join(
            "<details>\n              <summary>{}</summary>\n              <p>{}</p>\n            </details>".format(
                html.escape(q), html.escape(a))
            for q, a in new)
        sec = (re.search(r'(<section[^>]*id="faq">.*?)(</section>)', page, re.S)
               or re.search(r'(<section[^>]*>(?:(?!</section>).)*?Questions people ask.*?)(</section>)', page, re.S))
        assert sec, slug
        body = sec.group(1)
        idx = body.rfind("</details>") + len("</details>")
        body = body[:idx] + "\n" + items + "\n      " + body[idx:].lstrip()
        page = page[:sec.start()] + body + sec.group(2) + page[sec.end():]
    visible = [(text_of(q), text_of(a)) for q, a in re.findall(
        r"<details>\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>\s*</details>", page, re.S)]
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S)
    assert m, slug
    data = json.loads(m.group(1))
    graph = data.get("@graph", [data])
    faq_nodes = [n for n in graph if n.get("@type") == "FAQPage"]
    assert len(faq_nodes) == 1, (slug, len(faq_nodes))
    faq_nodes[0]["mainEntity"] = [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a}}
        for q, a in visible]
    block = ('<script type="application/ld+json">\n    '
             + json.dumps(data, indent=2, ensure_ascii=False)
             + "\n    </script>")
    page = page[:m.start()] + block + page[m.end():]
    path.write_text(page, encoding="utf-8")
    print(slug, "was", len(existing), "added", len(new), "now", len(visible))

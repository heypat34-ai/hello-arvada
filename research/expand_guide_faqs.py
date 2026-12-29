#!/usr/bin/env python3
"""Expand Arvada guide FAQs to 6 per guide and sync FAQPage schema.

Idempotent: a question already on the page is not added again.
Answers are drawn only from facts already published on each guide page.
No checked-date wording, per Patrick (Dec 28, 2026).
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ADD = {
 "best-breakfast": [
  ("What is the best breakfast in Olde Town Arvada?",
   "Bread Winner's Cafe and Catering on Grandview Avenue ranks #2 overall and is the sit-down pick in Olde Town. Bonfire Burritos on Olde Wadsworth Boulevard ranks #4 if breakfast tacos and burritos are more your speed."),
  ("Where should I go for a breakfast burrito in Arvada?",
   "Bonfire Burritos (#4) is the breakfast taco and burrito specialist on this list. Santiago's (#9) is the other name to know, where breakfast burritos and green chile are the draw."),
  ("Is the #1 breakfast pick really a donut shop?",
   "Yes. OMG Donuts leads the composite at 4.599, so the reviews put it there. If you want a table, a menu, and coffee refills instead, start with #2 Bread Winner's Cafe and Catering."),
 ],
 "best-burgers": [
  ("How close is the race for the best burger in Arvada?",
   "Very close. The Arvada Tavern leads Bada Bing Grill 4.430 to 4.424, a gap of 0.006. Treat the top two as a tie and pick by mood and location."),
  ("What is the best burger-focused spot on the list?",
   "Bad Daddy's Burger Bar ranks #4 and is the burger-led name near the top. The three spots above it are taverns and a pizza place that also do burgers, so their scores cover the whole menu, not burgers only."),
  ("Why is Jim's Burger Haven not on this list?",
   "It is in Westminster, not Arvada proper, and this guide ranks Arvada locations only. Closed Arvada spots such as Steuben's Arvada and Larkburger are also excluded."),
 ],
 "best-coffee": [
  ("What is the best coffee shop in Olde Town Arvada?",
   "La Dolce Vita on Olde Wadsworth Boulevard ranks #3 overall. It opened in 1993, is family-run, and is the Olde Town pick on this list."),
  ("Which Arvada coffee shops roast their own beans?",
   "Red Silo Coffee Roasters (#2) is a roaster and cafe in Arvada. Sweet Bloom Coffee (#1) roasts in Lakewood and runs the Arvada cafe on Wadsworth Boulevard. Corvus (#4) is the Arvada cafe from the Denver roaster."),
  ("Why are only four coffee shops ranked?",
   "Only four Arvada coffee shops cleared the bar of verified ratings on at least two platforms. House of Js Coffee sits below the ranking as one to watch, and closed shops such as Bluegrass Coffee and Hunter Bay are not listed as open."),
 ],
 "best-mexican-food": [
  ("Is there a gluten-free Mexican restaurant in Arvada?",
   "Yes. Teocalli Cocina in Olde Town is 100% gluten-free and ranks #3 on this list. It also ranks #2 on our tacos guide."),
  ("Where can I get Mexican food late at night in Arvada?",
   "Coronados Mexican Food is the 24-hour spot on this list, in an old Taco Bell building. Confirm hours before a late run, because schedules change."),
  ("How do the Mexican food and tacos rankings differ?",
   "Tequila Jalisco leads the Mexican list, while Wapos Cantina leads the tacos list and ranks #2 here. The tacos guide is the narrower list, with 6 ranked spots against 12 here."),
 ],
 "best-pizza": [
  ("What is the oldest pizzeria on the Arvada list?",
   "Arvada Villa Italian, family-owned since 1960, ranks #7 here and sits near the top of our oldest restaurants guide. Randi's Pizza, opened in March 1977, ranks #2."),
  ("What is the best pizza in Olde Town Arvada?",
   "Homegrown Tap and Dough on Olde Wadsworth Boulevard ranks #5 overall and is the pizza-led pick in Olde Town."),
  ("Why is Vinny and Marie's not ranked?",
   "Its review listings conflict with each other, with duplicate listings showing different review counts. Until those listings settle into one, ranking it on those numbers would be pretending, so it sits below the ranking as one to watch."),
 ],
 "best-restaurants": [
  ("How big is Spice Room's lead over the rest of the list?",
   "Spice Room's composite is 4.887 against 4.571 for #2 GB Fish and Chips. That is the biggest gap on this list, so the #1 spot is not a photo finish."),
  ("What are the best restaurants in Olde Town Arvada?",
   "School House Kitchen and Libations, The Arvada Tavern, and The Grandview Tavern and Grill all rank in the top 10 and sit in or near Olde Town. School House serves dinner inside the historic 1882 schoolhouse building."),
  ("Where should I go for steak or seafood in Arvada?",
   "The Butchery (#8) is the steaks, chops, and seafood pick on this list. For fish and chips specifically, GB Fish and Chips ranks #2 overall."),
 ],
 "best-tacos": [
  ("Where can I get gluten-free tacos in Arvada?",
   "Teocalli Cocina in Olde Town is 100% gluten-free and ranks #2 here. It also ranks #3 on our Mexican food guide."),
  ("Who has breakfast tacos in Arvada?",
   "Bonfire Burritos in Olde Town ranks #3 here and also appears on our breakfast guide. Breakfast tacos and burritos are its whole deal."),
  ("Why are only six taco spots ranked?",
   "Six Arvada taco spots had verified ratings on at least two platforms. Spicy Kitchen Mexican Grill sits below the ranking as one to watch, and a few other taquerias were left off for missing a second verified platform."),
 ],
 "best-gyms": [
  ("Which Arvada gym is best if I want an open gym floor?",
   "24 Hour Fitness on W. 64th Ave (#3) is the full gym floor option on this list. Orangetheory (#1) is coach-led classes only, not an open floor, and the Apex Center (#2) is the family and recreation pick."),
 ],
 "best-med-spa": [
  ("Which Arvada med spa has weekend hours?",
   "KIS Laser Clinic (#3) lists Sunday hours, which helps if weekdays are hard. The #1 pick, 4Ever Young, is listed closed weekends, so plan a weekday appointment there. Confirm current hours before booking."),
 ],
 "best-day-trips": [
  ("What is the best free day trip from Arvada?",
   "Golden and Red Rocks are the free picks. Golden's history museum and history park are free, and Red Rocks is free to visit on non-event days, though event days close the park to non-ticket-holders at about 2 p.m."),
  ("Can I take the train into Denver from Arvada?",
   "Yes. The RTD G Line serves Olde Town Arvada Station at 5575 Vance St. RTD lists a 3-Hour Pass at $2.75 and a Day Pass at $5.50, and youth 19 and under ride free. Check RTD for current schedules before you go."),
 ],
 "best-dog-parks": [
  ("Which nearby dog park is fully fenced?",
   "Tony Grampsas Dog Park in Golden is fully fenced at 2.5 acres, with mature trees and a creek. Bring your own water, and expect mud after rain or snow. Westminster Hills is much bigger but only partly fenced, so it takes real voice control."),
 ],
 "best-hikes": [
  ("What should I know before hiking Apex Park?",
   "Check the date first. On even calendar dates the designated trails are bikes only, and on odd dates they are hikers and equestrians only. Show up on the wrong date and your hike is over before it starts."),
  ("Which hike near Arvada has the best views?",
   "North Table Mountain gives panoramic views in every direction from the flat-topped mesa. For a peak instead of a mesa, the Mount Galbraith Loop circles the 7,260-foot summit with views of Golden, the plains, and the Continental Divide."),
 ],
 "best-neighborhoods": [
  ("Which Arvada neighborhood is best for commuting by train?",
   "Olde Town Arvada. The G Line station sits at the edge of the historic district, about 20 minutes to Union Station, and the restaurants and farmers market are a short walk. The tradeoff is older, smaller housing stock."),
 ],
 "best-schools": [
  ("Are there private or charter school options in Arvada?",
   "Yes, and both sit below the public-school ranking as ones to watch. Faith Christian Academy is the private option, graded A- by Niche with no GreatSchools rating. Excel Academy is a K-12 charter, B+ from Niche and 5/10 from GreatSchools."),
 ],
 "farmers-markets": [
  ("Which nearby farmers market accepts SNAP?",
   "The Golden Farmers Market accepts SNAP and Double Up Food Bucks, per Visit Golden. It runs Saturdays in season in downtown Golden, with 2027 dates still to be confirmed."),
  ("Is there a winter farmers market in Arvada?",
   "Yes, in December. The Arvada Farmers Market runs December Saturdays, 11 a.m. to 3 p.m., in Olde Town Square. Once December ends, the next market is the summer season, so there is no January market."),
 ],
 "olde-town-arvada": [
  ("Can I take the train to Olde Town Arvada?",
   "Yes. RTD's G Line serves Olde Town Arvada Station at 5575 Vance St, with station parking listed at 400 spaces. RTD lists a 3-Hour Pass at $2.75 and a Day Pass at $5.50, and youth 19 and under ride free."),
  ("What is there to do in Olde Town Arvada in winter?",
   "The Olde Town skating rink runs seven days a week in season, $10 for adults and $7 for kids under 12 including rentals, wrapping Jan 23, 2027. The farmers market also runs December Saturdays in Olde Town Square."),
 ],
 "oldest-restaurants-in-arvada": [
  ("What is the oldest pizzeria in Arvada?",
   "Arvada Villa Italian, family-owned since 1960. It still earns a ranked spot on our pizza guide. Randi's Pizza, opened in March 1977, is the next oldest pizza name on this list."),
  ("Which of these oldest restaurants are in Olde Town?",
   "The Arvada Tavern, Rheinlander Bakery, La Dolce Vita, The Grandview Tavern and Grill, and Bread Winner's Cafe all sit in or near Olde Town, within a short walk of each other."),
  ("Why do some founding years on this list have caveats?",
   "Because the evidence is mixed and we would rather say so. Santeramo's sources conflict between 1976 and 1977, Home Cookin's 1978 year is single-source, and Monterrey House dates to 1948 elsewhere but only about 1995 in Arvada."),
 ],
 "parks-trails": [
  ("Where can I play disc golf in Arvada?",
   "Memorial Park on W. 59th Ave has an 18-hole disc golf course, plus a skate park, a reservable pavilion, and a playground, right on the Ralston Creek Trail."),
  ("Is there a splash pad in Arvada?",
   "Yes. Ralston Central Park near Olde Town has a seasonal splash pad, plus a playground, picnic tables, sand volleyball, and restrooms. The splash pad is seasonal, so check city hours in summer."),
 ],
 "things-to-do-in-arvada": [
  ("What is free to do at the Arvada Center?",
   "The galleries are free and open to the public seven days a week, with 10,000 square feet showing Colorado and western artists. Reserve a free spot online or check in at the box office. Theatre tickets are separate and vary by show."),
  ("What is a good rainy-day plan in Arvada?",
   "The Apex Center covers indoor water, ice skating, climbing, gyms, and a track under one roof. Pair it with the free galleries and History Museum at the Arvada Center and the day is handled."),
 ],
 "things-to-do-this-weekend": [
  ("What is free to do in Arvada this weekend?",
   "The Arvada Center galleries are free Saturday 10 a.m. to 4 p.m. and Sunday noon to 4 p.m. The Olde Town Elf Hunt is also free to walk, with the entry form due in the mailbox at 7305 Grandview Avenue by Jan 4, 2027."),
  ("What is closed in Arvada this weekend?",
   "The Arvada Farmers Market and Arvada-Blunn Reservoir are both closed for the season. The Majestic View Nature Center is also closed Saturday Jan 2 for its holiday closure and Sunday Jan 3 under winter hours, though the park itself is open dawn to dusk."),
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
        # insert after the last </details> inside the faq section
        sec = re.search(r'(<section[^>]*id="faq">.*?)(</section>)', page, re.S)
        assert sec, slug
        body = sec.group(1)
        idx = body.rfind("</details>") + len("</details>")
        body = body[:idx] + "\n" + items + "\n      " + body[idx:].lstrip()
        page = page[:sec.start()] + body + sec.group(2) + page[sec.end():]
    # sync FAQPage schema to visible details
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

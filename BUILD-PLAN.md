# Hello Arvada — Build Plan (scaffolded Dec 26, 2026)

Patrick approved Dec 26, 2026: scaffold the Hello Arvada repo by cloning the
Hello Denver repo structure/templates. Preview only — do NOT publish, deploy,
contact anyone, or buy the domain until Patrick says go.

## Non-negotiables (inherited from Hello Lakewood / Hello Denver)
- Exact clone: same design, pages, and structure as Hello Denver (Paula Scher
  style — Anton poster type, Archivo labels, Public Sans readable body, ink
  rules, rounded white cards, pill buttons with hard offset shadow).
  Only content/titles change, plus the Arvada palette:
  burgundy `#532236`, navy `#1B4174`, cream, sunset orange pop (bright `#E8871E` dot/sticker/TL;DR on dark, button `#B85400`, text accent `#A64D00` on cream).
  Logo: `hello. arvada` (lowercase, period — "Hello!" is campaign posters only).
- Every page a real static page: own URL/title/meta/canonical/schema/internal
  links, sitemap, llms.txt. No single-page anchors.
- Visible dates US style: Dec 26, 2026 / Dec 2026. ISO only in schema, URLs,
  sitemaps, and machine-readable fields.
- Never overstate. No ranking/AI-placement guarantees anywhere. Featured spots
  labeled. Best-of lists review-based only.
- Accuracy over speed: every listing, ranking, price, and fact researched,
  sourced, and dated before it ships. Placeholder content is clearly marked
  PLACEHOLDER/TBD and must be fully replaced and verified before launch.
- Preview safety: preview banner + `noindex, nofollow` on every page +
  robots.txt `Disallow: /` until launch. Forms carry `REPLACE_BEFORE_LAUNCH`
  keys. GA4: placeholder, none installed. helloarvada.co is NOT bought yet;
  hello@helloarvada.co mailbox is set up at launch, not before.
- Footer on every page: "Hello Arvada is part of Hello Directories."
- DSPS broker block on real-estate/senior pages: Patrick Smith, Independent
  Broker | CO Lic #033958, call/text 303-564-1831 (Denver Senior Property
  Solutions).

## Email model (locked, same as Denver)
- NOT a newsletter. No three-times-a-week email, no beehiiv, no Facebook page
  until Patrick says go.
- One free guide (Kern-style signup copy: ranked the best restaurants the
  boring way by actual reviews, local legends still standing, local pros worth
  calling) + one short email once a month: new spots opening, best things to
  do, stuff worth your time. No spam, unsubscribe anytime.
- One list for Arvada, guide + monthly through the same /join/ signup
  (source-tagged, never separate lists). Resend holds the list at launch.

## Directory rules
- 14 categories, same as Denver: appliance-repair, cleanout-hauling,
  electricians, estate-sales, general-contractors, handyman, hvac,
  landscapers, movers, painters, pest-control, plumbers, senior-move-managers,
  sewer-line-drain. **Landscapers only — no snow-removal category.**
- Top-rated Arvada pros picked from composite customer reviews, target 3–4 per
  category. Intro verbatim: "Here's our vetted list based on composite
  reviews. Make sure to do your own due diligence."
- Phone numbers from each business's own website, never lead-gen tracking
  numbers. Every candidate logged in research/directory-candidates.csv.
- **No Featured or referral partners invented.** Launch without Featured
  unless a real agreement exists; any future featured spots are labeled, and
  no partner is carried over from Lakewood/Denver as an Arvada partner.

## Best-of guide rules
- Composite = review-count-weighted average of Google + Yelp + TripAdvisor
  ratings; minimum 2 platforms with verified data to rank; honest counts (no
  invented Top 10). Short methodology note on every guide — plain English,
  not a stats dump.
- **Ones to watch** below the ranking, clearly labeled: seriously killer
  places that are high on one platform but thin/unverified on the others.
  Never mixed into the ranking, never buried.
- Arvada locations only, one location per business. Checked date on every
  guide. Every entry logged in research/guides-sources.csv.

## AI Snapshot
- Hello Directories umbrella: free AI Snapshot (9 buyer questions, 5 AI apps),
  $2,500 AI Visibility Setup, $149/mo AI Care Plan. Never "AEO audit" with
  customers. CTA: reply "review." Nothing to a prospect without Patrick's
  approval. No placement guarantees.

## Page map (56 pages scaffolded Dec 26, 2026)
Home; /directory/ + /directory/join/ (+thanks); 14 category pages; /guides/
hub; 14 best-of (restaurants, pizza, coffee, breakfast, burgers, tacos,
mexican-food, neighborhoods, schools, gyms, med-spa, dog-parks, hikes,
day-trips); things-to-do-in-arvada; things-to-do-this-weekend; parks-trails;
farmers-markets; **olde-town-arvada** (neighborhood spotlight — the
cherry-creek slot); **oldest-restaurants-in-arvada** (legends slot);
moving-to-arvada; new-resident-101; arvada-for-seniors; /real-estate/ +
arvada-housing-market, selling-your-home-in-arvada,
cost-to-sell-a-house-in-arvada, how-long-to-sell-a-house-in-arvada,
downsizing-in-arvada, arvada-property-taxes, sell-your-house-fast;
/senior-downsizing/ (+ first-christmas-in-a-smaller-place); /ai-snapshot/
(+thanks); /join/ (+thanks).

Slug renames from Denver: moving-to-denver → moving-to-arvada,
denver-housing-market → arvada-housing-market, things-to-do-in-denver →
things-to-do-in-arvada, oldest-restaurants-in-denver →
oldest-restaurants-in-arvada, cherry-creek → olde-town-arvada,
denver-for-seniors → arvada-for-seniors, denver-property-taxes →
arvada-property-taxes, downsizing-in-denver → downsizing-in-arvada,
selling-your-home-in-denver → selling-your-home-in-arvada,
cost-to-sell-a-house-in-denver → cost-to-sell-a-house-in-arvada,
how-long-to-sell-a-house-in-denver → how-long-to-sell-a-house-in-arvada.
No redirects needed: Arvada is a new site, Denver URLs never existed here.

## Stages (each stage needs Patrick's go; nothing auto-publishes)
1. **Scaffold (DONE Dec 26, 2026):** this repo — structure, palette, slugs,
   placeholder pages, preview safeguards, docs, local git commit.
2. **Directory research (DONE Dec 26, 2026 — see TRACKER.md):** 14 categories, high-ticket first (general
   contractors, HVAC, plumbers, sewer-line-drain, electricians — these double
   as AI Snapshot Setup targets). Real top-rated pros, CSV-logged.
3. **Food guides research + build (DONE Dec 26, 2026 — see TRACKER.md):** restaurants, pizza, coffee, breakfast,
   burgers, tacos, mexican-food, oldest-restaurants-in-arvada (every legend
   verified still open). Composite + ones to watch on each.
4. **Remaining guides:** neighborhoods, schools, gyms, med-spa, dog-parks,
   hikes, day-trips, parks-trails, farmers-markets, things-to-do, weekend,
   olde-town-arvada spotlight, moving, new-resident, seniors.
5. **Real-estate section:** current Arvada market data, sourced and dated;
   DSPS broker block verified on every real-estate/senior page.
6. **Homepage + free guide (PARTIAL Dec 26, 2026):** guide PDF compiled
   (8 pages, real content only); homepage counts/cards/top-3 done;
   top stories/weekend/weather/market still placeholder.
7. **QA + launch packet execution:** see LAUNCH-PACKET.md. Patrick review
   before anything goes live.

## Research logging
- research/directory-candidates.csv — every candidate pro, source URLs,
  ratings/counts per platform, phone source, pass/fail + reason.
- research/guides-sources.csv — every guide entry, platform ratings/counts,
  composite math, ones-to-watch flag, address source, checked date.
- No listing/guide entry ships without a row in the relevant CSV.
- Denver research data files were deliberately NOT copied (see
  research/README.md); only the generic pagekit.py script was carried over.

## Open items for Patrick (not blocking the scaffold)
- Confirm helloarvada.co as the domain to buy at launch (expired/aged-domain
  audit rule applies if an aged alternative is ever considered; clean brand
  domain is the default). Do not buy until he says go.
- Any Arvada referral partners (Featured), or launch without Featured?
  (Scaffold assumes launch without.)
- Sun-dot/logo treatment final check in the Arvada palette.
- Arvada photos: Patrick-supplied preferred; see PHOTO-NEEDS.md.

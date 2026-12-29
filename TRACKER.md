# Hello Arvada — Tracker

Status key: DONE / IN PROGRESS / PENDING / BLOCKED (needs Patrick).
Domain helloarvada.co bought by Patrick at Porkbun Dec 28, 2026. Launch code finished Dec 28: Web3Forms key in all 3 forms, GA4 G-B9TJ38TWCW on all 59 pages, pushed to GitHub main (40e5ecf); Cloudflare Pages deploy verified at helloarvada.pages.dev (home/forms/PDF/robots/sitemap 200). Porkbun nameservers pending Patrick, so helloarvada.co is not live yet. Nobody contacted.

## Dec 28, 2026 — Launch prep (domain bought)
- DONE Patrick bought helloarvada.co at Porkbun. Public DNS still NXDOMAIN
  at check Dec 28 evening: nameservers not yet pointed to Cloudflare.
- DONE Preview banner + noindex removed all 59 pages; robots.txt launch
  version (Allow + AI crawlers + sitemap); preview wording swept from
  meta/privacy/terms/forms; TBD card meta removed; sitemap comment updated.
- DONE Internal links audit 0 missing; JSON-LD parses; guide PDF present.
- DONE Web3Forms access key installed in /join/, /directory/join/, and
  /ai-snapshot/ (subjects already set); generator updated to match.
- DONE GA4 measurement ID G-B9TJ38TWCW installed sitewide (59/59 pages).
- PENDING Patrick: Porkbun nameservers to Cloudflare pair. Then verify
  helloarvada.co + www, email routing hello@, Resend DNS/segment, form
  test sends, GA4 counting/outbound dimensions, Search Console/Bing.

## Dec 26, 2026 — Scaffold
- DONE Repo scaffolded at ~/workspace/hello-arvada-repo from Hello Denver
  structure/templates (Patrick approved Dec 26, 2026). .git excluded; Denver
  research data files excluded; generic scripts kept (research/pagekit.py,
  guide/build_guide.py Arvada placeholder version).
- DONE 56 pages: home + 55 inner pages, same inventory as Denver, Arvada
  slugs (olde-town-arvada spotlight, oldest-restaurants-in-arvada, etc.).
  All Arvada content clearly marked PLACEHOLDER/TBD; no Denver businesses,
  rankings, prices, or facts carried over.
- DONE Palette burgundy #532236 / navy #1B4174 / cream / sunset orange pop (bright #E8871E dot/sticker/TL;DR on dark, button #B85400, text accent #A64D00 on cream)
  in assets/scher.css + homepage inline CSS; logo text `hello. arvada`;
  Scher style throughout.
- DONE Preview banner + noindex, nofollow on all 56 pages; robots.txt
  Disallow: /; sitemap.xml + llms.txt written for helloarvada.co (preview,
  submit only at launch).
- DONE Domain/email swapped to helloarvada.co / hello@helloarvada.co
  (not bought / mailbox not set up — launch steps). Footer: "Hello Arvada is
  part of Hello Directories."
- DONE Kern signup copy adapted on /join/ + homepage close + page CTAs:
  free guide (best restaurants ranked the boring way, local legends, local
  pros), once-a-month email (new spots, best things to do), no spam.
  Explicitly NOT a newsletter / three-times-a-week.
- DONE DSPS broker block on real-estate + senior pages: Patrick Smith,
  Independent Broker | CO Lic #033958, 303-564-1831.
- DONE Forms (/join/, /directory/join/, /ai-snapshot/) carry
  REPLACE_BEFORE_LAUNCH access keys; redirects point at helloarvada.co
  thanks pages. GA4: placeholder, none installed (no Denver GA ID carried).
- DONE Placeholder favicon + og-image.png generated in Arvada palette
  (PREVIEW-labeled). Outbound-click tracking script carried over, city set
  to Arvada, no-ops until GA4 exists.
- DONE Docs: BUILD-PLAN.md, TRACKER.md, PHOTO-NEEDS.md, LAUNCH-PACKET.md,
  README.md, research/README.md + empty CSV headers.
- DONE Local git init; scaffold staged (first commit landed with the
  populated build below — earlier "initial commit" note was premature).
  No remote, no push, no deploy.
- NOTE guide/build_guide.py needs reportlab, which is not installed in the
  system python — use ~/workspace/.venv-vault/bin/python (reportlab there,
  as used for Hello Denver's guide).

## Dec 26, 2026 — Populated from research (Patrick approved build)
- DONE Research CSVs copied into research/ (directory-candidates.csv,
  guides-sources.csv, oldest-restaurants.csv, all checked Dec 26, 2026).
  research/build_populated.py regenerates the populated pages from them.
- DONE Directory: 14 category pages + /directory/, pass/pass-exception
  only — 41 category listings, 38 unique pros (Spartan Plumbing and
  Hyper Flow in plumbers + sewer & drain; Caring Transitions in estate
  sales + senior move managers; each counted once, dual noted on cards).
  Counts: HVAC 4; handyman 2; estate sales 2; all other categories 3.
  "N top-rated [trade] serving Arvada, picked from customer reviews"
  wording, base-city/serving labels, own-website phones, ratings shown,
  flagged-exception notes where a second platform was thin/unverified.
  Handyman Connection: no Featured label. A Move Handled With Care +
  Square One: no preferred label. Honest-short notes on handyman,
  estate-sales, senior-move-managers. Home/directory/meta/schema counts
  consistent (38 unique / 41 listings everywhere).
- DONE Food guides (7): restaurants 10 ranked + 1 watch, pizza 9 + 1,
  coffee 4 + 1, breakfast 10 + 0, burgers 8 + 0, tacos 6 + 1, Mexican
  12 + 1 — 59 ranked entries, composite + seriously-killer ones-to-watch
  sections, short methodology, counts in meta/schema. Vinny and Marie's
  duplicate-listing caveat prominent on restaurants + pizza (unranked).
  Closures excluded and named in methodology (Bluegrass, Hunter Bay,
  Steuben's Arvada, Illegal Burger treated as closed, Larkburger,
  Mighty Colorado Burger); nearby Jim's Burger Haven (Westminster) not
  ranked. No ones to watch invented for breakfast/burgers.
- DONE Oldest restaurants: 12 chronological legends since 1933, verified
  still open Dec 26, 2026, founding caveats on cards (Santeramo's
  1976/1977 conflict, Monterrey Arvada c. 1995 not 1948, Home Cookin
  single-source 1978, Tavern 2012 reset, building-age vs tenure).
- DONE Free guide PDF guide/hello-arvada-guide.pdf (8 pages, reportlab
  via ~/workspace/.venv-vault/bin/python): ranked picks, ones to watch,
  12 legends with caveats, directory categories/counts/names, full
  59-entry glance list. Real content only — no neighborhoods section
  until that research exists. /join/thanks/ has immediate download link.
- DONE Kern copy with real specifics sitewide (CTA sweep + /join/ +
  homepage close): ranked the boring way, 12 legends since 1933, 38
  pros, guide + one monthly email. No newsletter claim anywhere.
- DONE Home + /guides/ counts/cards/top-3 updated; remaining homepage
  sections (stories, weekend, weather, market) and non-food guides stay
  clearly PLACEHOLDER. Preview banner + noindex stay on all 56 pages;
  robots Disallow stays. Nothing deployed, no domain, nobody contacted.
- DONE QA: internal links/anchors resolve, JSON-LD parses with counts
  matching cards/meta, no Denver facts (hellodenver/1873/42-pros scans
  clean; "1873" hit is a landscaper phone number), no newsletter/
  beehiiv/three-times-a-week, populated pages placeholder-free.

## Pending stages (each needs Patrick's go — see BUILD-PLAN.md)
- DONE Stage 2 directory + Stage 3 food/oldest (above).
- PENDING Stage 4: remaining guides incl. olde-town-arvada spotlight
  (neighborhoods, schools, gyms, med-spa, dog-parks, hikes, day-trips,
  parks-trails, farmers-markets, things-to-do, weekend, moving,
  new-resident, seniors — all still placeholder).
- PENDING Stage 5: real-estate section with sourced, dated Arvada data.
- IN PROGRESS Stage 6: free guide PDF done; homepage directory/guides/
  top-3/close done; stories/weekend/weather/market still placeholder.
- PENDING Stage 7: final QA + launch (LAUNCH-PACKET.md) + Patrick review.
- PENDING Verify-before-launch flags: Vinny and Marie's duplicate
  listings; Santeramo's 1976 vs 1977; Home Cookin + Monterrey Arvada
  single-source years; Colorado Estate Sales live Google count;
  Illegal Burger closure conflict; Agave Blue / Parry's / Lost Coffee
  second-platform rechecks.
- BLOCKED Domain purchase (helloarvada.co), DNS/Cloudflare, mailbox,
  Resend list, form keys, GA4 property — all launch steps, Patrick's call.
- BLOCKED Featured/referral partners — none invented; Patrick to confirm
  launch without Featured or name real partners.
- BLOCKED Photos — see PHOTO-NEEDS.md; text-only cards until real photos exist.

## Rules reminder (every stage)
- Composite + ones to watch (seriously killer, labeled below ranking);
  short methodology; top-rated directory; landscapers only; no Featured
  invented; accuracy over speed; US-style visible dates; never overstate;
  no ranking/AI-placement guarantees; nothing to a prospect without
  Patrick's approval; batches publish only on his in-chat approval.

## Dec 27, 2026 — Stage 4/5/6 complete (Patrick: finish in 48 hours)
- DONE Neighborhoods, schools, gyms, med spa, dog parks, hikes, day trips,
  parks/trails, farmers markets, things to do, weekend Jan 2-3 2027,
  Olde Town spotlight, moving, new resident, seniors, senior downsizing,
  full real-estate section with Nov 2026 city median $655,000 labeled
  vs metro $560,000, homepage stories/weather/weekend/market.
- DONE Placeholder sweep sitewide incl. guides hub, homepage cards,
  join/snapshot/article pages. Preview banner + noindex retained.
- REMAINING launch only: Patrick buys helloarvada.co, GitHub/Cloudflare,
  mailbox, Resend segment, form keys, GA4, photos, verify flags in
  LAUNCH-PACKET.md, Patrick review + launch word.

# Hello Arvada — Launch Packet

Nothing in this packet runs until Patrick says go. Scaffold state (Dec 26,
2026): preview banner + noindex sitewide, robots Disallow, placeholder
content everywhere, helloarvada.co NOT bought, no mailbox, no GA4, form keys
REPLACE_BEFORE_LAUNCH, local git only — not published or deployed.

## Pre-launch content gate (all must be true)
- [ ] Every PLACEHOLDER/TBD replaced with researched, sourced, dated Arvada
      content. Grep the repo for PLACEHOLDER, TBD, REPLACE_BEFORE_LAUNCH —
      zero hits outside docs/comments explaining launch steps.
- [ ] Directory: 14 categories, top-rated pros from composite reviews,
      3–4 per category target, phones from businesses' own websites,
      landscapers only, every pro row in research/directory-candidates.csv.
- [ ] Guides: composite (review-count-weighted Google + Yelp + TripAdvisor,
      min 2 platforms) + ones to watch labeled below ranking, short
      methodology, honest counts, checked dates (US style), every entry row
      in research/guides-sources.csv. Oldest-restaurants legends each
      verified still open.
- [ ] No Featured/referral partner anywhere unless a real agreement exists;
      featured spots labeled. No Lakewood/Denver partner carried over.
- [ ] Real-estate figures sourced + dated, city vs metro labeled; DSPS
      broker block (Patrick Smith, Independent Broker | CO Lic #033958,
      303-564-1831) verified on every real-estate/senior page.
- [ ] Homepage top stories/weekend/weather real and current; weekend page
      dated and not stale. Free guide PDF compiled from verified guides and
      delivered on /join/thanks/.
- [ ] Internal-link audit: every href resolves; no Denver slugs
      (cherry-creek, moving-to-denver, denver-*) anywhere; no hellodenver.co
      or hello@hellodenver.co strings in the repo.
- [ ] Visual QA every page type at desktop + mobile: palette
      burgundy #532236 / navy #1B4174 / cream / sunset orange pop (bright #E8871E dot/sticker/TL;DR on dark, button #B85400, text accent #A64D00 on cream), logo
      `hello. arvada`, Scher poster type, readable body, no tofu glyphs
      (no → arrows in card copy; use > separators).
- [ ] Photos: real photo of the actual named place or text-only; sources/
      licenses logged (PHOTO-NEEDS.md). Final og-image/favicon (no PREVIEW
      label).
- [ ] Patrick review of the full preview. A build approval is not a publish
      approval — launch needs his explicit in-chat go.

## Launch steps (in order, on Patrick's go)
1. Domain: Patrick buys helloarvada.co (clean brand default; if an aged
   alternative is considered, run the expired-domain audit first — same-niche
   history, real backlinks, spam anchors, Wayback, trademark, indexing).
   Compare registrar renewals.
2. DNS/Cloudflare: point apex + www (www → apex 301 via _redirects), HTTPS.
3. Email: hello@helloarvada.co routing + send-as; Resend domain verification
   (SPF/DKIM/DMARC) + Arvada segment for the one monthly list. Beehiiv stays
   Lakewood-only; no Arvada newsletter/Facebook unless Patrick says go.
4. Forms: replace all three REPLACE_BEFORE_LAUNCH access keys (/join/,
   /directory/join/, /ai-snapshot/) with the real Web3Forms (or Resend)
   keys; test each form end-to-end, confirm thanks-page redirects and that
   test emails actually arrive.
5. GA4: create the Arvada property, install the tag sitewide (placeholder
   comments mark the spot), register outbound_click custom dimensions
   (business_name, link_type, business_category, business_city), verify
   counting + outbound clicks before announcing numbers to anyone.
6. Remove preview safeguards: banner off every page, noindex meta removed,
   robots.txt replaced with the launch version commented in the file
   (Allow: / + Sitemap line). Re-run research/seo_aeo.py last so sitemap/
   llms/schema match the final pages; placeholder pages must be populated
   or removed from sitemap.xml before submitting it (thanks pages are
   already excluded).
7. Search: verify Search Console + Bing, submit sitemap.xml, check llms.txt
   live; confirm canonicals/OG/Twitter/schema point at helloarvada.co and
   validate JSON-LD (FAQ/Breadcrumb/Article/ItemList; no AggregateRating —
   composites/third-party ratings are sourced card text only).
8. Deploy (Cloudflare Pages auto-deploy from repo, same as Denver) and
   verify the live site page by page — Patrick's screen wins over tooling.
9. Post-launch: claim/verification outreach only on Patrick's approval,
   owner/GM names + direct emails researched first, info-box fallback only,
   never guess firstname@. AI Snapshot: nothing to a prospect without his
   approval; CTA reply "review"; no placement guarantees.

## Rollback / hold
- If anything above is not true, the site stays preview: banner + noindex +
  robots Disallow remain, domain stays unbought, nothing is contacted.

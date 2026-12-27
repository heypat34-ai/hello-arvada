# Research logging — Hello Arvada

No listing or guide entry ships without a row in the relevant CSV.
- `directory-candidates.csv` — every candidate pro, source URLs, ratings/counts per platform, phone source (business's own website), pass/fail + reason.
- `oldest-restaurants.csv` — chronological legends, Arvada-opened year vs business-founded year, still-open verification, founding caveats.
- `guides-sources.csv` — every guide entry, platform ratings/counts, composite math, ones-to-watch flag, address source, checked date (US style in notes; ISO in CSV dates).
- `build_populated.py` — regenerates populated pages from the CSVs.
- `seo_aeo.py` — idempotent AIO/AEO/SEO/schema final pass; run after build_populated.py. Owns TL;DR boxes, breadcrumbs, @graph schema, OG/Twitter, sitemap.xml, llms.txt.
- `pagekit.py` — generic page builder kit carried from Hello Denver, Arvada-ified.

Denver research data files and Denver-specific build scripts were deliberately NOT copied: they contain Denver businesses/facts and must never surface as Arvada content.

Dec 26, 2026: Arvada research CSVs copied in from ~/workspace/hello-arvada-research/ and populated into the preview pages by `build_populated.py` (directory, 7 food guides, oldest restaurants, home/guides/join counts and copy). Preview/noindex/banner stay; nothing deployed.

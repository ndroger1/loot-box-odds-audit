# Appendix D. Data, code and codebook

## Repository

All code, the codebook, the derived dataset and this draft's sources are in the project repository: **https://github.com/ndroger1/loot-box-odds-audit** (public). The README describes the project as it currently stands.

| Folder | What it holds |
|---|---|
| `scrapers/` | Chart, store-page and publisher-site collectors (requests, Playwright, Scrapy) and the Wayback Machine archiver |
| `config/` | Endpoints, the store-terms gate (`sources.json`) and the store-terms review (`terms_review.md`) |
| `coding/` | Keyword dictionary matching, coding rules (v0.3-draft), the Public Disclosure Index and validation |
| `codebook/` | Codebook, keyword dictionary (English, Korean, Dutch, French, German), index specification, rule-revision log |
| `analysis/` | Statistical tests for RQ1–RQ3, figures, and the App Store pilot analysis (`pilot.py`) |
| `notebooks/` | Numbered notebooks that reproduce every step, plus a Google Colab runner; each keeps a "Wrong turns" section |
| `data/` | `raw/` is private (gitignored) evidence; `interim/` and `processed/` hold derived files |
| `manuscript/`, `site/`, `drafts/` | LaTeX manuscript (ACM `acmart`), project website and explainer, and this draft |

To reproduce the pilot (collection steps refuse to run unless today matches `SNAPSHOT_DATE`; the pilot used 2026-11-22 for charts and stores and 2026-12-07 for the crawl):

```
python run_pipeline.py charts
python run_pipeline.py stores
python -m analysis.pilot
python run_pipeline.py seeds
python run_pipeline.py crawl
python run_pipeline.py code
python run_pipeline.py figures
python run_pipeline.py site
```

The first three steps give §5.1–5.4; the rest give §5.5. The `archive` step (Wayback Machine) was not run for the pilot.

## Codebook summary (rules version 0.3-draft)

| Code | Values | Rule in brief |
|---|---|---|
| `lootbox_present` | yes / no / unknown | Any label, loot box term or numeric odds → yes; no only if store and publisher both collected and every signal absent |
| `odds_disclosed` | yes / no / not_applicable / unknown | At least 3 distinct percentages within 300 characters of odds terms (5 if only broad terms such as "odds"), on the store page or publisher site |
| `clicks_to_odds` | integer | Crawl depth of the shallowest page with numeric odds; store page = 0 |
| `odds_placement` | store_page / publisher_site / none / unknown | Where the numeric odds were found |
| `odds_price_linked` | yes / no / not_applicable / unknown | Real-money price within 300 characters of the odds |
| `odds_in_market_language` | yes / no / not_applicable / unknown | Odds in the market's language (KR Korean; GB/US English; BE Dutch, French or German) |
| `pity_disclosed` | yes / no / not_applicable / unknown | Pity or guarantee term near the odds |
| `rates_count` | integer | Distinct percentages near odds terms |
| `dp_obstruction_candidate` | yes / no | Clicks to odds ≥ 3 (checked by hand against Gray et al., 2024) |
| `dp_language_barrier_candidate` | yes / no | Odds not in the market's language |
| `pdi` | 0–10 | Public Disclosure Index (10 one-point components; see §4.6) |

## Proposed further rule revision (not applied; needs approval)

The pilot showed that Apple now attaches a **"Loot Boxes" content advisory** to App Store listings in the UK, US and Belgian storefronts, assigned through the developer's age-rating questionnaire. The codebook (0.3-draft) has no separate code for it: the word "loot boxes" in the advisory is caught as a loot box term in store text. The proposal is to add `store_platform_lootbox_label` as its own code, count it as a label component in the index (alongside the IARC "Includes Random Items" label used on consoles and Google Play), and record that Korean listings show the Korean rating body's notice instead. This changes a codebook definition, so it is listed here for approval rather than applied.

## Store terms (summary)

| Store | Decision for this draft | Basis |
|---|---|---|
| App Store | Unlocked for the pilot only | Public Lookup API with a stated rate limit; Apple's media-services terms restrict automated analysis; awaiting a ruling on whether automated collection is acceptable |
| Steam | Locked | Undocumented endpoints; Subscriber Agreement §4.C bars automated interaction |
| PlayStation | Locked | Website terms §10 prohibit web scraping and data mining |
| Xbox | Locked | Services Agreement §3.a(vi) lists impermissible scraping |
| Nintendo | Locked | US terms §6 prohibit robots, spiders, crawlers and scrapers |

Full clauses, document versions and dates are in `config/terms_review.md`.

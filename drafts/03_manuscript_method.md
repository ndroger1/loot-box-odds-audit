## 4 Method

### 4.1 Design and unit of analysis

The study is a cross-sectional compliance audit designed around a single snapshot date for all collection. (The pilot reported here departed from this: publisher sites were crawled 15 days after the charts; §6.4.) The unit of analysis is **one title on one platform in one market**: *Genshin Impact* on the iPhone App Store in Korea is one unit, and the same game on the App Store in Belgium is another. This unit lets the same title be compared across markets (RQ3) while keeping each market's storefront, language and legal context attached to the observation.

### 4.2 Sample

In each of the four markets (KR, GB, US, BE) the sample is drawn from the best-seller charts on the snapshot date:

| Storefront | Chart | Titles per market |
|---|---|---|
| iPhone App Store | Top grossing, games | 50 |
| Steam | Top sellers (country chart where available, otherwise global; recorded) | 50 |
| PlayStation Store | Best-sellers | 25 |
| Xbox Store | Best-sellers | 25 |
| Nintendo eShop | Best-sellers | 25 |

The full design gives up to 700 units (175 per market). Where a store's chart cannot be collected automatically, the chart is taken from a chart tracker instead; where a scraper fails outright, that store is cut to its top 10 from a tracker, so that collection problems shrink a cell instead of delaying the study. Every unit records how its chart was obtained.

**Pilot snapshot (this draft).** For the peer-review draft, only the App Store was collected. The store-terms review (§4.8) left the other four storefronts locked pending the instructor's guidance, and no chart-tracker exports had been obtained. The pilot sample is therefore the top 50 grossing games on the iPhone App Store in each market on 22 November 2026: 200 units.

### 4.3 Data collection

Collection is automated and runs in three stages, each written in Python and released with the dataset.

1. **Charts.** The App Store chart comes from Apple's top-grossing feed, requested per country with the games genre. The Steam chart comes from Steam's weekly top-sellers service. Console charts are read from each store's public best-seller pages with a headless browser (Playwright), or taken from a chart tracker.
2. **Store pages.** For each charted title, the store listing is collected in the market's storefront: through Apple's iTunes Lookup API (with the market's country code), Steam's store API (with the market's country and language), and the public product pages of the console stores. The collector keeps the description, age rating, content advisories, any "Includes Random Items" label and purchase information.
3. **Publisher websites.** A crawler (Scrapy) starts at each publisher's official site and support pages, found from store-listing links and reviewed by hand. It crawls breadth-first, so the depth at which a page is first reached equals the fewest clicks needed to get there from the start page. This **crawl depth is the measure of clicks to odds** for RQ2. The crawl stops at a depth of four clicks and at about 300 pages per site in each market, so odds deeper than four clicks, or on a large site beyond the page cap, are not found. In the pilot, 30 of the 214 site–market crawls reached the page cap. The design saves pages with odds-related terms to the Internet Archive's Wayback Machine, so every code can be traced to an archived page. In the pilot they were kept as private local captures instead, referenced from each record (§6.4).

**Collection rules.** Official APIs are used in preference to scraping. Every request checks robots.txt, is rate-limited (a three-second delay between requests to the same host, randomised between about 1.5 and 4.5 seconds on publisher sites, which keeps within Apple's stated limit for its Search API), and carries a User-Agent that names the project and a contact point. Only public pages are collected; the collectors never log in, the publisher crawler keeps no cookies, and nothing collects player data, accounts, reviews or user-generated content. Raw captures are kept privately as evidence; only derived codes are published. Every record carries its snapshot date, source and retrieval timestamp.

### 4.4 Automated coding

Codes are assigned by a keyword dictionary and a set of rules applied to the collected text (`codebook/keyword_dictionary.csv`, `coding/rules.py`, version 0.3-draft). The dictionary holds odds terms ("drop rate", 확률, *kans*, *probabilité*, *Wahrscheinlichkeit* and others), loot box terms (loot box, gacha, card pack, 뽑기 and others), label terms, pity and guarantee terms, percentages and currency markers, in English, Korean, Dutch, French and German.

The rules are deliberately conservative:

- **Loot box present** is *yes* if any store label, loot box term or numeric odds is found; *no* only if both the store page and the publisher site were collected and every signal is absent; otherwise *unknown*.
- **Odds disclosed** is *yes* only if at least three distinct percentages appear within 300 characters of odds terms (five if the only odds terms nearby are broad ones such as "odds"), so that a page that merely mentions "probability", or gives a stray percentage beside it, does not count as a disclosure. (The first rule set required one percentage; §5.5 explains the change.)
- **Clicks to odds** is the crawl depth of the shallowest page with numeric odds; odds on the store page count as zero clicks.
- **Price-linked**, **market language** and **pity disclosed** describe the odds themselves and are *not applicable* when odds are not disclosed.
- Two **dark-pattern candidates** are flagged for hand checking against the Gray et al. [2024] ontology: obstruction (three or more clicks to odds) and language barrier (odds not in the market's language).

Unclear cases are coded *unknown* and never guessed. The full definitions are in the codebook (Appendix D).

### 4.5 Validation

A stratified random 20% sample of units (stratified by market and platform, seed fixed for reproducibility) is coded by hand from the saved pages, without seeing the automated codes. In this draft the 40-unit pilot sample has been drawn but not yet coded. Agreement is reported as precision and recall for each binary code and as Krippendorff's alpha. If agreement is not acceptable, the rules are revised and the full dataset re-coded, and each revision is logged with its before-and-after agreement (`codebook/rule_revisions.md`). Two revisions have been made so far. Version 0.1 left titles that hid their odds without an index score, which would have removed the least-disclosing games from the comparison; version 0.2 fixed this before any data were collected. Version 0.3 raised the number of rates needed for numeric odds after a hand check of the pilot's flagged pages (§5.5); it was made after seeing the data and has not yet been checked against the validation sample.

### 4.6 Public Disclosure Index

The Public Disclosure Index (PDI) summarises disclosure quality on a 0–10 scale for units with loot boxes. It awards one point each for: odds disclosed; odds on the store page; odds within two clicks; odds within one click; odds in the market's language; odds linked to real-money prices; pity or guarantee mechanics disclosed; a random-items label; at least two distinct rates; and a full rate table (at least five rates). The index is computed only when no component is unknown; a lower and upper bound (unknowns scored 0 or 1) is reported for sensitivity. **The weighting and thresholds are a draft and are among the points on which feedback is sought.**

### 4.7 Analysis

- **RQ1.** Prevalence of disclosure by regime and by platform: Fisher's exact tests for each pair of groups with Holm correction, a Monte Carlo exact test (20,000 permutations) for the full table, and Kruskal–Wallis tests on the PDI with ε² as effect size.
- **RQ2.** Kruskal–Wallis tests on clicks to odds by regime; tables of placement, format, price linkage and dark-pattern candidates.
- **RQ3.** For titles present in every market: Cochran's Q and pairwise McNemar tests on disclosure, Friedman and pairwise Wilcoxon tests on the PDI, and a logistic regression of disclosure on market and platform with standard errors clustered by title.

Units coded *unknown* are dropped from each test and the number dropped is reported. Tests that cannot be computed on the data (for example, too few titles shared across markets, or a regression that does not converge) are reported as such rather than forced. All analysis code is in `analysis/`; the notebooks reproduce every step from raw data to figures.

### 4.8 Ethics, store terms and data availability

The study uses public commercial material only and involves no human participants. Before any store was collected, each storefront's terms of use were read and the relevant clauses recorded (`config/terms_review.md`). The PlayStation, Xbox and Nintendo website terms prohibit automated collection, so those stores will be sampled from chart trackers or a narrower manually collected sample. Steam's store endpoints are undocumented, and Apple's media-services terms restrict automated "analysis" of its services even though Apple publishes the Lookup API for public use; both are awaiting the instructor's guidance. The App Store was unlocked for the pilot only, and its data will be dropped if that guidance is negative. Code is released under the MIT licence and the derived dataset and codebook under CC BY 4.0.

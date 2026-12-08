# Loot Box Odds Disclosure Audit

An empirical audit of how top-grossing video games show loot box odds to players in four markets with different rules: South Korea (legal mandate), the United Kingdom (industry self-regulation), the United States (platform rules and FTC enforcement), and Belgium (nominal ban). It covers mobile, PC, and console storefronts.

SDS 570 capstone, Arizona State University.

> **Status (8 December 2026): final capstone submission, with pilot results.** The collection, coding and analysis pipeline is built and tested. Only the **iPhone App Store** has been collected, as a pilot: charts and listings on 22 November 2026, publisher websites on 7 December 2026 (see `logs/RUN_NOTES.md` on the 15-day gap). The other stores are on hold pending a ruling on their terms of use (`config/terms_review.md`). The 40-unit hand-coded validation sample is drawn (`codebook/validation_sample.csv`) but not yet coded, so all codes are provisional.
>
> - **Full draft** (manuscript, policy brief, lay narrative, explainer): [`drafts/Nick_Rogers_Capstone_Full_Draft.docx`](drafts/Nick_Rogers_Capstone_Full_Draft.docx), built from the Markdown files in `drafts/`
> - **Website** (searchable results table and the explainer for parents and players): https://ndroger1.github.io/loot-box-odds-audit/
> - **Pilot analysis:** `notebooks/06_pilot_app_store.ipynb`, `analysis/pilot.py`, `data/processed/pilot_*`

## Pilot findings (iPhone App Store, provisional)

Top 50 grossing iPhone games in each market (200 title–market units). Listings collected 22 November 2026; publisher sites crawled 7 December 2026. Automated codes, not yet validated.

![App Store pilot: store-listing signals by market](figures/pilot_fig1_store_signals_by_market.png)

- **No listing in any market showed loot box odds.**
- **Publisher websites rarely showed odds.** A crawl of publishers' sites (7 December 2026) found candidate odds pages for 7 of 98 loot-box units with a known code (Korea 2 of 12, UK 1 of 30, US 1 of 26, Belgium 3 of 30), one to four clicks from the start page. The difference between regimes was not significant (p = .43), and the seven are candidates until hand-checked. Mean Public Disclosure Index scores (0–10) were 0.83 in Korea, 0.30 in Belgium, 0.08 in the US and 0.07 in the UK (p = .095).
- **Apple's "Loot Boxes" advisory** appeared on 60% of top games in the UK, 56% in the US and 68% in Belgium, where paid loot boxes are formally banned. It is identical for the same game across markets, and Korean listings don't show it.
- **Publishers' own descriptions** declared loot boxes more often in the UK (32%) and Belgium (40%) than in the US (18%). Four games declared them in the UK and Belgium but not in the US.
- **Korean listings** used the statute's "contains probability-type items" notice (5 of 50), without giving rates.
- **All 50 Belgian listings were in English.** This may be an artefact of querying without a language parameter; the next run will check.

![Publisher-site odds disclosure by regime](figures/fig1_disclosure_by_platform_regime.png)

## Research questions

**Central question:** How does a market's regulatory environment shape the way top-grossing games present loot box odds to players?

1. **RQ1.** How do the prevalence and completeness of odds disclosure differ across governance models and across mobile, PC, and console?
2. **RQ2.** How easy are odds to find, and how are they presented (clicks to reach them, placement, format, link to real-money prices)? Which presentation choices match recognized dark-pattern types?
3. **RQ3.** Does the same game present its loot boxes or odds differently depending on the market?

## Sample

- One snapshot date for all collection.
- Unit of analysis: one title on one platform in one market.
- Markets: `KR`, `GB`, `US`, `BE`.
- Storefronts: iPhone App Store (top 50 grossing), Steam (top 50 Top Sellers), PlayStation Store, Xbox Store, and Nintendo eShop (top 25 best-sellers each).

## Repository layout

| Folder | Contents |
|---|---|
| `config/` | Store endpoints, terms-of-use flags, publisher seed list |
| `scrapers/` | Chart, store-page, and publisher-site collectors; Wayback archiving |
| `coding/` | Keyword matching, coding rules, Public Disclosure Index, validation |
| `analysis/` | Statistical tests (RQ1–RQ3) and figures |
| `tests/` | Offline tests on made-up inputs (`pytest`) |
| `data/raw/` | Private HTML and captures (not published; gitignored) |
| `data/interim/` | Intermediate files between collection and coding |
| `data/processed/` | Coded dataset (CSV) and data dictionary |
| `codebook/` | Codebook, keyword dictionary, validation report, rule-revision log |
| `notebooks/` | Analysis notebooks, numbered and run in order |
| `figures/` | Figures used in the manuscript and site |
| `manuscript/` | Journal manuscript (ACM `acmart` LaTeX) and verified references (`refs.bib`) |
| `drafts/` | Peer-review draft: Markdown sources and the built Word document |
| `brief/` | Policy brief for the FTC Bureau of Consumer Protection |
| `site/` | GitHub Pages site: summary, searchable results table, explainer |

## Reproducing the analysis

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
playwright install chromium
cp .env.example .env    # then fill in your contact address and snapshot date
pytest                  # offline checks, no network
```

Run the notebooks in `notebooks/` in numeric order, top to bottom. Each one reads from the outputs of the one before it. The same steps can be run from the command line with `python run_pipeline.py <step>` (run it with no step to see the list).

To run the whole pipeline in Google Colab, upload `colab/LootBoxAudit_Colab.ipynb` (**File → Upload notebook**). It carries a copy of the code inside it, so it needs no GitHub access, and it saves results to your Google Drive. Rebuild it after changing the code, config or codebook with `python colab/build_colab.py` (add `--with-data` to also make a private `dist/lootaudit_data.zip` of collected data to upload). The older `notebooks/00_colab_setup.ipynb` clones the repo with a GitHub token instead.

## Data collection ethics

- Official APIs are used wherever they exist; scraping is a fallback.
- Every collector respects robots.txt, rate-limits its requests, and sends a User-Agent that names the project and a contact address.
- Only public pages are collected. No logins, no player data, no reviews or other user-generated content.
- Raw HTML is kept privately as evidence. Only derived codes, with archive links for each record, are published.

## License

- Code: [MIT](LICENSE)
- Data and documentation: [CC BY 4.0](LICENSE-DATA.md)

# Loot Box Odds Disclosure Audit

An empirical audit of how top-grossing video games show loot box odds to players in four markets with different rules: South Korea (legal mandate), the United Kingdom (industry self-regulation), the United States (platform rules and FTC enforcement), and Belgium (nominal ban). It covers mobile, PC, and console storefronts.

SDS 570 capstone, Arizona State University.

## Where to find each grading criterion

The whole project is in one Word file, [`Nick_Rogers_Capstone_Full_Draft.docx`](drafts/Nick_Rogers_Capstone_Full_Draft.docx), with the Markdown sources in [`drafts/`](drafts/). The competency statement is submitted with it as a separate document.

| Criterion | Where to find it |
|---|---|
| **Mastery: Empirical Social Research** | The journal manuscript for *Games: Research and Practice*: introduction, literature and research questions ([§1–3](drafts/02_manuscript_front.md)), method ([§4](drafts/03_manuscript_method.md)), results, discussion and conclusion ([§5–7](drafts/04_manuscript_results.md)). Open dataset [`data/processed/coded_units.csv`](data/processed/coded_units.csv) and [`codebook/`](codebook/) |
| **Proficiency: Data Ethics and Policy** | Policy brief for the FTC Bureau of Consumer Protection ([Appendix A](drafts/05_policy_brief.md)); ethics and store terms in manuscript [§4.8](drafts/03_manuscript_method.md) and [`config/terms_review.md`](config/terms_review.md); [Data collection ethics](#data-collection-ethics) below |
| **Proficiency: Exploratory and Computational Data Analysis** | Collectors in [`scrapers/`](scrapers/), coding in [`coding/`](coding/), statistical tests in [`analysis/`](analysis/); [`notebooks/`](notebooks/), run in order, each with a "Wrong turns" section; lay narrative of the analysis and its wrong turns ([Appendix B](drafts/06_lay_narrative.md)) |
| **Proficiency: Theory Application and Critique** | Mandated-disclosure theory (Ben-Shahar & Schneider, 2011, 2014) applied in manuscript [§1–2](drafts/02_manuscript_front.md) and critiqued against the findings in [§6.1](drafts/04_manuscript_results.md) |
| **Proficiency: Public Explanation** | Explainer for parents and young players ([Appendix C](drafts/07_explainer.md)), published on the [website](https://ndroger1.github.io/loot-box-odds-audit/explainer.html) and open for comments on the [Issues page](https://github.com/ndroger1/loot-box-odds-audit/issues) |
| **Grounded in peer-reviewed literature** | Background and related work in manuscript [§2](drafts/02_manuscript_front.md) (harms, compliance audits, dark patterns, regulatory regimes); [reference list](drafts/04b_references.md) in APA 7 (24 sources, 18 of them scholarly journal articles, conference papers or books) |
| **Complete, polished project** | [`Nick_Rogers_Capstone_Full_Draft.docx`](drafts/Nick_Rogers_Capstone_Full_Draft.docx): manuscript, references and Appendices A–D in one file; [project website](https://ndroger1.github.io/loot-box-odds-audit/) with a searchable results table |
| **Public repository with a clear README** | This README: summary (above), [pilot findings](#pilot-findings-iphone-app-store-provisional), [how the repository is laid out](#repository-layout) and [how to reproduce the analysis](#reproducing-the-analysis); data and code notes in [Appendix D](drafts/08_appendix_data_code.md) |
| **Organization contact** | Not applicable: the project did not involve an outside organization |

> **Status (December 8, 2026): final SDS 570 capstone submission, with pilot results.** The collection, coding and analysis pipeline is built and tested, and every deliverable is complete. The results come from a pilot on the **iPhone App Store** only: charts and listings collected November 22, 2026, publishers' websites crawled December 7, 2026 (`logs/RUN_NOTES.md` explains the 15-day gap). Steam and the console stores are on hold pending a ruling on their terms of use (`config/terms_review.md`). All codes are **provisional**: the odds rule was tightened after a hand check found false positives (rules 0.3-draft, `codebook/rule_revisions.md`), and the 40-unit validation sample is drawn (`codebook/validation_sample.csv`) but not yet hand-coded.
>
> **Deliverables**
>
> - **Website:** searchable results table and the explainer, https://ndroger1.github.io/loot-box-odds-audit/
> - **Everything in one file:** [`drafts/Nick_Rogers_Capstone_Full_Draft.docx`](drafts/Nick_Rogers_Capstone_Full_Draft.docx), built from the Markdown in `drafts/` with `python drafts/build_docx.py`
> - **Manuscript** for *Games: Research and Practice* (ACM): `drafts/02`–`04`, references in `drafts/04b_references.md`
> - **Policy brief** for the FTC Bureau of Consumer Protection (Appendix A): `drafts/05_policy_brief.md`
> - **Lay narrative** of the analysis and its wrong turns (Appendix B): `drafts/06_lay_narrative.md`
> - **Public explainer** for parents and young players (Appendix C): `drafts/07_explainer.md`, open for comments on the [Issues page](https://github.com/ndroger1/loot-box-odds-audit/issues)
> - **Data and code notes** (Appendix D): `drafts/08_appendix_data_code.md`
> - **Open dataset and codebook:** `data/processed/coded_units.csv`, `codebook/` (CC BY 4.0)
> - **Analysis:** `notebooks/` (run in order; wrong turns kept), `analysis/`, `coding/`; the store-listing pilot is in `notebooks/06_pilot_app_store.ipynb`

## Pilot findings (iPhone App Store, provisional)

Top 50 grossing iPhone games in each market (200 title–market units). Listings collected November 22, 2026; publisher sites crawled December 7, 2026. Automated codes, not yet validated.

![App Store pilot: store-listing signals by market](figures/pilot_fig1_store_signals_by_market.png)

- **No listing in any market showed loot box odds.**
- **Publisher websites almost never showed odds.** A crawl of publishers' sites (December 7, 2026) found odds for 2 of 93 loot-box units with a known code: Korea 1 of 11, UK 0 of 29, US 0 of 25, Belgium 1 of 28 (p = .40). The first rule set flagged seven; a hand check found five false positives, so numeric odds now need at least three rates near an odds term (rules 0.3-draft, `codebook/rule_revisions.md`).
- **Apple's "Loot Boxes" advisory** appeared on 60% of top games in the UK, 56% in the US and 68% in Belgium, where paid loot boxes are formally banned. It is identical for the same game across markets, and Korean listings don't show it.
- **Publishers' own descriptions** declared loot boxes more often in the UK (32%) and Belgium (40%) than in the US (18%). Four games declared them in the UK and Belgium but not in the US.
- **Korean listings** used the statute's "contains probability-type items" notice (5 of 50), without giving rates.
- **All 50 Belgian listings were in English.** This may be an artifact of querying without a language parameter; the next run will check.

![Publisher-site odds disclosure by regime](figures/fig1_disclosure_by_platform_regime.png)

## Research questions

**Central question:** How does a market's regulatory environment shape the way top-grossing games present loot box odds to players?

1. **RQ1.** How do the prevalence and completeness of odds disclosure differ across governance models and across mobile, PC, and console?
2. **RQ2.** How easy are odds to find, and how are they presented (clicks to reach them, placement, format, link to real-money prices)? Which presentation choices match recognized dark-pattern types?
3. **RQ3.** Does the same game present its loot boxes or odds differently depending on the market?

## Sample

- One snapshot date for all collection. (The pilot covers the iPhone App Store only, on two dates; see Status.)
- Unit of analysis: one title on one platform in one market.
- Markets: `KR`, `GB`, `US`, `BE`.
- Storefronts: iPhone App Store (top 50 grossing), Steam (top 50 Top Sellers), PlayStation Store, Xbox Store, and Nintendo eShop (top 25 best-sellers each).

## Repository layout

| Folder | Contents |
|---|---|
| `config/` | Store endpoints, terms-of-use flags, reviewed publisher seed list |
| `scrapers/` | Chart, store-page, and publisher-site collectors; Wayback archiving (not used in the pilot) |
| `coding/` | Keyword matching, coding rules, Public Disclosure Index, validation |
| `analysis/` | Statistical tests (RQ1–RQ3) and figures |
| `tests/` | Offline tests on made-up inputs (`pytest`) |
| `data/raw/` | Private HTML and captures (not published; gitignored) |
| `data/interim/` | Intermediate files between collection and coding |
| `data/processed/` | Coded dataset (CSV) and pilot tables; variables are defined in `codebook/codebook.md` and Appendix D |
| `codebook/` | Codebook, keyword dictionary, validation report, rule-revision log |
| `notebooks/` | Analysis notebooks, numbered and run in order, with wrong turns kept |
| `figures/` | Figures used in the manuscript and site |
| `manuscript/` | ACM `acmart` LaTeX template and verified references (`refs.bib`); the manuscript text is in `drafts/` |
| `drafts/` | Final submission: manuscript, brief, narrative, explainer and appendix as Markdown, plus the built Word document |
| `logs/` | Run notes (collection dates and known problems) |
| `colab/` | Self-contained Google Colab notebook and its builder |
| `site/` | GitHub Pages site (published by `.github/workflows/pages.yml`): summary, searchable results table, explainer |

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
- Raw HTML is kept privately as evidence. Only derived codes are published, each with references to its private captures (`evidence_refs`) and the URL of any odds page found.

## License

- Code: [MIT](LICENSE)
- Data and documentation: [CC BY 4.0](LICENSE-DATA.md)

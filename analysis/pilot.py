"""Pilot analysis of App Store store pages (one platform, four markets).

The full design codes store pages AND publisher sites. In the pilot only the
App Store was unlocked (config/terms_review.md) and the publisher crawl has not
run, because its seed list must be reviewed by hand first. So this module
analyses what the store page alone shows, per market:

- apple_lootbox_advisory  Apple's own "Loot Boxes" content advisory on the listing
                          (any advisory naming loot boxes / 확률형 아이템 / random items)
- desc_lootbox_terms      a loot box term in the description written by the publisher
- desc_odds_mention       any odds-related term in the description (broad; not a disclosure)
- desc_odds_numeric       an odds term within 300 characters of a percentage
- description_language    language the description is written in

The advisory is kept apart from the description because Apple assigns it (via
the developer's age-rating questionnaire), while the description is the
publisher's own text. Codebook 0.2 counts both as "store" signals; whether to
add the advisory as its own label code is a proposed rule revision (0.3).

Tests: Monte Carlo exact test across the four markets (RQ1-style), Cochran's Q
for titles charting in every market (RQ3-style). These are store-page results,
not the study's full disclosure codes; the write-up must say so.

    python -m analysis.pilot    # writes data/processed/pilot_* and figures/pilot_*
"""

from __future__ import annotations

import json
import re
from collections import Counter

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from statsmodels.stats.contingency_tables import cochrans_q

from coding.dictionary import find_terms, windows_with_language
from coding.rules import odds_evidence
from scrapers.config import MARKETS
from scrapers.records import FIGURES, INTERIM, PROCESSED, raw_dir, read_jsonl

from .figures import INK, MUTED, REGIME_COLOR, REGIME_LABEL, _note, _save
from .stats import monte_carlo_exact

HANGUL = re.compile(r"[가-힣]")
LATIN = re.compile(r"[A-Za-z]")
STOP = {
    "en": {"the", "and", "you", "your", "with", "for", "to", "of", "in", "is"},
    "nl": {"de", "het", "een", "en", "je", "jouw", "van", "met", "voor", "op", "is", "speel"},
    "fr": {"le", "la", "les", "et", "vous", "votre", "des", "avec", "pour", "est", "jouez", "un", "une"},
    "de": {"der", "die", "das", "und", "du", "dein", "mit", "für", "ist", "spiele", "ein", "eine"},
}
VARIABLES = ["apple_lootbox_advisory", "desc_lootbox_terms", "desc_odds_mention", "desc_odds_numeric"]
VAR_LABEL = {
    "apple_lootbox_advisory": "Apple 'Loot Boxes'\nadvisory",
    "desc_lootbox_terms": "Loot box term in\ndescription",
    "desc_odds_mention": "Odds-related term\nin description",
    "desc_odds_numeric": "Numeric odds in\ndescription",
}


def language_of(text: str) -> str:
    """Rough language of a description: Hangul share for Korean, stop words otherwise."""
    text = text or ""
    hangul, latin = len(HANGUL.findall(text)), len(LATIN.findall(text))
    if hangul + latin == 0:
        return "unknown"
    if hangul / (hangul + latin) > 0.3:
        return "ko"
    words = Counter(re.findall(r"[a-zà-ÿ]+", text.lower()))
    scores = {lang: sum(words[w] for w in stop) for lang, stop in STOP.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] >= 3 else "unknown"


def market_language_ok(lang: str, market: str) -> bool:
    return lang in {"KR": {"ko"}, "GB": {"en"}, "US": {"en"}, "BE": {"nl", "fr", "de"}}[market]


def build() -> pd.DataFrame:
    charts = pd.read_csv(INTERIM / "charts.csv", dtype={"store_id": str})
    charts = charts[charts["platform"] == "ios"]
    pages = {(r["market"], str(r["store_id"])): r for r in read_jsonl(INTERIM / "store_pages.jsonl")
             if r.get("platform") == "ios"}
    rows = []
    for _, c in charts.iterrows():
        rec = pages.get((c["market"], c["store_id"]))
        row = {"snapshot_date": c["snapshot_date"], "market": c["market"], "regime": MARKETS[c["market"]],
               "rank": int(c["rank"]), "title": c["title"], "store_id": c["store_id"],
               "publisher": c.get("publisher"), "store_collected": "yes" if rec else "no"}
        if rec:
            text = rec.get("description", "") or ""
            adv = rec.get("label_text", "") or ""
            adv_hits = find_terms(adv)
            hits = find_terms(text)
            ev = odds_evidence(text)
            lang = language_of(text)
            row.update({
                "apple_lootbox_advisory": "yes" if (adv_hits["lootbox"] or adv_hits["label"]) else "no",
                "desc_lootbox_terms": "yes" if hits["lootbox"] else "no",
                "desc_odds_mention": "yes" if hits["odds"] else "no",
                "desc_odds_numeric": "yes" if ev["rates"] > 0 else "no",
                "desc_rates_count": ev["rates"],
                "lootbox_terms_found": "; ".join(hits["lootbox"]),
                "odds_terms_found": "; ".join(hits["odds"]),
                "advisories": rec.get("label_text", ""),
                "age_rating": rec.get("age_rating"),
                "description_language": lang,
                "description_in_market_language": "yes" if market_language_ok(lang, c["market"])
                else ("unknown" if lang == "unknown" else "no"),
                "description_chars": len(rec.get("description", "")),
                "evidence_ref": rec.get("evidence_ref"),
                "odds_snippet": (windows_with_language(text, "odds", 120) or [("", "")])[0][0]
                .replace("\n", " ") if hits["odds"] else "",
            })
        else:
            for v in VARIABLES + ["description_in_market_language"]:
                row[v] = "unknown"
        rows.append(row)
    return pd.DataFrame(rows)


def by_market(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for m in MARKETS:
        sub = df[(df["market"] == m) & (df["store_collected"] == "yes")]
        row = {"market": m, "regime": MARKETS[m], "n_charted": int((df["market"] == m).sum()),
               "n_collected": len(sub)}
        for v in VARIABLES + ["description_in_market_language"]:
            known = sub[sub[v].isin(["yes", "no"])]
            row[f"{v}_yes"] = int((known[v] == "yes").sum())
            row[f"{v}_n"] = len(known)
            row[f"{v}_share"] = row[f"{v}_yes"] / len(known) if len(known) else np.nan
        out.append(row)
    return pd.DataFrame(out)


# Apple's content advisories are not shown on Korean listings (the KR storefront
# shows the Korean rating body's notice instead), so advisory comparisons use
# GB, US and BE only; a KR "no" there would be structural, not a finding.
MARKETS_FOR = {"apple_lootbox_advisory": ["GB", "US", "BE"]}


def _test_set(df: pd.DataFrame, v: str, markets: list[str]) -> dict:
    sub = df[df["market"].isin(markets) & df[v].isin(["yes", "no"])]
    out = {"markets": markets, "across_markets": monte_carlo_exact(sub["market"], sub[v])}
    counts = sub.groupby("store_id")["market"].nunique()
    ids = counts[counts == len(markets)].index
    wide = (sub[sub["store_id"].isin(ids)].assign(y=lambda d: (d[v] == "yes").astype(int))
            .pivot_table(index="store_id", columns="market", values="y", aggfunc="first")
            .reindex(columns=markets).dropna())
    differ = wide.index[wide.nunique(axis=1) > 1]
    names = sub.drop_duplicates("store_id").set_index("store_id")["title"]
    same = {"n_titles": len(wide), "titles_that_differ": len(differ),
            "yes_by_market": {m: int(wide[m].sum()) for m in markets},
            "differing_titles": {str(names.get(i, i)): {m: int(wide.loc[i, m]) for m in markets} for i in differ}}
    if len(differ):
        q = cochrans_q(wide.to_numpy())
        same.update({"Q": float(q.statistic), "p_value": float(q.pvalue)})
    out["same_title"] = same
    return out


def tests(df: pd.DataFrame) -> dict:
    col = df[df["store_collected"] == "yes"].copy()
    col["any_lootbox_signal"] = np.where((col["apple_lootbox_advisory"] == "yes")
                                         | (col["desc_lootbox_terms"] == "yes"), "yes", "no")
    res = {}
    for v in VARIABLES + ["any_lootbox_signal", "description_in_market_language"]:
        res[v] = _test_set(col, v, MARKETS_FOR.get(v, list(MARKETS)))
    # Robustness: description loot box terms without Korea (different language and dictionary)
    res["desc_lootbox_terms_excl_KR"] = _test_set(col, "desc_lootbox_terms", ["GB", "US", "BE"])
    return res


def figure(summary: pd.DataFrame) -> list[str]:
    fig, ax = plt.subplots(figsize=(8, 4.2))
    width = 0.2
    x = np.arange(len(VARIABLES))
    for i, m in enumerate(MARKETS):
        row = summary.set_index("market").loc[m]
        shown = [m in MARKETS_FOR.get(v, list(MARKETS)) for v in VARIABLES]
        vals = [row[f"{v}_share"] * 100 if ok else 0 for v, ok in zip(VARIABLES, shown)]
        bars = ax.bar(x + (i - 1.5) * width, vals, width, color=REGIME_COLOR[MARKETS[m]],
                      label=REGIME_LABEL[MARKETS[m]])
        for b, v, ok in zip(bars, vals, shown):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 1, f"{v:.0f}" if ok else "n/a",
                    ha="center", va="bottom", fontsize=7, color=MUTED)
    ax.set_xticks(x, [VAR_LABEL[v] for v in VARIABLES], fontsize=8.5)
    ax.set_ylabel("Share of top-50 grossing games (%)")
    ax.set_ylim(0, 100)
    ax.set_title("App Store pages: what the store listing itself shows, by market")
    ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper right")
    n = int(summary["n_collected"].sum())
    _note(fig, f"Pilot snapshot {SNAPSHOT}, iPhone App Store top-50 grossing games per market, "
               f"store pages collected via the iTunes Lookup API (n = {n} title-market units). "
               "Store listing only; publisher sites not yet crawled. Values are percentages. "
               "n/a: Apple's content advisories are not shown on Korean listings.", y=-0.04)
    return _save(fig, "pilot_fig1_store_signals_by_market")


SNAPSHOT = ""


def main() -> dict:
    global SNAPSHOT
    df = build()
    SNAPSHOT = str(df["snapshot_date"].iloc[0])
    summary = by_market(df)
    res = tests(df)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    # Text excerpts stay private with the raw captures; only codes are published.
    snippets = df[["market", "rank", "title", "store_id", "odds_terms_found", "odds_snippet"]]
    snippets.to_csv(raw_dir("pilot") / "pilot_odds_snippets.csv", index=False, encoding="utf-8-sig")
    df.drop(columns=["odds_snippet"]).to_csv(PROCESSED / "pilot_ios_store_units.csv", index=False,
                                             encoding="utf-8")
    summary.to_csv(PROCESSED / "pilot_ios_by_market.csv", index=False, encoding="utf-8")
    (PROCESSED / "pilot_tests.json").write_text(json.dumps(res, indent=2, default=float), encoding="utf-8")
    paths = figure(summary)
    advisories = Counter(a.strip() for s in df["advisories"].dropna() for a in str(s).split("|") if a.strip())
    (PROCESSED / "pilot_advisories.json").write_text(json.dumps(advisories.most_common(), indent=2,
                                                                ensure_ascii=False), encoding="utf-8")
    return {"units": len(df), "summary": summary, "tests": res, "figures": paths,
            "advisories": advisories.most_common(15)}


if __name__ == "__main__":
    out = main()
    pd.set_option("display.width", 200)
    print(out["summary"].T)
    print(json.dumps(out["tests"], indent=2, default=float))
    print(out["advisories"])
    print(out["figures"])

## 5 Results (pilot: iPhone App Store)

> **Scope of these results.** Everything in this section comes from the pilot: the iPhone App Store only, top 50 grossing games per market. Charts and store listings were collected on November 22, 2026 (§5.1–5.4). Publishers' websites were crawled on December 7, 2026 (§5.5), 15 days later; §6.4 explains why and what that means. Automated codes have not yet been checked against hand coding, so all figures are provisional.

### 5.1 Collection

Charts were collected for all four markets (50 games each; 200 title–market units), and all 200 store listings were retrieved through the Lookup API, with no failed requests. Charts differed by market: 16 games charted in all four markets and 29 in the UK, US and Belgium. Running the coding pipeline on the store listings alone coded 108 units as having loot boxes (KR 7, GB 33, US 30, BE 38) and 92 as *unknown*. Every unit's `odds_disclosed` code is *unknown*, because the rules require the publisher site before a game can be coded as not disclosing, and no PDI could be computed. This is the conservative behavior the rules were designed for, and it confirms that the store listing alone cannot answer RQ1; §5.5 adds the publisher sites.

The analysis below therefore uses four store-level signals (`analysis/pilot.py`), with Apple's content advisories kept apart from the publisher's own description text, because Apple assigns the first and the publisher writes the second.

![Figure 1. Share of the top 50 grossing iPhone games in each market whose App Store listing shows each signal (pilot snapshot, November 22, 2026; n = 200 title–market units). Apple's content advisories are not shown on Korean listings (n/a).](../figures/pilot_fig1_store_signals_by_market.png)

| Signal (App Store listing) | KR | GB | US | BE | Test across markets |
|---|---|---|---|---|---|
| Apple "Loot Boxes" content advisory | n/a | 30/50 (60%) | 28/50 (56%) | 34/50 (68%) | GB/US/BE: Monte Carlo exact p = .50 |
| Loot box declared in the description | 6/50 (12%) | 16/50 (32%) | 9/50 (18%) | 20/50 (40%) | All four: p = .005; GB/US/BE: p = .060 |
| Odds-related term in the description | 5/50 (10%) | 0/50 | 0/50 | 0/50 | All four: p = .004 |
| Numeric odds in the description | 0/50 | 0/50 | 0/50 | 0/50 | Not testable |
| Description in a market language | 50/50 | 50/50 | 50/50 | 0/50 | All four: p < .001 |

*Monte Carlo exact tests use 20,000 permutations with fixed margins (seed 570).*

### 5.2 RQ1: Prevalence and completeness (store listing)

**No App Store listing showed odds in any market.** None of the 200 descriptions contained an odds term near a percentage. On the App Store, odds disclosure, if it happens, takes place somewhere other than the listing: inside the game, where Apple's guideline requires odds to be shown before purchase, or on a publisher's website. The listing is where a player decides whether to download a game, so in this pilot no regime put odds in front of players at that decision point.

**Loot boxes were common in every market where Apple shows its advisory, and most common in Belgium.** Apple's "Loot Boxes" content advisory appeared on 60% of the top 50 grossing games in the UK, 56% in the US and 68% in Belgium. The differences between the three markets were not statistically significant (p = .50). Belgium's high share is notable given that paid loot boxes are formally treated as illegal gambling there; it is consistent with earlier evidence that the Belgian ban is not enforced in practice (Xiao, 2023b). Korean listings do not show Apple's content advisories at all. Instead, six of them carry the Korean rating body's age-rating notice, so the advisory cannot be compared with Korea.

**Korea's listings point to the law, but not to the odds.** Five of the 50 Korean listings (10%) contained an odds-related term, and none in the other markets did (p = .004). On inspection, these are short notices, typically 확률형 아이템 포함 ("contains probability-type items"), the term the Korean statute uses. They tell the player that a game sells chance-based items, but none of them states a rate.

### 5.3 RQ2: Findability and presentation (store listing)

Publishers' own descriptions declared loot boxes far less often than Apple's advisory flagged them. Of the games carrying the advisory, the description also declared loot boxes in 13 of 30 in the UK, 7 of 28 in the US and 16 of 34 in Belgium. Where publishers did declare them, they typically used a one-line, parenthetical formula such as "(contains loot boxes)" or "includes optional in-game purchases, including random items", often placed after the feature list.

**All 50 Belgian listings were in English.** None was in Dutch, French or German, while every Korean listing was in Korean. If the same holds for a Belgian player's device, a Dutch- or French-speaking player would read about a game's loot boxes in a language that is not one of their country's official languages. This is a candidate for the *interface interference* (language barrier) type in the coding frame. It has an important caveat, however. The Lookup API was queried with a country code only, so it returned the storefront's default language. A player whose device is set to Dutch or French may see a localized listing. The full snapshot will request each Belgian language explicitly before any conclusion is drawn.

The PDI, clicks to odds and price linkage cannot be measured from listings alone; §5.5 reports them from the publisher crawl.

### 5.4 RQ3: The same game across markets

**Apple's advisory was identical across markets.** For all 29 games that charted in the UK, the US and Belgium, the advisory was either present in all three markets or absent in all three (18 of 29 present). This suggests that Apple assigns the advisory once per app, from the developer's age-rating answers, rather than per market.

**Publishers' own declarations differed by market.** Among the same 29 games, four declared loot boxes in their UK and Belgian descriptions but not in their US description (*Gossip Harbor*, *Whiteout Survival*, *Last War: Survival* and *Kingshot*); no game showed the reverse pattern (Cochran's Q = 8.0, p = .018; exact McNemar UK vs US, 4 discordant pairs, p = .125). Across the 16 games that charted in all four markets, five declared loot boxes in at least one market but not in all of them (Q = 13.1, p = .004). The UK–Belgium match is consistent with publishers writing one English description for UK and European storefronts that includes a declaration (in line with Ukie's principles and European labeling practice), and a separate US description without one. With four discordant titles, this is a pattern to test in the full snapshot, not yet a finding.

### 5.5 Publisher websites (crawled December 7, 2026)

The crawler reached publisher sites for 163 of the 200 units (KR 42, GB 41, US 41, BE 39). The other 37 were not crawled: 33 had no publisher site in the reviewed seed list, and 4 were not reached. With publisher evidence added, the pipeline coded 117 units as having loot boxes (KR 11, GB 35, US 32, BE 39). Of these, 93 received a known disclosure code; the other 24 stayed *unknown* and, following the rules, are left out of the tests below.

**A rule revision before these results.** Under the first rule set (0.2-draft), seven units were coded as disclosing odds. I checked each saved page by hand, and five were false positives: a *Pokémon GO* event post and a Peak marketing blog post (counted for *Toon Blast* in three markets) each had a single percentage beside the word "probability" (확률), and a Chess.com news article gave four win probabilities for a chess match. The two genuine pages listed 10 and 87 rates. The rules now require at least three distinct percentages near odds terms (five if the only odds terms nearby are ones the dictionary marks as broad, such as "odds") (0.3-draft; `codebook/rule_revisions.md`). The threshold was set after seeing these data, so the hand-coded validation (§4.5) has to confirm it. All results below use 0.3-draft.

**RQ1: odds were almost absent in every regime.** Odds were found on publisher sites for 2 of the 93 loot-box units with a known code (2%): 1 of 11 in Korea, 0 of 29 in the UK, 0 of 25 in the US and 1 of 28 in Belgium (Figure 2). The difference between regimes was not statistically significant (Monte Carlo exact p = .40), and no pairwise difference survived Holm correction. Of the two, *Rise of Kingdoms* in Belgium published a full probability table for its paid items (87 rates). The Korean unit, *한게임 포커*, published a probability table for "Weekly Gold", a weekly 1,000-won subscription that enters players in a draw for in-game poker money. Whether a paid prize draw counts as a loot box under the codebook is a judgment the validation coder will make.

![Figure 2. Share of loot-box units whose publisher site disclosed numeric odds, by regime (iPhone App Store pilot; rules 0.3-draft; n = 93 units with a known code, 24 unknown excluded).](../figures/fig1_disclosure_by_platform_regime.png)

**RQ2: findability and presentation.** Both odds pages were on publisher websites; none was on a store listing (§5.2). *Rise of Kingdoms*' page was one click from the crawler's start page and the Korean page four (Figure 3). With two units, clicks cannot be compared between regimes. Neither page tied odds to a real-money price beside the rates or disclosed a pity or guarantee rule. The Korean page was in Korean; the Belgian page was in English, not in one of Belgium's official languages, the same language-barrier candidate seen in the Belgian listings (§5.3).

![Figure 3. Clicks from the publisher start page to the odds page, for the two units with odds (shortest path found by a breadth-first crawl).](../figures/fig3_clicks_to_odds_by_regime.png)

**Public Disclosure Index.** The PDI could be computed for 93 units. It was 0 for 90 of them; the mean was 0.11 out of 10 and the highest score was 5 (Figure 4). Mean scores were 0.45 in Korea (n = 11), 0.18 in Belgium (n = 28) and 0 in the UK (n = 29) and the US (n = 25). The difference reached conventional significance (Kruskal–Wallis H = 9.39, p = .025, ε² = .07), but it rests on only three units with a score above zero, two in Korea and one in Belgium, and would not survive a single recode. I do not treat it as evidence that regimes differ. The 24 units with an unknown component had no score; scoring their unknown components as 0 or as 1 (§4.6) puts the mean across all 117 loot-box units between 0.11 and 1.34, so how those units are resolved matters more than any difference between regimes.

![Figure 4. Public Disclosure Index (0–10) by regime for title–market units with loot boxes (rules 0.3-draft; n = 93).](../figures/fig2_pdi_by_regime.png)

**RQ3: too few shared titles to test.** Only one title, listed as 테이스티 트레블: 합성 게임, had loot boxes and a known disclosure code in all four markets, and its publisher site disclosed odds in none of them (Figure 5). Cochran's Q, the Friedman test and the clustered logistic regression planned in §4.7 therefore could not be estimated: with one shared title there is nothing to compare, and the regression did not converge because no unit in the UK or the US disclosed odds. Same-title comparison of publisher-side disclosure has to wait for a larger sample; the store-listing comparison in §5.4 remains the pilot's evidence for RQ3.

![Figure 5. The one title with loot boxes and a known disclosure code in all four markets.](../figures/fig4_same_title_across_markets.png)

## 6 Discussion

### 6.1 What the pilot suggests about mandated disclosure

Ben-Shahar and Schneider (2011, 2014) argue that disclosure mandates tend to produce more disclosure without producing better-informed decisions. The pilot offers an early, narrow illustration. Across four regulatory regimes, the App Store listing (the page where a player decides to download a game) carried **notices that loot boxes exist** in many cases, but **no odds** in any case. Apple's platform-wide advisory, Korea's statutory "contains probability-type items" notices and the self-declarations found in UK and Belgian descriptions all tell a player that chance-based purchases exist. None of them tells the player what the chances are, what a draw costs or whether a guarantee applies. At the listing stage, disclosure takes the form of disclosure *about* disclosure.

That may be appropriate: odds belong with the purchase, and Apple's own rule places them there. But the publisher crawl almost never found odds on publishers' websites either: odds turned up for 2 of 93 loot-box units with a known code, one in Korea and one in Belgium, and none in the UK or the US. Korea's mandate put the statute's notice on the listing, but on this evidence no regime put usable odds within reach of a player outside the game. Odds shown inside games, where Apple's rule requires them, were outside this audit's scope (no games were installed), so the pilot cannot say whether disclosure works at the point of purchase itself. The pilot shows why presentation measures matter. Coding only "is there a loot box notice?" would make all four regimes look similar, and would miss whether the notice is backed by usable information.

### 6.2 Regulation and the publisher's own words

The second early pattern is that **the platform's label was uniform across markets, while publishers' text was not.** Apple's advisory followed the app, not the market. Publishers' descriptions, by contrast, carried loot box declarations more often in the UK and Belgium than in the US, and in Korea took the form of the statute's own terminology. If this holds in the full sample, it suggests that national rules, including voluntary ones, shape what publishers write even where a platform rule already applies everywhere. That is the core of RQ3. The Belgian case is the sharpest: in the one market where paid loot boxes are formally prohibited, top-grossing games were the most likely both to carry Apple's advisory and to declare loot boxes in their own text, in English.

### 6.3 Implications

For platforms, a single advisory applied worldwide is a low-cost way to flag loot boxes, and on the App Store it now appears on most top-grossing games in three of the four markets. A flag is not an odds disclosure, though, and it does not appear on Korean listings. For regulators, the pilot points to the listing as an under-used place to require information that matters at the moment of download, such as a link to the odds and pity rules. The full study will test whether markets with stronger rules put that information closer to players.

### 6.4 Limitations

- **One platform, two collection dates.** The pilot covers only the App Store. It cannot speak to Steam or the console stores, or to odds shown inside games. Charts and listings were collected on November 22, 2026, and publisher sites on December 7, because the first crawl silently fetched no pages after a change in the crawling library and had to be re-run. Publisher-side codes therefore describe sites as they stood 15 days after the charts, which breaks the single-snapshot design; the full study will collect everything on one date.
- **Small numbers on publisher sites.** Two units with odds, 37 units not crawled and one title shared across all four markets give the regime comparisons little power. Non-significant results here are not evidence of no difference, and the one significant result (the PDI) rests on three units.
- **A rule set after seeing the data.** The minimum-rates thresholds for numeric odds (0.3-draft) were chosen after five false positives were found by hand in this pilot. They may now miss very short odds tables (an item with two outcomes, for example). The validation sample has to test it, and the full snapshot should use the validated rule without further tuning.
- **Odds pages not archived publicly.** The design saves odds pages to the Wayback Machine. The pilot kept private local captures instead; the full study should restore public archiving so others can check every code.
- **No validation yet.** The automated codes have not been compared with hand coding. The 40-unit validation sample has been drawn (`codebook/validation_sample.csv`) but not yet coded. The dictionary's broad terms produced false positives under the first rule set (§5.5), and phrasings outside the dictionary would be missed.
- **Language of listings.** Belgian listings were retrieved in the storefront's default language. A player's device language may change what they see.
- **Text only.** Notices or odds that appear only in screenshots or videos are not captured.
- **Association, not causation.** Markets differ in many ways besides regulation, and multinational games dominate every chart.
- **Terms and permission.** The App Store was unlocked for this pilot pending a ruling on its terms (§4.8). If that ruling is negative, the pilot data will be withdrawn and the App Store sampled from a chart tracker.

## 7 Conclusion

This draft sets out a four-regime, five-platform audit of loot box odds disclosure and reports a pilot on the iPhone App Store, including a crawl of publishers' websites. In the pilot, no listing in any market showed odds. Apple's platform-wide "Loot Boxes" advisory flagged most top-grossing games in the UK, the US and Belgium, and flagged them identically across those markets. Publishers' own descriptions declared loot boxes more often in the UK and Belgium than in the US, and Korean listings used the statute's "probability-type item" notice. On publishers' websites, odds were found for only 2 of 93 loot-box units with a known code, one in Korea and one in Belgium. Across all four regimes, players were told that loot boxes exist far more often than they were told the odds. A validated, single-date snapshot that adds Steam and the console stores will test whether these patterns hold, and whether stronger rules bring odds closer to the moment a player decides to pay.

**Data availability.** The coded dataset (`data/processed/coded_units.csv`), codebook, keyword dictionary and all code are openly available at https://github.com/ndroger1/loot-box-odds-audit (code under the MIT license; data and codebook under CC BY 4.0). Raw page captures are kept privately as evidence and are not redistributed.

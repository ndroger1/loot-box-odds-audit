## 5 Results (pilot: iPhone App Store)

> **Scope of these results.** Everything in this section comes from the pilot snapshot: App Store listings only, top 50 grossing games per market, collected on 22 November 2026. Publisher sites, where most odds tables are expected to sit, have not been crawled yet, so the study's main disclosure codes (`odds_disclosed`, clicks to odds, the PDI) cannot yet be computed. The pilot reports what the **store listing itself** shows. Automated codes have not yet been checked against hand coding, so all figures are provisional.

### 5.1 Collection

Charts were collected for all four markets (50 games each; 200 title–market units), and all 200 store listings were retrieved through the Lookup API, with no failed requests. Charts differed by market: 16 games charted in all four markets and 29 in the UK, US and Belgium. Running the full coding pipeline on the pilot data coded 108 units as having loot boxes (KR 7, GB 33, US 30, BE 38) and 92 as *unknown*. Every unit's `odds_disclosed` code is *unknown*, because the rules require the publisher site before a game can be coded as not disclosing, and no PDI could be computed. This is the conservative behaviour the rules were designed for, and it confirms that the store listing alone cannot answer RQ1.

The analysis below therefore uses four store-level signals (`analysis/pilot.py`), with Apple's content advisories kept apart from the publisher's own description text, because Apple assigns the first and the publisher writes the second.

![Figure 1. Share of the top 50 grossing iPhone games in each market whose App Store listing shows each signal (pilot snapshot, 22 November 2026; n = 200 title–market units). Apple's content advisories are not shown on Korean listings (n/a).](../figures/pilot_fig1_store_signals_by_market.png)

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

**Loot boxes were common in every market where Apple shows its advisory, and most common in Belgium.** Apple's "Loot Boxes" content advisory appeared on 60% of the top 50 grossing games in the UK, 56% in the US and 68% in Belgium. The differences between the three markets were not statistically significant (p = .50). Belgium's high share is notable given that paid loot boxes are formally treated as illegal gambling there; it is consistent with earlier evidence that the Belgian ban is not enforced in practice [Xiao 2023b]. Korean listings do not show Apple's content advisories at all. Instead, six of them carry the Korean rating body's age-rating notice, so the advisory cannot be compared with Korea.

**Korea's listings point to the law, but not to the odds.** Five of the 50 Korean listings (10%) contained an odds-related term, and none in the other markets did (p = .004). On inspection, these are short notices, typically 확률형 아이템 포함 ("contains probability-type items"), the term the Korean statute uses. They tell the player that a game sells chance-based items, but none of them states a rate.

### 5.3 RQ2: Findability and presentation (store listing)

Publishers' own descriptions declared loot boxes far less often than Apple's advisory flagged them. Of the games carrying the advisory, the description also declared loot boxes in 13 of 30 in the UK, 7 of 28 in the US and 16 of 34 in Belgium. Where publishers did declare them, they typically used a one-line, parenthetical formula such as "(contains loot boxes)" or "includes optional in-game purchases, including random items", often placed after the feature list.

**All 50 Belgian listings were in English.** None was in Dutch, French or German, while every Korean listing was in Korean. If the same holds for a Belgian player's device, a Dutch- or French-speaking player would read about a game's loot boxes in a language that is not one of their country's official languages. This is a candidate for the *interface interference* (language barrier) type in the coding frame. It has an important caveat, however. The Lookup API was queried with a country code only, so it returned the storefront's default language. A player whose device is set to Dutch or French may see a localised listing. The full snapshot will request each Belgian language explicitly before any conclusion is drawn.

The PDI, clicks to odds and price linkage cannot be measured from listings alone, and will be reported from the full snapshot.

### 5.4 RQ3: The same game across markets

**Apple's advisory was identical across markets.** For all 29 games that charted in the UK, the US and Belgium, the advisory was either present in all three markets or absent in all three (18 of 29 present). This suggests that Apple assigns the advisory once per app, from the developer's age-rating answers, rather than per market.

**Publishers' own declarations differed by market.** Among the same 29 games, four declared loot boxes in their UK and Belgian descriptions but not in their US description (*Gossip Harbor*, *Whiteout Survival*, *Last War: Survival* and *Kingshot*); no game showed the reverse pattern (Cochran's Q = 8.0, p = .018; exact McNemar UK vs US, 4 discordant pairs, p = .125). Across the 16 games that charted in all four markets, five declared loot boxes in at least one market but not in all of them (Q = 13.1, p = .004). The UK–Belgium match is consistent with publishers writing one English description for UK and European storefronts that includes a declaration (in line with Ukie's principles and European labelling practice), and a separate US description without one. With four discordant titles, this is a pattern to test in the full snapshot, not yet a finding.

## 6 Discussion

### 6.1 What the pilot suggests about mandated disclosure

Ben-Shahar and Schneider [2011; 2014] argue that disclosure mandates tend to produce more disclosure without producing better-informed decisions. The pilot offers an early, narrow illustration. Across four regulatory regimes, the App Store listing (the page where a player decides to download a game) carried **notices that loot boxes exist** in many cases, but **no odds** in any case. Apple's platform-wide advisory, Korea's statutory "contains probability-type items" notices and the self-declarations found in UK and Belgian descriptions all tell a player that chance-based purchases exist. None of them tells the player what the chances are, what a draw costs or whether a guarantee applies. At the listing stage, disclosure takes the form of disclosure *about* disclosure.

That may be appropriate: odds belong with the purchase, and Apple's own rule places them there. Whether odds are then findable and usable at the point of purchase, and on publishers' websites, is the question the full snapshot answers. The pilot shows why presentation measures matter. Coding only "is there a loot box notice?" would make all four regimes look similar, and would miss whether the notice is backed by usable information.

### 6.2 Regulation and the publisher's own words

The second early pattern is that **the platform's label was uniform across markets, while publishers' text was not.** Apple's advisory followed the app, not the market. Publishers' descriptions, by contrast, carried loot box declarations more often in the UK and Belgium than in the US, and in Korea took the form of the statute's own terminology. If this holds in the full sample, it suggests that national rules, including voluntary ones, shape what publishers write even where a platform rule already applies everywhere. That is the core of RQ3. The Belgian case is the sharpest: in the one market where paid loot boxes are formally prohibited, top-grossing games were the most likely both to carry Apple's advisory and to declare loot boxes in their own text, in English.

### 6.3 Implications

For platforms, a single advisory applied worldwide is a low-cost way to flag loot boxes, and on the App Store it now appears on most top-grossing games in three of the four markets. A flag is not an odds disclosure, though, and it does not appear on Korean listings. For regulators, the pilot points to the listing as an under-used place to require information that matters at the moment of download, such as a link to the odds and pity rules. The full study will test whether markets with stronger rules put that information closer to players.

### 6.4 Limitations

- **One platform, one snapshot, no publisher sites.** The pilot covers only App Store listings. It cannot speak to Steam or the console stores, to odds shown inside games, or to publisher websites. The main disclosure codes and the PDI are not yet available.
- **No validation yet.** The automated codes have not been compared with hand coding. The dictionary's broad terms may produce false positives (an odds term in a game about "luck"), and phrasings outside the dictionary would be missed.
- **Language of listings.** Belgian listings were retrieved in the storefront's default language. A player's device language may change what they see.
- **Text only.** Notices or odds that appear only in screenshots or videos are not captured.
- **Association, not causation.** Markets differ in many ways besides regulation, and multinational games dominate every chart.
- **Terms and permission.** The App Store was unlocked for this pilot pending the instructor's guidance on store terms (§4.8). If that guidance is negative, the pilot data will be withdrawn and the App Store sampled from a chart tracker.

## 7 Conclusion

This draft sets out a four-regime, five-platform audit of loot box odds disclosure and reports a pilot on the iPhone App Store. In the pilot, no listing in any market showed odds. Apple's platform-wide "Loot Boxes" advisory flagged most top-grossing games in the UK, the US and Belgium, and flagged them identically across those markets. Publishers' own descriptions declared loot boxes more often in the UK and Belgium than in the US, and Korean listings used the statute's "probability-type item" notice. The full snapshot, which adds publisher sites, Steam, consoles and a validation sample, will test whether these early patterns hold, and whether stronger rules bring odds closer to the moment a player decides to pay.

**[Acknowledgements, data availability statement and author contribution statement to be added.]**

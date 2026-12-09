# Appendix B. Lay narrative: what I did, what went wrong, and what comes next

*About 1,000 words, written for a reader with no background in statistics or games research. It goes with the Exploratory and Computational Data Analysis competency, and the notebooks keep every failed approach it mentions.*

## The question

When you buy a loot box in a video game, you're paying for a random prize. Some countries make game companies publish the chances of each prize, some leave it to the industry, and one, Belgium, says paid loot boxes are illegal gambling. I wanted to know whether these different rules change what players actually see. Do games show the odds more clearly where the law demands it?

## The plan

Rather than play hundreds of games, I wrote programs to collect the public pages that players see before they buy. On one day, the programs record the best-selling games on five stores in four countries. They then save each game's store page and search the game company's website for odds tables, counting how many clicks it takes to reach one. A second set of programs reads all that text and codes each game: does it sell loot boxes? Does it show odds? Where are they, and in what language? I'll check a random fifth of these codes by hand, to measure how often the programs get it right.

## The first wrong turn: a score that left out the worst cases

Before collecting anything, I built a 0–10 "disclosure score" and tested it on made-up examples. It had a flaw. A game that sold loot boxes but showed no odds at all ended up with **no score**, not a low one, because some parts of the score asked questions like "are the odds in the local language?" that have no answer when there are no odds. In the real data, that would have quietly removed the least-transparent games from every average, and made every country look better than it is. I changed the rules so that those questions count as "not applicable" and score zero, and I added a test so the mistake can't come back.

## The second wrong turn: I couldn't just collect everything

My project rules say that if a store's terms of service forbid automated collection, I don't collect from it. When I read the terms, PlayStation, Xbox and Nintendo all prohibit scraping, Steam's data feeds aren't officially published, and Apple's terms pull in two directions: it publishes a free lookup service for anyone to use, but its general terms forbid automated "analysis." I recorded each store's clauses and asked my instructor for a ruling. For this draft, I ran a **pilot on the App Store only**, using Apple's public lookup service at the speed Apple asks for. If the answer is no, I'll drop the pilot data and use a commercial chart service instead.

## What the pilot found

I collected the top 50 earning iPhone games in each of the four countries: 200 store pages, with no errors. Four things stood out:

1. **No store page showed the odds.** Not one, in any country. The store page is where you decide whether to download a game, and none of them told players their chances.
2. **Apple flags loot boxes, but the flag is the same everywhere.** Apple now adds a "Loot Boxes" note to store pages. It appeared on about 6 in 10 top games in the UK and US, and nearly 7 in 10 in Belgium, despite the ban. When the same game charted in several countries, Apple's note was identical in each, which tells me Apple sets it once per game, not per country.
3. **What companies write themselves does change by country.** Companies' own descriptions mentioned loot boxes more often in the UK (32%) and Belgium (40%) than in the US (18%). Four games included a "contains loot boxes" line in their UK and Belgian pages and left it out of their American page. That's the kind of country-by-country difference my third research question asks about, although four games is too few to call it a finding yet.
4. **Korean pages use the law's own words.** Some Korean store pages said the game "contains probability-type items," the phrase the Korean law uses. None gave the actual odds.

## The third wrong turn: my program was looking for the wrong label

I had told my program to look for the label "Includes Random Items," which rating agencies add to console and Android games. Apple doesn't use that label. It uses its own note, "Loot Boxes." My program only caught Apple's note by luck, because "loot boxes" happened to be in my list of words that suggest a loot box. I've proposed a rule change that treats Apple's note as a label in its own right. I haven't made it yet, because changing a definition in the codebook is a decision I want to sign off on, not one the program should make quietly.

## The fourth wrong turn: every Belgian page was in English

All 50 Belgian store pages came back in English, none in Dutch or French. That could be a real barrier for Belgian players, or it could be an artefact of how I asked. I only told Apple's service which country I wanted, not which language, so it gave me the store's default. I'll ask for Dutch and French explicitly next time before I claim anything about it.

## What this means so far

At the point of download, every country's rules produced notices that loot boxes *exist*, not information about the *odds*. That fits a well-known argument that disclosure rules often generate more paperwork without better-informed choices. But the store page is only the first stop, so I also crawled the game companies' websites. At first the programs reported odds for 7 of the games. When I opened those pages myself, five were false alarms: a news post, a marketing blog and a chess article that happened to put a percentage next to the word "probability". I tightened the rule so that a page needs at least three percentages near an odds word (five if the word is just "odds"), the way a real odds table lists a rate for each kind of prize. That left 2 of the 93 games with loot boxes that the programs could code: one in Korea and one in Belgium, none in the UK or the US. The new rule was set after seeing the data, so the hand-check of a random sample has to confirm it. What the programs could not check is the inside of the games themselves, where Apple says the odds must appear.

## Next steps

1. **Get rulings on store terms**, then collect Steam and the consoles, or switch them to chart-service data.
2. **Re-run the website crawler on the same day as the charts.** The pilot crawl ran 15 days late because a library update quietly stopped the first crawl. Add the 33 games with no company website on the list.
3. **Ask Apple for each Belgian language**, so the language finding is fair.
4. **Approve or reject the Apple-label rule change**, and log it.
5. **Hand-code a random 20% of games** and report how often the programs agree with me.
6. **Run the full snapshot on one day**, then the full statistics, figures and disclosure score.

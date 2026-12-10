# Metric Definitions

How every number in this project is defined. The coding rules behind each value (what counts as a brand being named or a source being cited) are in the coding rubric in this folder.

## Basic Terms

| Term | Meaning |
| --- | --- |
| **Observation** | One run of one query on one surface. There are 400: 40 queries x (1 Google organic + 3 AI Overview + 3 ChatGPT + 3 Gemini). |
| **Surface** | Where the answer came from: Google organic (GO), Google AI Overview (AIO), ChatGPT (GPT) or Gemini (GEM). |
| **Tracked brand** | One of the 10 focal EDI brands. Acclimate Technologies is a separate benchmark and is left out of every tracked-brand figure. |
| **Named (mention)** | On AI surfaces, an accepted brand name or product name from the brand key appears in the answer text (coding rubric, Rule A). On Google, an organic result is on the brand's own website, or names the brand in its title, snippet or sitelink (Rule E). A brand counts once per observation, however many times it is named. |
| **Not named** | A source chip from a brand's website, with no brand name in the text, does not count ("source only"). A general page on a parent company's website that does not name the tracked product does not count either (Rule A1). |
| **Cited** | A real outside source a reader could look up is credited to the brand. `cited_own`: the brand's own website. `cited_third_party`: another site that talks about the brand (coding rubric, Rule C). On Google organic, the result itself is the citation. |
| **Buyer intent** | One of five question types, 8 queries each: commercial discovery, comparison, problem-solving, integration and ecosystem, implementation and cost. |

## Units and Weighting

* Percent columns in T1, T2, T3, T5, T5a, T12 and T15 are on a 0 to 100 scale, so 40 means 40%.
* Jaccard, MRR and T11 `mean_rate` are on a 0 to 1 scale.
* `all_pct` in T1 and `all_mrr` in T4 pool all 400 observations, so each AI surface weighs three times as much as Google organic. They are not equal-weight averages of the four surfaces.
* Share of voice adds up to 100% before rounding. Displayed values can read 99.9 or 100.1.
* Per intent: 8 Google organic observations and 24 per AI surface (72 for the three AI surfaces together).

## Visibility Metrics

| Metric | Definition | Range | Table |
| --- | --- | --- | --- |
| **Mention rate** | Observations naming the brand ÷ all observations on that surface. Denominators: Google organic 40, each AI surface 120. | 0 to 100% | T1 |
| **Query reach** | Queries where the brand was named in at least one run ÷ 40 queries. Shows how many different questions a brand shows up for, not how often. | 0 to 100% | T2 |
| **Share of voice** | A brand's mentions ÷ all tracked-brand mentions on that surface. Adds up to 100% across the 10 brands, so one brand gains only if another loses. | 0 to 100% | T3 |
| **First brand** | The brand named first in an observation. On Google, the brand with the best organic position; ties go to the brand listed first, and the tie is noted (Rule B1). | count | T4 |
| **Reciprocal rank** | 1 ÷ the brand's position: its organic result position on Google, or its order among tracked brands in an AI answer. Position 1 = 1.0, position 2 = 0.5, position 3 = 0.33. A brand not named scores 0. | 0 to 1 | T10 |
| **MRR (mean reciprocal rank)** | The average reciprocal rank over all observations on a surface, counting 0 where the brand was not named. Higher means named more often and earlier. | 0 to 1 | T4 |
| **Mention rate by intent** | The same as mention rate, within one buyer intent (8 Google organic observations, 24 per AI surface). | 0 to 100% | T12 |
| **Any-brand rate by intent** | AI runs naming at least one tracked brand ÷ all AI runs in that intent (72 per intent: 8 queries x 3 runs x 3 AI surfaces). | 0 to 100% | from T10 |

## Citation Metrics

| Metric | Definition | Table |
| --- | --- | --- |
| **Brand-level citation rate** (any, own, third party) | Observations where a named brand received that type of citation ÷ all observations naming that brand, pooled over all 400. "Any" counts a row if the brand is in either citation column; `both_same_row` counts rows where it is in both. | T5 |
| **Tracked-brand citation rate** | Observations where at least one tracked brand was cited ÷ all observations on that surface (`pct_of_all_answers`). `pct_of_naming` gives the same count ÷ observations naming at least one tracked brand. | T5a |
| **Citation rate by intent** | Within one intent and surface: observations where the brand was cited ÷ observations naming the brand. Blank where the brand was never named. | T12 |
| **General source citation rate** | AI answers with recorded source evidence ÷ all AI answers on that surface or intent. Recorded source evidence means a transcribed source chip, an existing coded tracked-brand citation, or a visible text credit reading "Source:". Credits shown only inside an image are excluded. This measures recorded source evidence, not everything the interface displayed. Google organic is left out, because every organic result is itself a citation. | T15 |

* `cited_own` and `cited_third_party` can both hold the same brand in one observation, so the two columns are never added together.
* T15 is wider than T5a: it counts any outside source, not only sources credited to a tracked brand. It is not a measure of a brand's own website being cited.

## Comparison Metrics

| Metric | Definition | Range | Table |
| --- | --- | --- | --- |
| **Jaccard overlap (Google vs AI)** | For one query: brands named by both Google and the AI surface ÷ brands named by either. The AI surface's 3 runs are combined first (any brand named in any run). Averaged across defined queries. | 0 = no shared brands, 1 = identical sets | T6, T7 |
| **Run-to-run consistency** | For one query on one AI surface: the Jaccard overlap for each pair of runs (3 pairs), averaged over the defined pairs. Those query averages are then averaged equally across defined queries. Shows how much an AI surface's answer changes when the same question is asked again. | 0 to 1 | T8, T9 |
| **Spearman rank correlation** | Whether two surfaces rank the 10 brands in the same order overall, by mention rate or by MRR. Ties use average ranks. With only 10 brands, it is descriptive. | -1 to 1 | T14 |
| **Run spread** | The lowest run, highest run and average for each brand on each AI surface, so a single average does not hide how much results move. | | T11 |
| **Pooling sensitivity** | The Google vs AI overlap recomputed five ways (union of the 3 runs, intersection, and each run alone) to show how much the combining choice matters. | | T13 |

**Undefined values.** When both sets being compared are empty (no tracked brand on either side), overlap is 0 ÷ 0. It is marked undefined and left out of the average, never scored as 0. A 0 means complete disagreement; two empty sets mean both surfaces agreed that no tracked brand appeared. Defined queries for Google vs AI overlap: 35 of 40 for AI Overview, 35 for ChatGPT, 37 for Gemini.

## Reliability

| Metric | Definition |
| --- | --- |
| **Cohen's kappa** | Agreement between my original coding and a blind re-code of 30 AI answers, adjusted for agreement expected by chance. 1.00 is perfect agreement. Each answer gives 10 decisions, one per tracked brand, so 300 decisions per rule. Result: 1.00 for brand named (300 of 300) and 0.94 for tracked-brand citation (296 of 300). It does not test the general source citation rate (T15). One coder only, so this shows self-consistency, not agreement between two people. |

## Website Crawl Metrics

| Metric | Definition | Table |
| --- | --- | --- |
| **Labeled page share** | For one brand and one buyer intent: the brand's crawled pages labeled with that intent ÷ all its analysed pages, including pages with no label. A page can carry more than one label, so shares across intents need not add up to 100%. Labels come from keywords in the page URL, title and main heading, plus two content rules. | crawl C1, C2 |
| **Crawl correlation** | Spearman rank correlation between labeled page share and mention rate across 40 brand-intent pairs (8 comparable brands x 5 intents). | crawl C3 |

See [`crawl/README.md`](../crawl/README.md) for how pages were labeled and checked.

## Table Notes

**T6.** 13 overlap cells are undefined (both sets empty). T6 writes them as the word `undefined`; T6b leaves them empty for Tableau. Averages: 0.385 over 35 queries (AI Overview), 0.258 over 35 (ChatGPT), 0.263 over 37 (Gemini).

**T8 and T9.**

* A pair of runs where both are empty is left out, not scored as 0. 14 query-surface groups lose one pair this way (8 AIO, 3 GPT, 3 GEM).
* Where all three runs are empty, consistency is undefined and the cell is blank: 44 groups (13 AIO, 19 GPT, 12 GEM). Defined queries in T9: 27 AIO, 21 GPT, 28 GEM.
* `common_set_ratio` is the brands in all three runs ÷ the brands in any run, shown alongside but not the main measure.
* "Brands in one run only" is given against two denominators: all brand-run appearances (`pct_of_appearances`) and the distinct query-brand pairs that appeared at least once (`pct_of_pairs`).
* Sensitivity: pooling every pair, instead of averaging per query first, gives AIO 0.6201, GPT 0.6753 and GEM 0.5099. The surface order is unchanged.

**T11.** `run1_of_40`, `run2_of_40` and `run3_of_40` count how many of the 40 queries named the brand in that run. `low`, `high` and `mean` come from those three counts, and `mean_rate` is the mean ÷ 40.

**T15 and T16.**

* Cases counted through a coded tracked-brand citation: R002 to R004 and R012 (AI Overview).
* Cases counted through a visible "Source:" text line: R118 and R120 (Gemini).
* Excluded: credits only inside a picture (R338, R339) and image source cards in a run whose note records that no sources were shown (R015).
* Counting all excluded rows would give ChatGPT 36.7%, Gemini 60.8% and all AI 65.8%, instead of 35.8%, 59.2% and 65.0%.
* T16 is a derived log with one row for each of the 360 AI answers, showing how each T15 decision was reached.

## Cautions

* These are visibility measures. They do not show market share, buyer preference or business performance.
* The 40 queries were chosen with written rules, not sampled at random, so results may not apply to other questions.
* With 10 brands and 8 queries per intent, differences are described, not tested for statistical significance.
* The website crawl ran on 8 December 2026, after the answers were collected. Associations, including the crawl results, do not show cause.

Table numbers refer to files in [`data/tables/`](../data/tables/) (T tables) and [`crawl/tables/`](../crawl/tables/) (C tables).

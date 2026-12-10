# Dashboard

**Live dashboard:** [GEO Visibility Scorecard on Tableau Public](https://public.tableau.com/app/profile/md.mamun.hossain7737/viz/B2BEDIBrandVisibility-GoogleSearchvs_AIAnswers/GEOVisibilityScorecard)

![GEO Visibility Scorecard](GEO_Visibility_Scorecard.png)

## What It Answers

Do the brands that win on Google also win in AI answers? The dashboard compares 10 tracked EDI brands across four surfaces: Google organic, Google AI Overview, ChatGPT and Gemini.

## What It Shows

1. **Brand visibility by surface:** mention rate for each brand on each surface.
2. **Share of voice by surface:** each brand's share of all tracked-brand mentions on that surface.
3. **AI mention rate by buyer intent:** how AI visibility changes across the five buyer intents, with the three AI surfaces combined.
4. **Google vs AI overlap:** for each AI surface, the average per-query similarity between Google's tracked-brand set and the brands named across that AI surface's three runs (Jaccard overlap).

Use **Select Buyer Intent** to filter views 1 and 2. View 3 always shows all five intents, and view 4 always uses all 40 queries. Select All to reset.

## How to Read It

* **Mention rate** is the percentage of observations that name a brand. With All selected, the denominators are 40 for Google organic (1 run per query) and 120 for each AI surface (3 runs per query). With one intent selected, they are 8 for Google organic and 24 for each AI surface. View 3 combines the three AI surfaces, so each intent has 72 observations.
* **Share of voice** is a brand's mentions divided by all tracked-brand mentions on the same surface and intent selection. It is not a percentage of observations.
* **Overlap** runs from 0 (no shared brands) to 1 (identical brand sets). The bars show averages over defined queries: 0.385 for AI Overview (35 of 40 queries), 0.258 for ChatGPT (35 of 40) and 0.263 for Gemini (37 of 40). Queries where both Google and the AI surface named no tracked brand are undefined and left out, not scored as 0.
* Acclimate Technologies is a separate benchmark and is not part of the 10 tracked brands. It was not named in any of the 400 observations.
* The dashboard uses the main 400 observations collected 9 October to 4 November 2026. The November Google recapture is not included.

Full definitions are in [`docs/metric_definitions.md`](../docs/metric_definitions.md).

## Data Behind It

| File | What it holds |
| --- | --- |
| [`data/tables/T10_long_for_tableau.csv`](../data/tables/T10_long_for_tableau.csv) | One row per observation per tracked brand (400 x 10 = 4,000 rows). Used for the mention rate, share of voice and intent views. |
| [`data/tables/T6b_tableau_ready.csv`](../data/tables/T6b_tableau_ready.csv) | One row per query (40 rows) with the Google vs AI overlap scores. Used for the overlap view. |

Two notes if you rebuild it in Tableau:

* T10 has 10 rows per observation, one per brand. To count observations, use `COUNTD(run_id)`; `COUNT` or Number of Records counts brand rows instead. Mention rate is `AVG(appeared)` for a brand, or `SUM(appeared) / COUNTD(run_id)`.
* In T6b, keep blank overlap cells as nulls. Do not replace them with 0.

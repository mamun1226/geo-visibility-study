# Do the Same B2B Technology Brands Win in Google Search and AI-Generated Answers?

A Generative Engine Optimization (GEO) Visibility Study of EDI and ERP Integration Brands

**Md Mamun Hossain** | MKT 7970 - Marketing Analytics Capstone | MS in Marketing Analytics and Insights | Wright State University | December 2026

**Live dashboard:** [GEO Visibility Scorecard on Tableau Public](https://public.tableau.com/app/profile/md.mamun.hossain7737/viz/B2BEDIBrandVisibility-GoogleSearchvs_AIAnswers/GEOVisibilityScorecard) | **One-page summary:** [case-study.pdf](case-study.pdf)

\---

## The Question

B2B buyers now ask AI tools such as ChatGPT, Gemini and Google AI Overview for help, not just Google search. Traditional rank tracking shows where a brand appears in Google results, but not whether AI tools name the brand in their answers.

This project asks one question: **do the brands that win on Google also win in AI answers?**

**Main finding:** Google visibility alone is not enough to assess AI visibility. Brand leaders and the brands named in individual answers differ across surfaces.

It is written for SEO and content leads at mid-size B2B technology firms, using the market for EDI (Electronic Data Interchange) software that connects with ERP (Enterprise Resource Planning) systems as the test case.

## What I Did

* **Queries:** 40 buyer questions, 8 in each of 5 buyer intents (commercial discovery, comparison, problem-solving, integration and ecosystem, implementation and cost), screened from 307 candidates with written rules.
* **Surfaces:** Google organic (1 run per query), plus Google AI Overview, ChatGPT and Gemini (3 runs per query each) = **400 observations**, collected 9 October to 4 November 2026. Google organic was recaptured on 18 to 20 November for a separate stability check; those 40 observations are not part of the main 400-observation analysis or the dashboard.
* **Brands:** 10 tracked EDI brands, plus Acclimate Technologies as a separate benchmark.
* **Coding:** every observation coded with written rules for brand named, order and source cited. I re-coded 30 saved AI answers without seeing my original coding, to check my own consistency: kappa 1.00 for brand naming (300 of 300 decisions) and 0.94 for tracked-brand source citation (296 of 300).
* **Website crawl:** 11 vendor websites crawled with Screaming Frog (8 December 2026) to compare website content coverage with visibility.
* **Outputs:** an interactive Tableau dashboard and a GEO playbook with three testable recommendations.

## Key Findings

Mention rate is the percentage of observations naming a brand (40 Google organic observations and 120 per AI surface).

1. **The leading brand changes by surface.** TrueCommerce leads Google at 60.0% but drops to 29.2% on AI Overview, where Cleo leads (38.3%). SPS Commerce leads ChatGPT (43.3%) and Gemini (50.8%).
2. **Google and AI rank brands similarly overall, but often name different brands per question.** Overall brand rankings are related (Spearman 0.70 to 0.77), but average brand overlap with Google is low: 0.385 for AI Overview, 0.258 for ChatGPT and 0.263 for Gemini. The overlap score (Jaccard) runs from 0, no shared brands, to 1, identical brand sets. AI brand lists combine three runs per query, and queries where both lists were empty are excluded (35/40, 35/40 and 37/40 queries defined, respectively).
3. **AI names brands less often on comparison questions.** 87.5% of AI runs on commercial discovery questions named at least one tracked brand, against 22.2% on comparison questions (72 AI runs per intent). These comparison questions compare technologies, such as EDI vs API.
4. **AI answers change between runs.** Asking the same question again gives somewhat different brands (average run-to-run overlap 0.49 to 0.64), so one check is not enough.
5. **Labeled website content coverage is associated with visibility, but not proven to cause it.** Across 40 brand-intent pairs from eight comparable brands, labeled page share was positively associated with mention rate (Spearman 0.553 for AI and 0.463 for Google). For integration alone, I found no rank association (0.000, eight brands). These patterns do not establish cause.
6. **Acclimate Technologies was not named in any of the 400 observations in this audit.**

## Recommendations

From the [GEO playbook](playbook/) for Acclimate Technologies:

1. **Measure AI visibility every month:** 10 fixed queries x 3 AI surfaces x 3 runs = 90 planned runs a month.
2. **Publish one ERP integration page chosen by product fit,** answering two integration questions. Primary KPI: Acclimate named.
3. **Publish two neutral technology explainers** (EDI vs API, EDI vs ERP). Primary KPI: Acclimate's own website cited.

Each proposed pilot uses a fresh pre-publication baseline and two checks near days 60 and 90. The target is at least 2 of 18 eligible runs meeting the primary KPI in each check, with improvement required if the fresh baseline already reaches the target. Missing runs are recollected the same way, or evaluation is deferred. The team then decides to keep, revise, pause or wait. These are proposed targets, not achieved results.

## Repository Contents

|Folder or file|What it contains|
|-|-|
|`README.md`|This overview|
|[`case-study.pdf`](case-study.pdf)|One-page project summary|
|[`dashboard/`](dashboard/)|Dashboard link and screenshot|
|[`playbook/`](playbook/)|GEO playbook (public version)|
|[`docs/`](docs/)|Query set and screening log, collection protocol, coding rubric, metric definitions|
|[`data/`](data/)|Coded dataset (answer text excluded) and analysis tables|
|[`crawl/`](crawl/)|Website crawl tables, limitations and Python scripts|

## How to Reproduce the Results

* **Visibility results:** the main results are documented in the T-series analysis tables in `data/`. Step-by-step rebuild instructions are in `data/README.md`.
* **Crawl results:** documented separately in `crawl/`. `crawl/README.md` explains how to rebuild every crawl table from the Screaming Frog exports.
* **Supporting evidence:** query screening, coding rules, the reliability check and the Acclimate benchmark are documented in `docs/`.
* **Pilot targets** are proposed decision thresholds, not measured results.
* **Full answer text** is not included in this public repository.

## Limitations

* 40 hand-picked queries from one time period. Results may not apply to other queries, brands or time periods, and AI tools change over time.
* One coder, checked with a blind re-code of 30 AI answers. This shows consistency, not agreement between two people.
* The crawl used page URLs, titles and headings to label content, and ran after the answers were collected. Its results are patterns, not causes. Cleo's crawl was partial, IBM and OpenText were left out of the eight-brand comparison because only their product pages were crawled, and Acclimate is a separate benchmark.
* The study describes what happened. It cannot explain why a brand was named.

## How I Used AI

* **Claude:** helped write analysis scripts, build tables and draft documents.
* **ChatGPT:** used for AI-assisted audits and feedback on my work, and a first pass of the crawl spot check, which I checked and finalized by hand.
* **ChatGPT, Gemini and Google AI Overview** were also the AI surfaces being measured.

AI-assisted checking is not independent human validation. I checked all results and made every research decision, and I can explain every part of this project in my own words.

## About

Acclimate Technologies is my former internship employer. This study used only public data, plus company-reported information summarized in general terms in the public playbook.

**Contact:** [LinkedIn](https://www.linkedin.com/in/mamun71)

## Copyright and Use

© 2026 Md Mamun Hossain. All rights reserved for my original work in this repository: the data coding, analysis, documents, dashboard and code.

You are welcome to view this repository and run the scripts to evaluate the work. To reuse, copy or adapt any of it elsewhere, please contact me for permission. Third-party material, such as brand names and public web page titles, remains subject to its owners' rights.


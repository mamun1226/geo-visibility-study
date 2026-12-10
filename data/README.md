# Data

This folder holds the public coded dataset and every analysis table built from it.

## Files

| File | What it is |
| --- | --- |
| `geo_collection_public.csv` | The 400 coded observations, one row per observation. The `answer_text` column is removed; everything else is as coded. |
| `brand_key.csv` | The 10 tracked brands and the Acclimate benchmark, with accepted names, product names, legacy names and own domains. |
| `tables/` | Analysis tables T1 to T16, plus T6b, as CSV files. |

## How to rebuild the tables

You need Python 3 (tested with Python 3.13). The main scripts use only Python's standard library, so nothing else needs installing.

From the repository's top folder, run:

```
python3 scripts/build_tables.py data/geo_collection_public.csv rebuilt/
python3 scripts/extra_tables.py data/geo_collection_public.csv rebuilt/
python3 scripts/tableau_extras.py rebuilt/
```

This writes T1 to T14 and T6b into a new `rebuilt/` folder. Each file should be identical to the matching file in `data/tables/`. This was tested: all 16 rebuilt files matched byte for byte.

| Script | Builds |
| --- | --- |
| `build_tables.py` | T1 to T11 |
| `extra_tables.py` | T12 to T14 |
| `tableau_extras.py` | T6b, and the `reciprocal_rank` column in T10 (run it after `build_tables.py`) |
| `source_citation_t15.py` | T15 and T16. **Needs the private workbook** (see below). |

### What cannot be fully rebuilt from public files

**T16** (the evidence log for the general source-citation rate) is built from `answer_text`, which is not published, so it cannot be regenerated without the private frozen workbook. `scripts/source_citation_t15.py` shows exactly how it was calculated; running it requires that workbook (with openpyxl installed).

**T15** (the general source-citation rate) can be checked from public files: adding up the published T16 log by surface and intent reproduces every count in T15.

Rebuilding the tables reproduces the calculations from my coding. It does not let anyone re-code the original answers, because the answer text is not included.

## Data dictionary: geo_collection_public.csv

| Column | Meaning | Values |
| --- | --- | --- |
| `run_id` | Unique ID for each observation | R001 to R400. Each query has 10 rows, in the order GO, AIO x3, GPT x3, GEM x3: Q01 is R001 to R010, Q02 is R011 to R020, and so on up to Q40, R391 to R400 |
| `query_id` | ID of the buyer question | Q01 to Q40 |
| `query` | The exact query text, as typed | 40 fixed queries |
| `intent` | Buyer intent group of the query | Commercial discovery, Comparison, Problem-solving, Integration and ecosystem, Implementation and cost (80 rows each) |
| `surface` | Where the result came from | GO = Google organic (40), AIO = Google AI Overview (120), GPT = ChatGPT (120), GEM = Gemini (120) |
| `run_no` | Run number for that query and surface | 1 for GO; 1, 2 or 3 for AI surfaces |
| `date` | Collection date | 2026-10-09 to 2026-11-04 |
| `model_version` | Model as shown in the interface | N/A (GO), not shown (AIO), GPT-6 / Instant (GPT), 3.8 Flash / All-round help (GEM) |
| `aio_present` | Did an AI Overview appear? | Yes on all 120 AIO rows; empty on other surfaces by design |
| `brands_appeared` | Tracked brands that appeared, comma separated, in order of first appearance. On GO, a brand appears when an organic result is on its own website or names it in the title, snippet or sitelink (Rule E). On AI surfaces, a brand appears when an accepted name is in the answer text (Rule A) | Brand names from `brand_key.csv`, or empty when none appeared |
| `first_brand` | The tracked brand named first | One brand name, or empty |
| `cited_own` | Brands cited with a link to their own website | Brand names, comma separated |
| `cited_third_party` | Brands named through a source on someone else's website | Brand names, comma separated. A brand can appear in both citation columns |
| `notes` | My coding notes | GO positions (`pos: Brand:N`), non-focal brands, and explanations of coding decisions |
| `cut_off` | Did the AI answer stop mid-sentence or mid-list? | No on all 360 AI rows; empty on GO rows by design |
| `answer_text` | The full answer as copied | **Not included** in the public dataset |

Empty means the question does not apply to that row type, or that nothing was found. Coding rules are in `docs/`.

## Analysis tables

| Table | What it shows |
| --- | --- |
| T1 | Mention rate: % of observations naming each brand, by surface |
| T2 | Query reach: how many of the 40 queries named each brand at least once |
| T3 | Share of voice: each brand's share of all brand mentions, by surface |
| T4 | First-named brand counts and mean reciprocal rank (MRR) |
| T5 | Brand-level citation rates (own site and third party), counted only over observations where the brand appeared |
| T5a | Observation-level tracked-brand citation rate: % of observations where at least one tracked brand was cited |
| T6 | Google vs AI brand overlap (Jaccard) for each query |
| T6b | T6 with "undefined" cells left empty, for Tableau |
| T7 | Summary of Google vs AI overlap, overall and by intent |
| T8 | Run-to-run consistency for each query and AI surface |
| T9 | Summary of run-to-run consistency |
| T10 | Long format (one row per observation per brand), used by the Tableau dashboard |
| T11 | Spread across the three AI runs (lowest, highest, average) |
| T12 | Mention rate by brand, intent and surface |
| T13 | Sensitivity check: how pooling the three AI runs affects overlap |
| T14 | Rank correlation (Spearman) of brand rankings between surfaces |
| T15 | General source-citation rate of AI answers, including sources not credited to a tracked brand |
| T16 | Per-answer evidence log for T15 |

The Google organic recapture of 18 to 20 November is a separate stability check and is not part of this dataset or these tables.

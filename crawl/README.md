# Website crawl

An exploratory check of whether website content coverage is associated with brand visibility. The crawl is supporting evidence, not a main result.

## What was crawled

- **Tool:** Screaming Frog SEO Spider 25.2, free edition. All sites were crawled with the same default settings of the free edition, including its 500 URL limit that also counts images, scripts and style files.
- **When:** 8 December 2026, 34 to 60 days after the answers were collected (9 October to 4 November 2026).
- **Sites:** 11 sites: 8 comparable tracked brands, IBM Sterling and OpenText (crawled only from their product pages, so reported separately), and Acclimate Technologies as a benchmark.
- **Cleo's crawl was partial,** reaching 244 URLs of its 500-URL limit.

## How pages were labeled

Each page was labeled with the buyer intents it likely covers, using keywords in its URL, title and main heading, plus two content rules (one-retailer directory pages count as integration, and numbered EDI document reference pages are kept outside the five intents). Labels show likely content coverage, not true buyer intent, and a page with no label may still cover a topic.

A spot check of 180 labeled pages (20 per brand, random seed 20261208) was AI-assisted: ChatGPT made a first pass, and I checked and finalized every decision by hand. 153 of 180 pages had full label-set agreement (85.0%). This is a single-reviewer check, not an inter-coder reliability test.

## Files

| Folder or file | What it is |
| --- | --- |
| `exports/` | The 11 Screaming Frog exports (public page URLs, titles, headings and similar metadata), renamed to short names |
| `inputs/C6_reviewed_AI_assisted_20261208.csv` | The final spot-check decisions |
| `tables/` | Every crawl table as CSV (C1 to C8, M, R, R2) and `limitations.md` |
| `scripts/build_crawl.py` | Builds every table from the exports |
| `scripts/pack_crawl.py` | Optional: packs the tables into one Excel workbook |

## How to rebuild

You need Python 3 (tested with 3.13). `build_crawl.py` uses only the standard library.

From the repository's top folder:

```
python3 crawl/scripts/build_crawl.py crawl/exports data/tables/T10_long_for_tableau.csv rebuilt_crawl crawl/inputs/C6_reviewed_AI_assisted_20261208.csv
```

This command writes every table into `rebuilt_crawl/`. This was tested: all 15 files matched `tables/` byte for byte. The script stops with an error if the regenerated spot-check sample differs from the 180 pages that were reviewed. Mention rates come from T10 in `data/tables/`. The `M_method.csv` table lists each export's original file name and SHA-256 fingerprint.

Optional: `python3 crawl/scripts/pack_crawl.py rebuilt_crawl crawl_tables.xlsx` packs the rebuilt tables into one Excel workbook (needs openpyxl).

## Key results

- Across 40 brand-intent pairs from the 8 comparable brands, labeled page share was positively associated with mention rate: Spearman 0.553 for AI and 0.463 for Google (table C3).
- For integration alone, there was no rank association with AI mention rate (Spearman 0.000, 8 brands), and almost none with Google mention rate (0.036).
- Acclimate: 8 of 32 retained pages (25.0%) were labeled integration, against a 44.1% median for the 8 comparable brands (table C4).

These are exploratory associations, not causes.

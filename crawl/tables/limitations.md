# Website Crawl Limitations

## Tool and coverage

Crawls used Screaming Frog SEO Spider 25.2, free edition, and every site was crawled with the same default settings. Each crawl was limited to 500 URLs, and that limit counts images, scripts and style files as well as pages. Apart from IBM Sterling and OpenText, every page discovered sat within two clicks of the start page. The HTML exports do not record how many URLs each crawl fetched in total, so they cannot show whether a crawl reached the limit. Page counts are therefore a bounded sample of each site, not a measure of site size or a full content inventory, and coverage is reported as a share of pages analysed rather than as a count.

## Timing

The crawls ran on 8 December 2026, between 34 and 60 days after the AI and Google answers were collected (9 October to 4 November 2026). Sites may have changed in between, so the crawl is a later snapshot, not a record of the sites as they were when the answers were collected.

## Cleaning

Only pages returning status 200, marked indexable, served as HTML and in English were analysed. Non-English pages were identified from the page language tag or a language folder in the URL; this removed 47 pages for SPS Commerce, 83 for TrueCommerce, 20 for Boomi, 12 for SEEBURGER and 10 for OpenText. 141 retained pages, nearly all of them at SPS Commerce, carried no language tag and no language folder; they are presumed English rather than confirmed. No URL appeared twice. Different URLs with duplicate content were kept, since the unit of analysis is the URL.

## Labelling

Each page was given any of the five buyer intents whose keyword list, from the crawl plan, appears as whole words in its URL path, title or main heading, after punctuation is turned into spaces and with singular and plural forms treated alike. This measures rule- and keyword-indicated coverage, not true buyer intent. A share of zero means no page signals that intent in its URL, title or heading, not that the site has no relevant content. Matching produces false positives, for example a careers page labelled Commercial discovery because a job title contains product, and false negatives, for example a case study describing a solved problem that matches no Problem-solving keyword. A page can carry several labels, so a brand's five shares can sum to more than 100%. Every share uses all analysed pages as its denominator, including reference and unclassified pages.

## Content rules

Two rules, decided on 8 December 2026 before the spot check and applied to every brand, take precedence over the keywords. Rule 1: a page devoted to one named retailer or trading partner counts as Integration and ecosystem; pages listing many retailers are left to the keywords. Rule 2: a page in a transaction-set reference series explaining one numbered EDI document, such as EDI 850, is labelled EDI reference, stays in the page count, and is kept outside the five intents; index pages and pages on other standards, such as shipping labels, are left to the keywords. Both rules correct cases where the same type of page had received different labels depending only on its wording. They changed results for three brands only. SPS Commerce has 29 EDI reference pages, 18.8% of its pages, which keyword matching had mostly labelled Problem-solving because their titles used words such as guide; its Problem-solving share falls from 21.4% to 5.8% as a result. The C8 tab shows every brand's shares with and without the rules, and the R2 tab lists the pages the rules deliberately left to the keywords.

## Spot check, AI-assisted

Twenty labelled pages per brand were drawn at random (seed 20261208) from pages carrying at least one label, for eight focal brands and Acclimate, 180 in all. The review was AI-assisted: ChatGPT gave a first-pass decision on all 180, and Mamun Hossain checked every decision and finalised each one by hand, confirming the full label set or recording the correct one. 153 of 180 (85.0%) were confirmed and 27 needed a correction: 39 of 39 pages labelled by the content rules (100.0%) and 114 of 141 labelled by keywords (80.9%). The label most often wrongly applied was Commercial discovery (removed 8 times). Labels the keywords missed were mostly Commercial discovery on homepages, Comparison on guides to choosing a provider, and Problem-solving or Implementation and cost on case studies. Unclassified pages were not sampled, so pages the keywords missed entirely are not measured. This is a single-reviewer check with AI assistance, not an inter-coder reliability test. The results tables keep the rule-based labels; the corrections were not applied to the sampled pages alone, because that would mix two labelling methods.

## Cleo

Cleo's crawl reached 244 URLs of its 500-URL limit when the site stopped responding, on two different networks, as recorded during the crawl session. That is progress toward the URL limit, not a share of the site. Its results come from 103 analysed pages and should be read as a smaller sample than the other brands.

## IBM Sterling and OpenText

Both sell EDI as one product line on a large corporate website. Crawled from their EDI product pages, 11.0% of IBM's 154 analysed pages and 9.1% of OpenText's 308 contained EDI, B2B or adjacent-topic terms (edi, b2b, sterling, trading grid, supply chain, managed file transfer, mft, einvoicing, e invoicing, order to cash, trading partner, trading partners, file gateway, business network, supply chain orchestration) in the URL, title or main heading. Some of those are adjacent products, such as order management, rather than EDI itself, and the remaining pages matched none of these terms. Because their crawls reflect a wider product portfolio, both are reported separately and not compared with the other brands. An earlier crawl restricted to the product folder returned only the entry page for both.

## eZCom

440 of eZCom's 445 analysed pages are individual retailer pages, which under content rule 1 count as Integration and ecosystem. Its results describe that retailer directory more than the rest of the site.

## 1 EDI Source

175 of 1 EDI Source's 288 analysed pages, 60.8%, are EDI reference pages explaining individual transaction sets, reported as their own category. After that, 14.6% of its pages carry no label.

## Acclimate Technologies

Acclimate was crawled as a contextual benchmark and is not ranked. The crawl discovered 32 eligible pages, so a single page moves any of its shares by about 3.1 percentage points. Its zero mention rate comes from a search of every field of the 400 frozen answers, not from the focal-brand table T10, which does not include Acclimate. In the spot check, 3 of its case studies were judged to address problem-solving although none of the rule keywords matched their URL, title or heading, so its zero Problem-solving share comes from the keyword rules rather than an absence of that content.

## Comparison scope

Cross-brand comparisons use the eight focal brands with comparable crawls. IBM Sterling and OpenText are excluded, Cleo is a partial crawl, and eZCom's retailer directory dominates its Integration share, so the eight-brand median and the mean of the four AI leaders (SPS Commerce, TrueCommerce, Cleo, Orderful) are better reference points than the eight-brand mean.

## Association, not cause

Across all 40 brand and intent pairs, a brand's rule- and keyword-indicated page share on an intent is positively associated with its AI mention rate on that intent (Spearman 0.55, eight brands). This may partly reflect differences between intents rather than between brands: for nearly every brand, both page share and AI mention rate are high on discovery and low on comparison. The comparisons here do not measure how much of the association comes from intent and how much from brand. Within any single intent, across only eight brands, the correlation ranges from 0.00 to 0.85 and is not consistent. The pooled association remains positive without the content rules (0.65) and without eZCom and 1 EDI Source (0.59), but its size depends on the rules and on which brands are included. The 40 pairs are not independent, since each brand contributes five, and site content cannot be separated from brand size, market position or domain authority. The results are descriptive and do not show that site content explains, drives or causes AI visibility.

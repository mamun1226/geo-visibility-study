import csv, os, openpyxl, sys
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter as L
SRC=sys.argv[1]; DST=sys.argv[2]
NAVY="1F3864"; HDR=Font(bold=True,color="FFFFFF",size=10); HF=PatternFill("solid",fgColor=NAVY)
YEL=PatternFill("solid",fgColor="FFF2CC"); TITLE=Font(bold=True,size=14,color=NAVY); SUB=Font(bold=True,size=11,color=NAVY)
BODY=Font(size=10.5); THIN=Border(*[Side(style='thin',color='D9D9D9')]*4); W=Alignment(wrap_text=True,vertical='top')
def text_sheet(wb,name,title,blocks,width=120):
    s=wb.create_sheet(name); s.sheet_view.showGridLines=False; s.column_dimensions['A'].width=width
    s['A1']=title; s['A1'].font=TITLE; r=3
    for head,paras in blocks:
        if head: s.cell(row=r,column=1,value=head).font=SUB; r+=1
        for p in paras:
            c=s.cell(row=r,column=1,value=p); c.font=BODY; c.alignment=W
            s.row_dimensions[r].height=max(16,15*(len(p)//(width-5)+1)); r+=1
        r+=1
    return s
def table_sheet(wb,name,fn,yellow=()):
    rows=list(csv.reader(open(os.path.join(SRC,fn))))
    s=wb.create_sheet(name[:31]); s.sheet_view.showGridLines=False; head=rows[0]
    for i,h in enumerate(head,1):
        c=s.cell(row=1,column=i,value=h); c.font=HDR; c.fill=HF; c.alignment=W
    s.row_dimensions[1].height=42; s.freeze_panes='B2'
    for j,row in enumerate(rows[1:],2):
        for i,v in enumerate(row,1):
            try: v=int(v)
            except ValueError:
                try: v=float(v)
                except ValueError: pass
            c=s.cell(row=j,column=i,value=v); c.border=THIN; c.alignment=Alignment(vertical='top',wrap_text=isinstance(v,str) and len(v)>40)
            if head[i-1] in yellow: c.fill=YEL
            if isinstance(v,float): c.number_format='0.0' if 'pct' in head[i-1] else '0.000'
    for i,h in enumerate(head,1):
        longest=max([len(str(h))]+[len(str(r[i-1])) for r in rows[1:300]])
        s.column_dimensions[L(i)].width=min(max(10,longest+2),55)
    return s
wb=openpyxl.Workbook(); wb.remove(wb.active)
text_sheet(wb,'README','Site-signal analysis: crawl of focal brand websites',[
 (None,['MKT 7970 Marketing Analytics Capstone. Md Mamun Hossain. Built 8 December 2026 from 11 Screaming Frog exports, revised the same day after two AI-assisted audits, and finalised after the AI-assisted spot check. Final version. The frozen 400-row collection workbook is not changed by anything here.',
        'Question: do brands get more AI visibility on the buyer intents their website signals most? This is exploratory and descriptive, a supporting analysis for the GEO playbook rather than a main result. It cannot show causes.',
        'What the labels measure: rule- and keyword-indicated page coverage. A label means either that the page URL, title or main heading contains one of the crawl plan keywords for that intent, or that one of the two documented content rules applies. It is a reproducible proxy, not a judgement of what the page is really about.']),
 ('Tabs',['Method: crawl settings, and per brand the uploaded file name, checksum, start URL, mode, timestamps, rows exported, rows removed and why, pages analysed, and pages without a language tag.',
  'C1 Brand summary: one row per brand with a status column. Pages analysed, word counts, H1 and title coverage, pages and keyword-indicated share of pages for each intent, EDI reference pages, unclassified pages, and AI and Google mention rates from the frozen data.',
  'C2 Brand x intent: keyword-indicated share of each brand\'s pages for each intent, beside that brand\'s mention rate on queries of that intent. AI pools the three AI surfaces, 72 answers per brand per intent; Google organic is 8 answers per intent.',
  'C3 Correlation: Spearman rank correlations between page share and mention rate, primary and sensitivity versions. Descriptive only.',
  'C4 Acclimate gap: Acclimate\'s shares against the eight-brand median, the four AI leaders and the eight-brand range, with the Acclimate pages listed.',
  'C5 IBM OpenText and C5b: reported separately. Pages containing EDI, B2B or adjacent-topic terms, and the matched pages for checking.',
  'C6 Spot check: 20 labelled pages per brand, reviewed on 8 December 2026 with AI assistance: ChatGPT gave a first-pass decision and Mamun checked and finalised every one by hand. The yellow columns hold the final decisions: Y confirms the full label set, N records the correct one.',
  'C6s Spot-check summary: agreement by brand and by how the label was assigned, and which labels the reviewer added or removed.',
  'C6b Optional unclassified check: up to 5 unlabelled pages per brand, 43 in all because eZCom has only 3 unlabelled pages. Optional, to see whether keywords are missing pages that deserve a label.',
  'C8 Before and after: every brand\'s shares with keywords only and with the two content rules.',
  'Rule amendments: pages labelled by each content rule, per brand. R2 Rule edge cases: pages the rules deliberately leave to the keywords, with the reason.',
  'C7 Page log: every analysed page, its language tag, its labels, whether a content rule or keywords assigned them, and the matched keywords.',
  'Limitations: paste-ready text for the report.']),
 ('Matching rules, exact',['Pages analysed: status 200, indexable, content type HTML, URL not ending in an image, PDF or office file extension, and English. A page is non-English if its language tag does not begin with en, or its URL path begins with a language folder such as /de/ or /fr/. A page with no tag and no language folder is presumed English. Exact duplicate URLs would be removed; there were none.',
  'Keyword labels: the URL path (host name and query string removed), the title and the H1 are joined, lower-cased, and every run of non-alphanumeric characters becomes one space. A keyword or phrase matches only as whole words. Lists are from the Crawl Plan, section 7, with singular and plural forms treated alike. A page can carry several labels, so a brand\'s five shares can sum to more than 100%. A page with none is unclassified. Every share uses all analysed pages as its denominator.',
  'Content rule 1 (overrides keywords): the URL path ends in a page under /retailer-edi/, /find-a-partner/view/, /trading-partners/ or /edi-retailers/, and the title or H1 does not contain the word directory. Such a page, devoted to one named retailer or trading partner, is labelled Integration and ecosystem only.',
  'Content rule 2 (overrides keywords and rule 1): the URL path is inside /edi-document/, /edi-transactions-sets/ or /transaction-sets/, and its last segment begins with edi followed by three digits, such as edi-850. Such a page is labelled EDI reference, kept in the page count, and given none of the five intents.',
  'C5 terms for IBM Sterling and OpenText: edi, b2b, sterling, trading grid, supply chain, managed file transfer, mft, einvoicing, e invoicing, order to cash, trading partner, trading partners, file gateway, business network, supply chain orchestration. Matched as whole words in the same URL path, title and H1 text.',
  'Spot-check sample: 20 pages per brand drawn at random with seed 20261208 from pages carrying at least one label, for eight focal brands and Acclimate. Optional unclassified sample: up to 5 per brand, seed 20261209, 43 in all because eZCom has only 3 unlabelled pages.',
  'All percentages are on a 0 to 100 scale. Acclimate\'s mention rates are 0 because it appears in none of the 400 answers; it is not in T10, so this was confirmed by searching every field of the frozen workbook.'])])
M=list(csv.reader(open(os.path.join(SRC,'M_method.csv'))))
ms=text_sheet(wb,'Method','Crawl method and settings',[
 ('Settings, identical for every crawl',['Tool: Screaming Frog SEO Spider 25.2, free (unlicensed) edition. Its configuration panel is locked, so the same default settings applied to every crawl.',
  'Limit: 500 URLs per crawl, counting images, scripts and style files as well as pages. The HTML exports do not record how many URLs each crawl fetched, so whether a crawl reached the limit cannot be confirmed from them.',
  'Settings seen in the locked configuration panel: images, CSS, JavaScript and SWF crawled and stored; crawl outside start folder on. Other settings at their defaults. JavaScript rendering is a licensed feature and was not available.',
  'Export: Internal tab, filtered to HTML, one CSV per brand. Files were copied under short names for processing; the uploaded_filename column gives each original name and the sha256 checksum identifies the exact file.',
  'Mode: Subdomain for every brand. Eight focal brands and Acclimate started from the homepage. IBM Sterling and OpenText started from their EDI product page.',
  'Dates: every analysed crawl ran on 8 December 2026, local machine time, 34 to 60 days after the answers were collected. Ten file names carry 20261207; the timestamps inside the files are authoritative.']),
 ('Attempts not used in the analysis',['Cleo, 7 December evening: the crawl returned 0 URLs and the site then timed out in the browser. 8 December at the university library: the crawl reached 244 URLs of its 500-URL limit and the site stopped responding, on library wifi and on a mobile hotspot, as recorded on screen during the session. The partial export is used and flagged.',
  'IBM Sterling and OpenText, Subfolder mode, product URL with and without a trailing slash: each returned only its entry page (1 URL). The analysed files are the later Subdomain-mode crawls from the same product URLs.'])],width=140)
r0=ms.max_row+2
for i,h in enumerate(M[0],1):
    c=ms.cell(row=r0,column=i,value=h); c.font=HDR; c.fill=HF; c.alignment=W
for j,row in enumerate(M[1:],r0+1):
    for i,v in enumerate(row,1):
        try: v=int(v)
        except ValueError: pass
        c=ms.cell(row=j,column=i,value=v); c.border=THIN; c.font=Font(size=9.5); c.alignment=Alignment(vertical='top',wrap_text=True)
for i in range(2,len(M[0])+1): ms.column_dimensions[L(i)].width=14
for col,wd in [(3,30),(4,22),(5,34),(19,40)]: ms.column_dimensions[L(col)].width=wd
table_sheet(wb,'C1 Brand summary','C1_brand_summary.csv')
table_sheet(wb,'C2 Brand x intent','C2_brand_by_intent.csv')
table_sheet(wb,'C3 Correlation','C3_correlation.csv')
table_sheet(wb,'C4 Acclimate gap','C4_acclimate_gap.csv')
table_sheet(wb,'C5 IBM OpenText','C5_ibm_opentext_separate.csv')
table_sheet(wb,'C5b IBM OpenText pages','C5b_ibm_opentext_matched_pages.csv')
table_sheet(wb,'C6 Spot check','C6_spot_check.csv',yellow=('agree_Y_or_N','correct_full_label_set_if_N'))
table_sheet(wb,'C6s Spot-check summary','C6s_spot_check_summary.csv')
table_sheet(wb,'C6b Optional unclassified','C6b_optional_unclassified_check.csv',yellow=('should_have_a_label_Y_or_N','which_labels_if_Y'))
table_sheet(wb,'C8 Before and after','C8_before_after.csv')
table_sheet(wb,'Rule amendments','R_rule_amendments.csv')
table_sheet(wb,'R2 Rule edge cases','R2_rule_edge_cases.csv')
table_sheet(wb,'C7 Page log','C7_page_log.csv')
LIM=[]; _head=None
for _l in open(os.path.join(SRC,'limitations.md')).read().split('\n'):
    if _l.startswith('## '): _head=_l[3:]
    elif _l.strip() and _head: LIM.append(_head+'. '+_l); _head=None
text_sheet(wb,'Limitations','Limitations, ready to paste into the report',[(None,LIM)])
wb.save(DST); print('saved',len(wb.sheetnames),'tabs')

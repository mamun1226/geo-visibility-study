# -*- coding: utf-8 -*-
"""Site-signal analysis for the MKT 7970 GEO capstone (v3, after the 8 December AI-assisted audit).
Reads the 11 Screaming Frog exports, cleans them, labels each page with keyword-indicated buyer intents
per Crawl Plan section 7 plus two content rules, joins brand x intent page shares to mention rates from
T10, and writes every table and the limitations file (limitations.md). Never touches the frozen collection workbook.
Usage: python3 -I build_crawl.py <crawl_csv_folder> <T10_long_for_tableau.csv> <output_folder>"""
import csv, re, os, sys, statistics, collections, random, hashlib
C, T10, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
REVIEW = sys.argv[4] if len(sys.argv)>4 else None   # C6 review decisions (AI-assisted, checked and finalised by Mamun), attached by URL

# key, display, group, status, mode, original uploaded filename
BRANDS = [
 ('spscommerce','SPS Commerce','Focal','Export available. No interruption recorded','Subdomain, homepage','spscommerce_crawl_20261207.csv'),
 ('truecommerce','TrueCommerce','Focal','Export available. No interruption recorded','Subdomain, homepage','truecommerce_crawl_20261207.csv'),
 ('cleo','Cleo','Focal','Partial crawl: reached 244 URLs of its 500-URL limit when the site stopped responding, as recorded during the crawl session','Subdomain, homepage','cleo_crawl_20261208.csv'),
 ('orderful','Orderful','Focal','Export available. No interruption recorded','Subdomain, homepage','orderful_crawl_20261207.csv'),
 ('boomi','Boomi','Focal','Export available. No interruption recorded','Subdomain, homepage','boomi_crawl_20261207.csv'),
 ('opentext','OpenText','Separate','Reported separately: EDI is one product line on a large corporate site (see C5)','Subdomain, product page','opentext_crawl_20261207.csv'),
 ('ibm_sterling','IBM Sterling','Separate','Reported separately: EDI is one product line on a large corporate site (see C5)','Subdomain, product page','ibm_sterling_crawl_20261207.csv'),
 ('ezcom','eZCom','Focal','Export available. No interruption recorded','Subdomain, homepage','ezcom_crawl_20261207.csv'),
 ('seeburger','SEEBURGER','Focal','Export available. No interruption recorded','Subdomain, homepage','seeburger_crawl_20261207.csv'),
 ('1edisource','1 EDI Source','Focal','Export available. No interruption recorded','Subdomain, homepage','1edisource_crawl_20261207.csv'),
 ('acclimate','Acclimate Technologies','Benchmark','Benchmark, not ranked. 32 eligible pages discovered','Subdomain, homepage','acclimate_crawl_20261207.csv'),
]
INTENTS = ['Commercial discovery','Comparison','Problem-solving','Integration and ecosystem','Implementation and cost']
KW = {  # Crawl Plan section 7; singular and plural forms treated alike
 'Commercial discovery':['edi software','edi solution','edi solutions','solution','solutions','platform','platforms','product','products','what is edi'],
 'Comparison':['vs','versus','alternative','alternatives','compare','comparison','comparisons','best edi'],
 'Problem-solving':['how to','troubleshoot','error','errors','chargeback','chargebacks','guide','guides','checklist','checklists','faq','faqs','fix','fixes','problem','problems'],
 'Integration and ecosystem':['integration','integrations','connector','connectors','partner','partners','erp','erps','netsuite','quickbooks','sap','business central','shopify','3pl','3pls'],
 'Implementation and cost':['pricing','price','prices','cost','costs','plan','plans','quote','quotes','implementation','implementations','onboarding','setup','roi'],
}
C5_TERMS = ['edi','b2b','sterling','trading grid','supply chain','managed file transfer','mft','einvoicing','e invoicing',
            'order to cash','trading partner','trading partners','file gateway','business network','supply chain orchestration']
# Content rule 1: a page devoted to one named retailer or trading partner. Listing pages are excluded.
DIR_PATH  = re.compile(r'(/retailer-edi/[^/]+|/find-a-partner/view/[^/]+|/trading-partners/[^/]+|/edi-retailers?/[^/]+)/?$', re.I)
DIR_LIST  = re.compile(r'\bdirector(y|ies)\b', re.I)
# Content rule 2: a page in a transaction-set reference series explaining one numbered EDI document.
REF_FOLDER = re.compile(r'/(edi-document|edi-transactions?-sets?|transaction-sets?)/', re.I)
REF_SLUG   = re.compile(r'^edi-\d{3}(-|$)', re.I)
LANGSEG = re.compile(r'^/(de|fr|es|it|nl|ja|jp|ko|kr|zh|cn|pt|pt-br|br|ru|pl|tr|sv|se|da|dk|fi|no|cs|hu|ar|he|de-de|da-dk|fr-fr|fr-ca|es-es|es-mx|it-it|ja-jp|ko-kr|zh-cn|zh-tw|sv-se|nl-nl|pt-pt)(/|$)', re.I)
EXT = re.compile(r'\.(jpe?g|png|gif|svg|webp|pdf|docx?|xlsx?|pptx?|zip|mp4)$', re.I)
SEED = 20261208

def path(a): return (re.sub(r'^https?://[^/]+','',a) or '/').split('?')[0]
def norm(s): return ' '+re.sub(r'[^a-z0-9]+',' ',(s or '').lower()).strip()+' '
def has(text,kws): t=norm(text); return [k for k in kws if ' '+k+' ' in t]
def pct(n,d): return round(100*n/d,1) if d else ''
def last_seg(p): s=[x for x in p.split('/') if x]; return s[-1] if s else ''

def clean(rows):
    out, rm = [], collections.Counter()
    for x in rows:
        p=path(x['Address'])
        if x['Status Code']!='200': rm['non-200 status']+=1; continue
        if x['Indexability']!='Indexable': rm['non-indexable']+=1; continue
        if 'text/html' not in x['Content Type'].lower(): rm['not HTML']+=1; continue
        if EXT.search(p): rm['file URL']+=1; continue
        lang=x.get('Language','')
        if (lang and not lang.lower().startswith('en')) or LANGSEG.search(p): rm['non-English']+=1; continue
        out.append(x)
    seen=set(); ded=[]
    for x in out:
        if x['Address'] in seen: rm['exact duplicate URL']+=1; continue
        seen.add(x['Address']); ded.append(x)
    return ded, rm

def classify(x, rules=True):
    p=path(x['Address']); blob=p+' '+x['Title 1']+' '+x['H1-1']
    labs={it:m for it in INTENTS for m in [has(blob,KW[it])] if m}
    rule, ref = 'keywords', False
    if rules and DIR_PATH.search(p) and not DIR_LIST.search(x['Title 1']+' '+x['H1-1']):
        labs={'Integration and ecosystem':['content rule 1: one named retailer or trading partner']}; rule='rule 1 directory'
    if rules and REF_FOLDER.search(p) and REF_SLUG.search(last_seg(p)):
        labs={}; ref=True; rule='rule 2 EDI reference'
    return labs, rule, ref

t10=list(csv.DictReader(open(T10)))
def rate(brand,intent,ai):
    rs=[r for r in t10 if r['brand']==brand and (intent is None or r['intent']==intent) and ((r['surface']!='GO') if ai else (r['surface']=='GO'))]
    return sum(int(r['appeared']) for r in rs), len(rs)

def spearman(a,b):
    def rk(v):
        s=sorted(range(len(v)),key=lambda i:v[i]); r=[0]*len(v); i=0
        while i<len(s):
            j=i
            while j+1<len(s) and v[s[j+1]]==v[s[i]]: j+=1
            for k in range(i,j+1): r[s[k]]=(i+j)/2+1
            i=j+1
        return r
    ra,rb=rk(a),rk(b); ma,mb=statistics.mean(ra),statistics.mean(rb)
    num=sum((x-ma)*(y-mb) for x,y in zip(ra,rb)); den=(sum((x-ma)**2 for x in ra)*sum((y-mb)**2 for y in rb))**0.5
    return num/den if den else float('nan')

def w(name,head,rows):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        cw=csv.writer(f); cw.writerow(head); cw.writerows(rows)

# ---------- load, clean, label ----------
data={}; method=[]
for key,disp,grp,status,mode,orig in BRANDS:
    fn=os.path.join(C,key+'.csv'); raw=list(csv.DictReader(open(fn,encoding='utf-8-sig')))
    pages,rm=clean(raw)
    for x in pages: x['_lab'],x['_rule'],x['_ref']=classify(x)
    ts=sorted(x['Crawl Timestamp'] for x in raw if x['Crawl Timestamp'])
    start=[x['Address'] for x in raw if x['Crawl Depth']=='0'][0]
    blank=sum(1 for x in pages if not x.get('Language'))
    data[key]=dict(disp=disp,grp=grp,status=status,pages=pages,raw=raw,rm=rm,blank=blank)
    method.append([disp,grp,orig,hashlib.sha256(open(fn,'rb').read()).hexdigest(),start,mode,ts[0][:16],ts[-1][:16],len(raw),
                   max(int(x['Crawl Depth']) for x in raw if x['Crawl Depth'].isdigit()),
                   rm['non-200 status'],rm['non-indexable'],rm['not HTML'],rm['file URL'],rm['non-English'],rm['exact duplicate URL'],
                   len(pages),blank,status])
w('M_method.csv',['brand','group','uploaded_filename','sha256','start_url','crawl_mode','first_timestamp_local','last_timestamp_local',
  'html_rows_exported','max_crawl_depth_in_export','removed_non200','removed_nonindexable','removed_not_html','removed_file_url',
  'removed_non_english','removed_exact_duplicate_url','pages_analysed','retained_pages_without_language_tag','status'],method)

# ---------- C1 ----------
C1H=(['brand','group','status','html_rows_exported','pages_analysed','mean_words','median_words','h1_present_pct','title_present_pct']
     +['pages_'+i for i in INTENTS]+['kw_share_pct_'+i for i in INTENTS]
     +['edi_reference_pages','edi_reference_pct','unclassified_pages','unclassified_pct','ai_mention_rate_pct','go_mention_rate_pct'])
c1=[]
for key,disp,grp,status,mode,orig in BRANDS:
    d=data[key]; P=d['pages']; n=len(P)
    ai=rate(disp,None,True) if grp!='Benchmark' else (0,360); go=rate(disp,None,False) if grp!='Benchmark' else (0,40)
    if grp=='Separate': c1.append([disp,grp,status,len(d['raw']),n]+['']*18+[pct(*ai),pct(*go)]); continue
    wc=[int(x['Word Count']) for x in P if x['Word Count'].isdigit()]
    cnt=[sum(1 for x in P if it in x['_lab']) for it in INTENTS]
    ref=sum(1 for x in P if x['_ref']); unc=sum(1 for x in P if not x['_lab'] and not x['_ref'])
    c1.append([disp,grp,status,len(d['raw']),n,round(statistics.mean(wc)),round(statistics.median(wc)),
               pct(sum(1 for x in P if x['H1-1'].strip()),n),pct(sum(1 for x in P if x['Title 1'].strip()),n)]
              +cnt+[pct(c,n) for c in cnt]+[ref,pct(ref,n),unc,pct(unc,n),pct(*ai),pct(*go)])
w('C1_brand_summary.csv',C1H,c1)
S={r[0]:dict(zip(C1H,r)) for r in c1}

# ---------- C2 ----------
c2=[]; pairs=[]
def brand_pairs(rules):
    out=[]
    for key,disp,grp,status,mode,orig in BRANDS:
        if grp!='Focal': continue
        P=data[key]['pages']; n=len(P)
        labs=[classify(x,rules)[0] for x in P]
        for it in INTENTS:
            c=sum(1 for l in labs if it in l); a=rate(disp,it,True); g=rate(disp,it,False)
            out.append((disp,it,100*c/n,100*a[0]/a[1],100*g[0]/g[1]))
    return out
for key,disp,grp,status,mode,orig in BRANDS:
    if grp=='Separate': continue
    P=data[key]['pages']; n=len(P)
    for it in INTENTS:
        c=sum(1 for x in P if it in x['_lab'])
        a=rate(disp,it,True) if grp!='Benchmark' else (0,72); g=rate(disp,it,False) if grp!='Benchmark' else (0,8)
        c2.append([disp,grp,it,c,n,pct(c,n),a[0],a[1],pct(*a),g[0],g[1],pct(*g)])
pairs=brand_pairs(True)
w('C2_brand_by_intent.csv',['brand','group','intent','pages_on_intent','pages_analysed','kw_page_share_pct','ai_named','ai_answers','ai_mention_rate_pct',
  'go_named','go_answers','go_mention_rate_pct'],c2)

# ---------- C3 ----------
def sp(sel): return [len(sel),round(spearman([p[2] for p in sel],[p[3] for p in sel]),3),round(spearman([p[2] for p in sel],[p[4] for p in sel]),3)]
kw_only=brand_pairs(False)
c3=[['All eight focal brands, x intent pairs','Primary']+sp(pairs),
    ['Excluding Cleo (partial crawl)','Primary']+sp([p for p in pairs if p[0]!='Cleo'])]
for it in INTENTS: c3.append(['Within '+it+' only, across brands','Primary']+sp([p for p in pairs if p[1]==it]))
c3+= [['Keywords only, without content rules','Sensitivity']+sp(kw_only),
      ['Excluding eZCom and 1 EDI Source','Sensitivity']+sp([p for p in pairs if p[0] not in ('eZCom','1 EDI Source')]),
      ['Excluding eZCom, 1 EDI Source and Cleo','Sensitivity']+sp([p for p in pairs if p[0] not in ('eZCom','1 EDI Source','Cleo')])]
w('C3_correlation.csv',['comparison','type','n_pairs','spearman_kw_page_share_vs_ai_mention','spearman_kw_page_share_vs_go_mention'],c3)

# ---------- C4 ----------
focal=[k for k,_,g,_,_,_ in BRANDS if g=='Focal']; leaders=['spscommerce','truecommerce','cleo','orderful']
def sh(k,it): P=data[k]['pages']; return 100*sum(1 for x in P if it in x['_lab'])/len(P)
c4=[]; A=data['acclimate']['pages']
for it in INTENTS:
    fs=[sh(k,it) for k in focal]; pg=[x['Address'] for x in A if it in x['_lab']]
    c4.append([it,len(pg),round(sh('acclimate',it),1),round(statistics.median(fs),1),round(statistics.mean(sh(k,it) for k in leaders),1),
               round(statistics.mean(fs),1),round(min(fs),1),round(max(fs),1),' | '.join(path(p) for p in pg)])
w('C4_acclimate_gap.csv',['intent','acclimate_pages','acclimate_kw_share_pct','eight_focal_median_pct','four_ai_leaders_mean_pct',
  'eight_focal_mean_pct','eight_focal_min_pct','eight_focal_max_pct','acclimate_pages_with_this_label'],c4)

# ---------- C5 ----------
c5=[]; c5p=[]
for key in ['ibm_sterling','opentext']:
    P=data[key]['pages']; rel=[x for x in P if has(path(x['Address'])+' '+x['Title 1']+' '+x['H1-1'],C5_TERMS)]
    c5.append([data[key]['disp'],len(P),len(rel),pct(len(rel),len(P))]+[sum(1 for x in rel if it in x['_lab']) for it in INTENTS])
    for x in rel: c5p.append([data[key]['disp'],x['Address'],x['Title 1'],x['H1-1'],'; '.join(has(path(x['Address'])+' '+x['Title 1']+' '+x['H1-1'],C5_TERMS))])
w('C5_ibm_opentext_separate.csv',['brand','pages_analysed','edi_b2b_or_adjacent_keyword_matches','edi_b2b_or_adjacent_match_pct']+['matched_pages_kw_'+i for i in INTENTS],c5)
w('C5b_ibm_opentext_matched_pages.csv',['brand','url','title','h1','matched_terms'],c5p)

# ---------- C6, C6b, C7 ----------
random.seed(SEED); c6=[]
for key,disp,grp,status,mode,orig in BRANDS:
    if grp=='Separate': continue
    cl=[x for x in data[key]['pages'] if x['_lab'] or x['_ref']]
    for x in sorted(random.sample(cl,min(20,len(cl))),key=lambda y:y['Address']):
        c6.append([disp,x['Address'],x['Title 1'],x['H1-1'],'EDI reference' if x['_ref'] else '; '.join(x['_lab']),x['_rule'],'',''])
rev={}
if REVIEW:
    rv=list(csv.DictReader(open(REVIEW)))
    rev={r['url']:r for r in rv}
    assert len(rev)==len(c6)==len(rv), ('review size', len(rev), len(c6))
    for row in c6:
        r=rev[row[1]]   # KeyError here means the sample changed and the review no longer fits
        assert r['brand']==row[0] and r['assigned_label']==row[4] and r['assigned_by']==row[5], ('label mismatch', row[1])
        assert r['agree_Y_or_N'] in ('Y','N') and ((r['agree_Y_or_N']=='N')==bool(r['correct_full_label_set_if_N'])), ('decision', row[1])
        row[6], row[7] = r['agree_Y_or_N'], r['correct_full_label_set_if_N']
w('C6_spot_check.csv',['brand','url','title','h1','assigned_label','assigned_by','agree_Y_or_N','correct_full_label_set_if_N'],c6)
# ---- spot-check summary ----
def lset(s): return {x.strip().lower() for x in re.split(r'[;,]',s or '') if x.strip() and x.strip().lower()!='unclassified'}
c6s=[]; added=collections.Counter(); removed=collections.Counter(); acc_ps=0
if REVIEW:
    def line(name, rows): y=sum(1 for r in rows if r[6]=='Y'); n=len(rows); return [name,n,y,n-y,pct(y,n)]
    for key,disp,grp,status,mode,orig in BRANDS:
        rs=[r for r in c6 if r[0]==disp]
        if rs: c6s.append(['By brand']+line(disp,rs))
    for k in ['keywords','rule 1 directory','rule 2 EDI reference']:
        c6s.append(['By how the label was assigned']+line(k,[r for r in c6 if r[5]==k]))
    c6s.append(['Total']+line('All reviewed pages',c6))
    for r in c6:
        if r[6]!='N': continue
        a=lset(r[4]); f=lset(r[7])
        for x in f-a: added[x]+=1
        for x in a-f: removed[x]+=1
        if r[0]=='Acclimate Technologies' and 'problem-solving' in f-a: acc_ps+=1
    for k,v in sorted(added.items(),key=lambda z:-z[1]): c6s.append(['Label added by reviewer (keywords missed it)',k,v,'','',''])
    for k,v in sorted(removed.items(),key=lambda z:-z[1]): c6s.append(['Label removed by reviewer (wrongly applied)',k,v,'','',''])
w('C6s_spot_check_summary.csv',['section','item','reviewed_or_count','agreed','corrected','agreement_pct'],c6s)
random.seed(SEED+1); c6b=[]
for key,disp,grp,status,mode,orig in BRANDS:
    if grp=='Separate': continue
    un=[x for x in data[key]['pages'] if not x['_lab'] and not x['_ref']]
    for x in sorted(random.sample(un,min(5,len(un))),key=lambda y:y['Address']):
        c6b.append([disp,x['Address'],x['Title 1'],x['H1-1'],'',''])
w('C6b_optional_unclassified_check.csv',['brand','url','title','h1','should_have_a_label_Y_or_N','which_labels_if_Y'],c6b)
c7=[]
for key,disp,grp,status,mode,orig in BRANDS:
    for x in data[key]['pages']:
        lab=x['_lab']
        c7.append([disp,grp,x['Address'],x['Title 1'],x['H1-1'],x['Word Count'],x['Crawl Depth'],x.get('Language','')]
                  +['1' if it in lab else '0' for it in INTENTS]+['1' if x['_ref'] else '0','1' if (not lab and not x['_ref']) else '0',x['_rule'],
                   '; '.join('%s: %s'%(it,', '.join(m)) for it,m in lab.items())])
w('C7_page_log.csv',['brand','group','url','title','h1','word_count','crawl_depth','language_tag']+INTENTS+['edi_reference','unclassified','assigned_by','matched_keywords'],c7)

# ---------- C8, rule amendments, edge cases ----------
def shares(key,rules):
    P=data[key]['pages']; n=len(P); c=collections.Counter(); unc=ref=0
    for x in P:
        lab,_,isref=classify(x,rules)
        if isref: ref+=1; continue
        for it in lab: c[it]+=1
        if not lab: unc+=1
    return [round(100*c[i]/n,1) for i in INTENTS]+[round(100*ref/n,1),round(100*unc/n,1)]
c8=[]; amend=[]
for key,disp,grp,status,mode,orig in BRANDS:
    if grp=='Separate': continue
    c8.append([disp,'Keywords only']+shares(key,False)); c8.append([disp,'With content rules 1 and 2']+shares(key,True))
    P=data[key]['pages']
    amend.append([disp,sum(1 for x in P if x['_rule']=='rule 1 directory'),sum(1 for x in P if x['_ref']),len(P)])
w('C8_before_after.csv',['brand','classification']+['kw_share_pct_'+i for i in INTENTS]+['edi_reference_pct','unclassified_pct'],c8)
w('R_rule_amendments.csv',['brand','pages_labelled_by_rule_1_directory','pages_labelled_by_rule_2_edi_reference','pages_analysed'],amend)
edge=[]
for key,disp,grp,status,mode,orig in BRANDS:
    for x in data[key]['pages']:
        p=path(x['Address'])
        if DIR_PATH.search(p) and DIR_LIST.search(x['Title 1']+' '+x['H1-1']): edge.append([disp,x['Address'],x['Title 1'],'Rule 1 not applied: a listing of many retailers, not a page devoted to one','keywords'])
        if REF_FOLDER.search(p) and not REF_SLUG.search(last_seg(p)): edge.append([disp,x['Address'],x['Title 1'],'Rule 2 not applied: in the reference folder but not one numbered transaction set','keywords'])
        if REF_SLUG.search(last_seg(p)) and not REF_FOLDER.search(p): edge.append([disp,x['Address'],x['Title 1'],'Rule 2 not applied: number in the slug but outside a transaction-set reference series','keywords'])
w('R2_rule_edge_cases.csv',['brand','url','title','why_the_rule_was_not_applied','labelled_by'],edge)

# ---------- generated text ----------
Mi={m[0]:m for m in method}; ez=data['ezcom']['pages']
if REVIEW:
    tot=[r for r in c6s if r[0]=='Total'][0]; kw=[r for r in c6s if r[1]=='keywords'][0]
    rl=[r for r in c6s if r[1] in ('rule 1 directory','rule 2 EDI reference')]
    rn=sum(r[2] for r in rl); ry=sum(r[3] for r in rl)
    MANUAL=("Spot check, AI-assisted. Twenty labelled pages per brand were drawn at random (seed %d) from pages carrying at least one label, for eight focal brands and Acclimate, 180 in all. The review was AI-assisted: ChatGPT gave a first-pass decision on all %d, and Mamun Hossain checked every decision and finalised each one by hand, confirming the full label set or recording the correct one. %d of %d (%s%%) were confirmed and %d needed a correction: %d of %d pages labelled by the content rules (%s%%) and %d of %d labelled by keywords (%s%%). The label most often wrongly applied was Commercial discovery (removed %d times). Labels the keywords missed were mostly Commercial discovery on homepages, Comparison on guides to choosing a provider, and Problem-solving or Implementation and cost on case studies. Unclassified pages were not sampled, so pages the keywords missed entirely are not measured. This is a single-reviewer check with AI assistance, not an inter-coder reliability test. The results tables keep the rule-based labels; the corrections were not applied to the sampled pages alone, because that would mix two labelling methods."
            %(SEED,tot[2],tot[3],tot[2],tot[5],tot[4],ry,rn,pct(ry,rn),kw[3],kw[2],kw[5],removed['commercial discovery']))
    ACC_NOTE=(" In the spot check, %d of its case studies were judged to address problem-solving although none of the rule keywords matched their URL, title or heading, so its zero Problem-solving share comes from the keyword rules rather than an absence of that content."%acc_ps) if acc_ps else ""
else:
    MANUAL="Spot check. Pending."; ACC_NOTE=""
ez1=sum(1 for x in ez if x['_rule']=='rule 1 directory')
spsb,spsa=shares('spscommerce',False),shares('spscommerce',True)
prim=c3[0]; within=[r for r in c3 if r[0].startswith('Within')]; sens={r[0]:r for r in c3 if r[1]=='Sensitivity'}
wmin,wmax=min(r[3] for r in within),max(r[3] for r in within)
blank_total=sum(data[k]['blank'] for k in data)
L=[
"Tool and coverage. Crawls used Screaming Frog SEO Spider 25.2, free edition, and every site was crawled with the same default settings. Each crawl was limited to 500 URLs, and that limit counts images, scripts and style files as well as pages. Apart from IBM Sterling and OpenText, every page discovered sat within two clicks of the start page. The HTML exports do not record how many URLs each crawl fetched in total, so they cannot show whether a crawl reached the limit. Page counts are therefore a bounded sample of each site, not a measure of site size or a full content inventory, and coverage is reported as a share of pages analysed rather than as a count.",
"Timing. The crawls ran on 8 December 2026, between 34 and 60 days after the AI and Google answers were collected (9 October to 4 November 2026). Sites may have changed in between, so the crawl is a later snapshot, not a record of the sites as they were when the answers were collected.",
"Cleaning. Only pages returning status 200, marked indexable, served as HTML and in English were analysed. Non-English pages were identified from the page language tag or a language folder in the URL; this removed %s pages for SPS Commerce, %s for TrueCommerce, %s for Boomi, %s for SEEBURGER and %s for OpenText. %d retained pages, nearly all of them at SPS Commerce, carried no language tag and no language folder; they are presumed English rather than confirmed. No URL appeared twice. Different URLs with duplicate content were kept, since the unit of analysis is the URL."%(Mi['SPS Commerce'][14],Mi['TrueCommerce'][14],Mi['Boomi'][14],Mi['SEEBURGER'][14],Mi['OpenText'][14],blank_total),
"Labelling. Each page was given any of the five buyer intents whose keyword list, from the crawl plan, appears as whole words in its URL path, title or main heading, after punctuation is turned into spaces and with singular and plural forms treated alike. This measures rule- and keyword-indicated coverage, not true buyer intent. A share of zero means no page signals that intent in its URL, title or heading, not that the site has no relevant content. Matching produces false positives, for example a careers page labelled Commercial discovery because a job title contains product, and false negatives, for example a case study describing a solved problem that matches no Problem-solving keyword. A page can carry several labels, so a brand's five shares can sum to more than 100%. Every share uses all analysed pages as its denominator, including reference and unclassified pages.",
"Content rules. Two rules, decided on 8 December 2026 before the spot check and applied to every brand, take precedence over the keywords. Rule 1: a page devoted to one named retailer or trading partner counts as Integration and ecosystem; pages listing many retailers are left to the keywords. Rule 2: a page in a transaction-set reference series explaining one numbered EDI document, such as EDI 850, is labelled EDI reference, stays in the page count, and is kept outside the five intents; index pages and pages on other standards, such as shipping labels, are left to the keywords. Both rules correct cases where the same type of page had received different labels depending only on its wording. They changed results for three brands only. SPS Commerce has %s EDI reference pages, %s%% of its pages, which keyword matching had mostly labelled Problem-solving because their titles used words such as guide; its Problem-solving share falls from %s%% to %s%% as a result. The C8 tab shows every brand's shares with and without the rules, and the R2 tab lists the pages the rules deliberately left to the keywords."%(S['SPS Commerce']['edi_reference_pages'],S['SPS Commerce']['edi_reference_pct'],spsb[2],spsa[2]),
MANUAL,
"Cleo. Cleo's crawl reached 244 URLs of its 500-URL limit when the site stopped responding, on two different networks, as recorded during the crawl session. That is progress toward the URL limit, not a share of the site. Its results come from %s analysed pages and should be read as a smaller sample than the other brands."%S['Cleo']['pages_analysed'],
"IBM Sterling and OpenText. Both sell EDI as one product line on a large corporate website. Crawled from their EDI product pages, %s%% of IBM's %s analysed pages and %s%% of OpenText's %s contained EDI, B2B or adjacent-topic terms (%s) in the URL, title or main heading. Some of those are adjacent products, such as order management, rather than EDI itself, and the remaining pages matched none of these terms. Because their crawls reflect a wider product portfolio, both are reported separately and not compared with the other brands. An earlier crawl restricted to the product folder returned only the entry page for both."%(c5[0][3],c5[0][1],c5[1][3],c5[1][1],', '.join(C5_TERMS)),
"eZCom. %d of eZCom's %d analysed pages are individual retailer pages, which under content rule 1 count as Integration and ecosystem. Its results describe that retailer directory more than the rest of the site."%(ez1,len(ez)),
"1 EDI Source. %s of 1 EDI Source's %s analysed pages, %s%%, are EDI reference pages explaining individual transaction sets, reported as their own category. After that, %s%% of its pages carry no label."%(S['1 EDI Source']['edi_reference_pages'],S['1 EDI Source']['pages_analysed'],S['1 EDI Source']['edi_reference_pct'],S['1 EDI Source']['unclassified_pct']),
"Acclimate Technologies. Acclimate was crawled as a contextual benchmark and is not ranked. The crawl discovered %s eligible pages, so a single page moves any of its shares by about %.1f percentage points. Its zero mention rate comes from a search of every field of the 400 frozen answers, not from the focal-brand table T10, which does not include Acclimate."%(S['Acclimate Technologies']['pages_analysed'],100/int(S['Acclimate Technologies']['pages_analysed']))+ACC_NOTE,
"Comparison scope. Cross-brand comparisons use the eight focal brands with comparable crawls. IBM Sterling and OpenText are excluded, Cleo is a partial crawl, and eZCom's retailer directory dominates its Integration share, so the eight-brand median and the mean of the four AI leaders (SPS Commerce, TrueCommerce, Cleo, Orderful) are better reference points than the eight-brand mean.",
"Association, not cause. Across all %d brand and intent pairs, a brand's rule- and keyword-indicated page share on an intent is positively associated with its AI mention rate on that intent (Spearman %.2f, eight brands). This may partly reflect differences between intents rather than between brands: for nearly every brand, both page share and AI mention rate are high on discovery and low on comparison. The comparisons here do not measure how much of the association comes from intent and how much from brand. Within any single intent, across only eight brands, the correlation ranges from %.2f to %.2f and is not consistent. The pooled association remains positive without the content rules (%.2f) and without eZCom and 1 EDI Source (%.2f), but its size depends on the rules and on which brands are included. The %d pairs are not independent, since each brand contributes five, and site content cannot be separated from brand size, market position or domain authority. The results are descriptive and do not show that site content explains, drives or causes AI visibility."%(prim[2],prim[3],wmin,wmax,sens['Keywords only, without content rules'][3],sens['Excluding eZCom and 1 EDI Source'][3],prim[2]),
]
MD=['# Website Crawl Limitations','']
for para in L:
    head,body=para.split('. ',1)
    MD+=['## '+head,'',body,'']
open(os.path.join(OUT,'limitations.md'),'w').write('\n'.join(MD))
print('built v3:',len(c7),'pages | spot',len(c6),'| optional unclassified',len(c6b),'| edge cases',len(edge))

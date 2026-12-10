# -*- coding: utf-8 -*-
"""Analysis tables T1 to T11, built from the public coded dataset.
Every measure follows Field Guide 05, Chapter Four, verbatim:
  mention rate      = answers naming the brand / answers asked
  citation rate     = answers citing a specific outside source / answers asked (answer level)
  share of voice    = a brand's mentions / all brand mentions, each brand once per answer; sums to 1
  reciprocal rank   = 1/rank of first appearance, 0 when not named
  MRR               = mean of reciprocal ranks across ALL answers
  Jaccard overlap   = items in both / items in either, averaged across prompts
  run-to-run        = Jaccard between brand sets of two runs, averaged over every pair and every prompt
  spread            = lowest run, highest run, average
"""
import csv, os, itertools, statistics, datetime, collections

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_runs
# Usage: python3 build_tables.py <data/geo_collection_public.csv> <output folder>
SRC=sys.argv[1]; OUT=sys.argv[2]
os.makedirs(OUT, exist_ok=True)
BRANDS=["SPS Commerce","Cleo","TrueCommerce","OpenText","IBM Sterling","Orderful","1 EDI Source","eZCom","Boomi","SEEBURGER"]
SURF=['GO','AIO','GPT','GEM']
INTENTS=['Commercial discovery','Comparison','Problem-solving','Integration and ecosystem','Implementation and cost']

rows=load_runs(SRC)

def S(v):
    if v is None: return []
    t=str(v).strip()
    if t.lower() in ('','none','n/a'): return []
    return [x.strip() for x in t.split(',') if x.strip()]

import re as _re
def parse_pos(note):
    """Rule E3: GO position is the brand's rank among organic results, written in notes as pos: Brand:N.
    Rule B1 allows ties, so several brands can share a rank."""
    m=_re.search(r'pos:\s*(.*?)\.(?:\s|$)', note or '', _re.S)
    if not m: return {}
    out={}
    for part in m.group(1).split(','):
        mm=_re.match(r'^(.*?):(\d+)$', part.strip())
        if mm: out[mm.group(1).strip()]=int(mm.group(2))
    return out

for r in rows:
    r['_app']=S(r['brands_appeared']); r['_own']=S(r['cited_own']); r['_tp']=S(r['cited_third_party'])
    bad=[b for b in r['_app']+r['_own']+r['_tp'] if b not in BRANDS]
    assert not bad, (r['run_id'],bad)
    if r['surface']=='GO':
        # Rule E3: actual organic result rank, from the pos: note. Ties allowed under Rule B1.
        r['_rank']=parse_pos(r['notes'])
        assert set(r['_rank'])==set(r['_app']), (r['run_id'], sorted(r['_rank']), sorted(r['_app']))
    else:
        # Rule B: rank by where the brand is first named in the answer text.
        r['_rank']={b:i+1 for i,b in enumerate(r['_app'])}

def W(name, header, data):
    p=os.path.join(OUT,name)
    with open(p,'w',newline='') as f:
        w=csv.writer(f); w.writerow(header); w.writerows(data)
    return name, len(data)

made=[]
bysurf={s:[r for r in rows if r['surface']==s] for s in SURF}

# ---- T1 mention rate: answers naming the brand / answers asked ----
d=[]
for b in BRANDS:
    row=[b]
    for s in SURF:
        rs=bysurf[s]; n=sum(1 for r in rs if b in r['_app'])
        row+=[n, round(100*n/len(rs),1)]
    n=sum(1 for r in rows if b in r['_app']); row+=[n, round(100*n/len(rows),1)]
    d.append(row)
d.sort(key=lambda x:-x[-1])
made.append(W('T1_mention_rate.csv',
 ['brand','GO_n','GO_pct','AIO_n','AIO_pct','GPT_n','GPT_pct','GEM_n','GEM_pct','all_n','all_pct'],d))

# ---- T2 query reach: distinct queries where the brand was named at least once ----
d=[]
for b in BRANDS:
    row=[b]
    for s in SURF:
        qs={r['query_id'] for r in bysurf[s] if b in r['_app']}
        row+=[len(qs), round(100*len(qs)/40,1)]
    d.append(row)
d.sort(key=lambda x:-x[1])
made.append(W('T2_query_reach.csv',
 ['brand','GO_queries','GO_pct','AIO_queries','AIO_pct','GPT_queries','GPT_pct','GEM_queries','GEM_pct'],d))

# ---- T3 share of voice: each brand once per answer, sums to 1 ----
tot={s:sum(len([b for b in r['_app'] if b in BRANDS]) for r in bysurf[s]) for s in SURF}
tot['ALL']=sum(tot.values())
d=[]
for b in BRANDS:
    row=[b]
    for s in SURF:
        n=sum(1 for r in bysurf[s] if b in r['_app'])
        row.append(round(100*n/tot[s],1) if tot[s] else 0.0)
    n=sum(1 for r in rows if b in r['_app'])
    row.append(round(100*n/tot['ALL'],1))
    d.append(row)
d.sort(key=lambda x:-x[-1])
made.append(W('T3_share_of_voice.csv',
 ['brand','GO_sov_pct','AIO_sov_pct','GPT_sov_pct','GEM_sov_pct','all_sov_pct'],d))

# ---- T4 first_brand count and MRR, averaged across ALL answers ----
d=[]
for b in BRANDS:
    row=[b]; rr_all=[]
    for s in SURF:
        rs=bysurf[s]
        first=sum(1 for r in rs if (r['first_brand'] or '').strip()==b)
        rr=[1/r['_rank'][b] if b in r['_rank'] else 0.0 for r in rs]
        rr_all+=rr
        row+=[first, round(sum(rr)/len(rs),4)]
    row.append(round(sum(rr_all)/len(rows),4))
    d.append(row)
d.sort(key=lambda x:-x[-1])
made.append(W('T4_first_brand_and_mrr.csv',
 ['brand','GO_first_n','GO_mrr','AIO_first_n','AIO_mrr','GPT_first_n','GPT_mrr','GEM_first_n','GEM_mrr','all_mrr'],d))

# ---- T5 brand-level citation counts (own and third party overlap, never summed) ----
d=[]
for b in BRANDS:
    named=[r for r in rows if b in r['_app']]
    own=[r for r in named if b in r['_own']]; tp=[r for r in named if b in r['_tp']]
    anyc=[r for r in named if b in r['_own'] or b in r['_tp']]
    both=[r for r in named if b in r['_own'] and b in r['_tp']]
    n=len(named)
    d.append([b,n,len(anyc),round(100*len(anyc)/n,1) if n else 0,
              len(own),round(100*len(own)/n,1) if n else 0,
              len(tp),round(100*len(tp)/n,1) if n else 0, len(both)])
d.sort(key=lambda x:-x[1])
made.append(W('T5_citation_rates.csv',
 ['brand','named_in_rows','cited_any_n','cited_any_pct','own_n','own_pct','third_n','third_pct','both_same_row'],d))

# ---- T5a answer-level citation rate, Guide 05's definition ----
d=[]
for s in SURF+['ALL']:
    rs=rows if s=='ALL' else bysurf[s]
    citing=[r for r in rs if r['_own'] or r['_tp']]
    naming=[r for r in rs if r['_app']]
    cn=[r for r in naming if r['_own'] or r['_tp']]
    d.append([s,len(rs),len(citing),round(100*len(citing)/len(rs),1),
              len(naming),len(cn), round(100*len(cn)/len(naming),1) if naming else 0])
made.append(W('T5a_answer_citation_rate.csv',
 ['surface','answers','answers_citing_a_focal_brand','pct_of_all_answers',
  'answers_naming_a_brand','of_those_citing','pct_of_naming'],d))

# ---- T6 / T7 Google vs AI overlap, union of the three runs per AI surface ----
def qset(qid, s):
    rs=[r for r in rows if r['query_id']==qid and r['surface']==s]
    out=set()
    for r in rs: out|=set(r['_app'])
    return out
qids=sorted({r['query_id'] for r in rows})
intent_of={r['query_id']:r['intent'] for r in rows}
t6=[]; jac=collections.defaultdict(list); undef=collections.Counter()
for q in qids:
    g=qset(q,'GO'); row=[q,intent_of[q],'|'.join(sorted(g))]
    for s in ['AIO','GPT','GEM']:
        a=qset(q,s)
        if not g and not a:
            j='undefined'; undef[(intent_of[q],s)]+=1; undef[('ALL',s)]+=1
        else:
            j=round(len(g&a)/len(g|a),4); jac[(intent_of[q],s)].append(j); jac[('ALL',s)].append(j)
        row+=[j,'|'.join(sorted(a))]
    t6.append(row)
made.append(W('T6_jaccard_by_query.csv',
 ['query_id','intent','GO_set','J_GO_AIO','AIO_set','J_GO_GPT','GPT_set','J_GO_GEM','GEM_set'],t6))

t7=[]
for intent in ['ALL']+INTENTS:
    for s in ['AIO','GPT','GEM']:
        v=jac[(intent,s)]
        t7.append([intent,s,len(v),undef[(intent,s)],
                   round(statistics.mean(v),3) if v else '',
                   round(statistics.median(v),3) if v else '',
                   sum(1 for x in v if x==0), sum(1 for x in v if x==1)])
made.append(W('T7_jaccard_summary.csv',
 ['intent','ai_surface','n_defined','n_undefined','mean_jaccard','median_jaccard','n_zero','n_one'],t7))

# ---- T8 / T9 run-to-run consistency: mean pairwise Jaccard over every pair and prompt ----
t8=[]; cons=collections.defaultdict(list); cr=collections.defaultdict(list)
perfect=collections.Counter(); zero=collections.Counter(); between=collections.Counter()
undef2=collections.Counter(); oneonly=collections.Counter(); appear=collections.Counter()
for q in qids:
    for s in ['AIO','GPT','GEM']:
        runs=[set(r['_app']) for r in sorted((r for r in rows if r['query_id']==q and r['surface']==s),
                                             key=lambda r:r['run_no'])]
        union=set().union(*runs) if runs else set()
        inter=set.intersection(*runs) if runs else set()
        pw=[]
        for a,b in itertools.combinations(runs,2):
            if not a and not b: continue
            pw.append(len(a&b)/len(a|b))
        only=sum(1 for b in union if sum(1 for rn in runs if b in rn)==1)
        appear[s]+=sum(len(rn) for rn in runs); oneonly[s]+=only
        if not pw:
            undef2[s]+=1; mj=''; ratio=''
        else:
            mj=round(statistics.mean(pw),4); ratio=round(len(inter)/len(union),4) if union else ''
            cons[s].append(statistics.mean(pw)); cr[s].append(len(inter)/len(union) if union else 0)
            if mj==1: perfect[s]+=1
            elif mj==0: zero[s]+=1
            else: between[s]+=1
        t8.append([q,intent_of[q],s,len(union),mj,ratio,only,'|'.join(sorted(union))])
made.append(W('T8_run_consistency_by_query.csv',
 ['query_id','intent','surface','union_size','mean_pairwise_jaccard','common_set_ratio',
  'brands_in_one_run_only','union_brands'],t8))

pairs=collections.Counter()
for q in qids:
    for s in ['AIO','GPT','GEM']:
        runs=[set(r['_app']) for r in (r for r in rows if r['query_id']==q and r['surface']==s)]
        pairs[s]+=len(set().union(*runs)) if runs else 0
t9=[]
for s in ['AIO','GPT','GEM']:
    v=cons[s]
    t9.append([s,len(v),undef2[s],round(statistics.mean(v),3),round(statistics.mean(cr[s]),3),
               perfect[s],zero[s],between[s],oneonly[s],appear[s],round(100*oneonly[s]/appear[s],1),
               pairs[s], round(100*oneonly[s]/pairs[s],1)])
made.append(W('T9_stability_summary.csv',
 ['surface','n_defined_queries','n_undefined','mean_pairwise_jaccard','mean_common_set_ratio',
  'n_perfect','n_zero','n_between','brands_in_one_run_only','total_brand_appearances','pct_of_appearances',
  'query_brand_pairs','pct_of_pairs'],t9))

# ---- T10 long format for Tableau ----
t10=[]
for r in rows:
    for b in BRANDS:
        t10.append([r['run_id'],r['query_id'],r['intent'],r['surface'],r['run_no'],r['date'],b,
                    1 if b in r['_app'] else 0,
                    r['_rank'].get(b,''),
                    1 if (r['first_brand'] or '').strip()==b else 0,
                    1 if b in r['_own'] else 0, 1 if b in r['_tp'] else 0])
made.append(W('T10_long_for_tableau.csv',
 ['run_id','query_id','intent','surface','run_no','date','brand','appeared','order_in_answer',
  'is_first','cited_own','cited_third_party'],t10))

# ---- T11 spread: lowest run, highest run, average (Guide 05) ----
t11=[]
for b in BRANDS:
    for s in ['AIO','GPT','GEM']:
        per=[sum(1 for r in bysurf[s] if r['run_no']==n and b in r['_app']) for n in (1,2,3)]
        t11.append([b,s,per[0],per[1],per[2],min(per),max(per),
                    round(statistics.mean(per),1), round(statistics.mean(per)/40,4)])
made.append(W('T11_run_spread.csv',
 ['brand','surface','run1_of_40','run2_of_40','run3_of_40','low','high','mean','mean_rate'],t11))

print('%-34s %s'%('FILE','ROWS'))
for n,c in made: print('%-34s %d'%(n,c))
print()
print('CHECK share of voice sums to 100 per surface:')
import csv as _c
r3=list(_c.DictReader(open(os.path.join(OUT,'T3_share_of_voice.csv'))))
for col in ['GO_sov_pct','AIO_sov_pct','GPT_sov_pct','GEM_sov_pct','all_sov_pct']:
    print('  %-14s %.1f'%(col, sum(float(x[col]) for x in r3)))

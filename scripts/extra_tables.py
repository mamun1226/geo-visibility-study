# -*- coding: utf-8 -*-
"""T12 brand x intent x surface visibility, T13 run-pooling sensitivity, T14 rank correlation.
Built from the public coded dataset. Nothing here changes the source."""
import csv, os, statistics, itertools, datetime, re, collections

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load_runs
# Usage: python3 extra_tables.py <data/geo_collection_public.csv> <output folder>
SRC=sys.argv[1]; OUT=sys.argv[2]
os.makedirs(OUT, exist_ok=True)
BRANDS=["SPS Commerce","Cleo","TrueCommerce","OpenText","IBM Sterling","Orderful","1 EDI Source","eZCom","Boomi","SEEBURGER"]
INTENTS=['Commercial discovery','Comparison','Problem-solving','Integration and ecosystem','Implementation and cost']
SURF=['GO','AIO','GPT','GEM']

rows=load_runs(SRC)
def S(v):
    t=str(v or '').strip()
    return [] if t.lower() in ('','none','n/a') else [x.strip() for x in t.split(',')]
def parse_pos(note):
    m=re.search(r'pos:\s*(.*?)\.(?:\s|$)', note or '', re.S)
    if not m: return {}
    out={}
    for part in m.group(1).split(','):
        mm=re.match(r'^(.*?):(\d+)$', part.strip())
        if mm: out[mm.group(1).strip()]=int(mm.group(2))
    return out
for r in rows:
    r['_app']=S(r['brands_appeared']); r['_own']=S(r['cited_own']); r['_tp']=S(r['cited_third_party'])
    r['_rank']=parse_pos(r['notes']) if r['surface']=='GO' else {b:i+1 for i,b in enumerate(r['_app'])}

def W(name, head, data):
    with open(os.path.join(OUT,name),'w',newline='') as f:
        w=csv.writer(f); w.writerow(head); w.writerows(data)
    print('%-38s %d rows'%(name,len(data)))

# ============ T12 brand x intent x surface ============
d=[]
for b in BRANDS:
    for it in INTENTS:
        row=[b,it]
        for s in SURF:
            rs=[r for r in rows if r['surface']==s and r['intent']==it]
            n=sum(1 for r in rs if b in r['_app'])
            cit=sum(1 for r in rs if b in r['_own'] or b in r['_tp'])
            row+=[n,len(rs),round(100*n/len(rs),1), cit, round(100*cit/n,1) if n else '']
        d.append(row)
head=['brand','intent']
for s in SURF: head+=['%s_named'%s,'%s_answers'%s,'%s_mention_pct'%s,'%s_cited'%s,'%s_cited_pct_of_named'%s]
W('T12_brand_by_intent.csv',head,d)

# ============ T13 run-pooling sensitivity ============
qids=sorted({r['query_id'] for r in rows})
intent_of={r['query_id']:r['intent'] for r in rows}
def goset(q): 
    return set().union(*[set(r['_app']) for r in rows if r['query_id']==q and r['surface']=='GO']) or set()
def aiset(q,s,mode):
    runs=[set(r['_app']) for r in sorted((r for r in rows if r['query_id']==q and r['surface']==s),
                                         key=lambda r:r['run_no'])]
    if mode=='union': return set().union(*runs)
    if mode=='intersection': return set.intersection(*runs)
    if mode=='run1': return runs[0]
    if mode=='run2': return runs[1]
    if mode=='run3': return runs[2]
d=[]; detail=[]
for s in ['AIO','GPT','GEM']:
    for mode in ['union','intersection','run1','run2','run3']:
        vals=[]; und=0; z=0; one=0
        for q in qids:
            g=goset(q); a=aiset(q,s,mode)
            if not g and not a: und+=1; continue
            j=len(g&a)/len(g|a); vals.append(j)
            if j==0: z+=1
            if j==1: one+=1
        d.append([s,mode,len(vals),und,round(statistics.mean(vals),4),round(statistics.median(vals),4),z,one])
W('T13_pooling_sensitivity.csv',
  ['ai_surface','pooling_method','n_defined','n_undefined','mean_jaccard','median_jaccard','n_zero','n_one'],d)

# ============ T14 rank correlation across the ten brands ============
def mrr(s):
    rs=[r for r in rows if r['surface']==s]
    return {b: sum((1/r['_rank'][b] if b in r['_rank'] else 0) for r in rs)/len(rs) for b in BRANDS}
def mention(s):
    rs=[r for r in rows if r['surface']==s]
    return {b: sum(1 for r in rs if b in r['_app'])/len(rs) for b in BRANDS}
def spearman(x,y):
    def rk(v):
        order=sorted(range(len(v)), key=lambda i:v[i])
        r=[0.0]*len(v); i=0
        while i<len(order):
            j=i
            while j+1<len(order) and v[order[j+1]]==v[order[i]]: j+=1
            avg=(i+j)/2+1
            for k in range(i,j+1): r[order[k]]=avg
            i=j+1
        return r
    rx,ry=rk(x),rk(y); n=len(x)
    mx,my=sum(rx)/n,sum(ry)/n
    num=sum((a-mx)*(b-my) for a,b in zip(rx,ry))
    den=(sum((a-mx)**2 for a in rx)*sum((b-my)**2 for b in ry))**0.5
    return num/den if den else float('nan')
d=[]
for metric,fn in [('mention rate',mention),('MRR',mrr)]:
    base=fn('GO')
    for s in ['AIO','GPT','GEM']:
        other=fn(s)
        x=[base[b] for b in BRANDS]; y=[other[b] for b in BRANDS]
        d.append([metric,'GO',s,10,round(spearman(x,y),4)])
    for a,b in itertools.combinations(['AIO','GPT','GEM'],2):
        fa,fb=fn(a),fn(b)
        d.append([metric,a,b,10,round(spearman([fa[x] for x in BRANDS],[fb[x] for x in BRANDS]),4)])
W('T14_rank_correlation.csv',['metric','surface_a','surface_b','n_brands','spearman_rho'],d)

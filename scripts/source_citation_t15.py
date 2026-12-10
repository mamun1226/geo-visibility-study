# -*- coding: utf-8 -*-
"""T15 general source-citation rate + T16 per-answer evidence log.

An AI answer counts as citing a specific outside source if ANY of:
  1. answer_text carries a source chip bracket, [chip: ...] / [source chip: ...] / bare form;
  2. the row already carries a coded focal-brand citation (a focal citation is by definition
     an answer that cited a source, so the focal count must sit inside the general count);
  3. the transcribed answer text carries a visible credit line, "Source: <name>", outside any
     bracket, i.e. a caption the reader sees as text rather than inside a picture.

Excluded: credits that exist only inside a picture, kept as a bracketed coder note under
protocol 5B; and image source cards whose run note records that no sources were shown.
Both exclusions are reported as sensitivities rather than hidden."""
import openpyxl, re, csv, os, sys
# Needs the PRIVATE frozen workbook, because it reads answer_text, which is not in the public dataset.
# Usage: python3 source_citation_t15.py <private geo_collection.xlsx> <output folder>
SRC=sys.argv[1]; OUT=sys.argv[2]
os.makedirs(OUT, exist_ok=True)
INTENTS=['Commercial discovery','Comparison','Problem-solving','Integration and ecosystem','Implementation and cost']
ws=openpyxl.load_workbook(SRC)['Runs']; hdr=[c.value for c in ws[1]]
rows=[dict(zip(hdr,r)) for r in ws.iter_rows(min_row=2,values_only=True) if r[0]]

PRE=('chip:','source chip:','chips:')
NOTE_PRE=('diagram','image','chart','card','interactive','provider card','linked to','table',
          'source card image','video:','screenshot','figure','widget','form','checklist','estimator','note:')
NOTE_SUB=('hyperlink','not recorded','identical to run','logo shown','recorded below','item text',
          'computed:','sliders:','default values','no closing','transcrib')
def is_source(s):
    low=s.strip().lower()
    if low.startswith(PRE): return True
    if low.startswith(NOTE_PRE): return False
    if any(k in low for k in NOTE_SUB): return False
    if len(low.split())>14: return False
    return True
def chip(t):
    return any(is_source(b) for b in re.findall(r'\[([^\]\[]+)\]', t or ''))
def text_credit(t):
    """A visible "Source: X" caption line in the transcribed answer text, outside any bracket.
    Requires a sentence boundary or line start before it and a short name after, so brand names
    ending in the word Source and prose such as "from the Same Source:" do not match."""
    bare=re.sub(r'\[[^\]\[]*\]',' ',t or '')
    for m in re.finditer(r'(?:^|\n|(?<=\. ))Sources?:[ \t]+([A-Z][^\n]{0,50})', bare):
        if len(m.group(1).split())<=6: return True
    return False
def focal(r):
    f=lambda v: str(v or '').strip().lower() not in ('','none','n/a')
    return f(r['cited_own']) or f(r['cited_third_party'])
def pic_only(t):
    """A source credit that sits only inside a picture, e.g. a caption ending "Source: X".
    Excluded from the count, matching Rule A's treatment of brands named only in pictures.
    A brand logo inside a diagram is not a source credit and is not matched here."""
    for b in re.findall(r'\[([^\]\[]+)\]', t or ''):
        s=b.strip(); low=s.lower()
        if not low.startswith(('diagram','image','infographic','screenshot','figure')): continue
        if re.search(r'[Ss]ource:\s*[A-Z][^.;>]{0,40}$', s): return True
    return False

ai=[r for r in rows if r['surface']!='GO']
for r in ai:
    r['_chip']=chip(r['answer_text']); r['_foc']=focal(r)
    r['_txt']=text_credit(r['answer_text'])
    r['_gen']=r['_chip'] or r['_foc'] or r['_txt']
    r['_pic']=pic_only(r['answer_text'])
    r['_card']=any(b.strip().lower().startswith('source card image')
                   for b in re.findall(r'\[([^\]\[]+)\]', r['answer_text'] or ''))

# --- audit trail: which rows are rescued by the focal clause, which are picture-only ---
resc=[r['run_id'] for r in ai if r['_foc'] and not r['_chip']]
txts=[r['run_id'] for r in ai if r['_txt'] and not (r['_chip'] or r['_foc'])]
pics=[r['run_id'] for r in ai if r['_pic'] and not r['_gen']]
cards=[r['run_id'] for r in ai if r['_card'] and not r['_gen']]
print('rescued by focal clause   :',resc)
print('text caption credits      :',txts)
print('picture-only, excluded    :',pics)
print('image source cards, excl. :',cards)
sens=lambda sel: {s:sum(1 for r in ai if r['surface']==s and (r['_gen'] or r['run_id'] in sel)) for s in ['AIO','GPT','GEM']}
for nm,sel in [('+ picture-only (R338,R339)',{'R338','R339'}),
               ('+ image cards (R015)',{'R015'}),
               ('+ both',{'R338','R339','R015'})]:
    c=sens(sel); tot=sum(c.values())
    print('  sensitivity %-26s AIO %d  GPT %d (%.1f%%)  GEM %d (%.1f%%)  ALL %d (%.1f%%)'%(
        nm,c['AIO'],c['GPT'],100*c['GPT']/120,c['GEM'],100*c['GEM']/120,tot,100*tot/360))

d=[]
for scope in ['ALL']+INTENTS:
    for s in ['AIO','GPT','GEM','ALL AI']:
        rs=[r for r in ai if (s=='ALL AI' or r['surface']==s) and (scope=='ALL' or r['intent']==scope)]
        if not rs: continue
        g=sum(r['_gen'] for r in rs); fo=sum(r['_foc'] for r in rs)
        assert fo<=g, (scope,s,fo,g)
        d.append([scope,s,len(rs),g,round(100*g/len(rs),1),fo,round(100*fo/len(rs),1),
                  g-fo, round(100*(g-fo)/len(rs),1)])
with open(os.path.join(OUT,'T15_source_citation_rate.csv'),'w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['scope','surface','answers','answers_citing_any_source','general_citation_rate_pct',
                'answers_citing_a_focal_brand','focal_citation_rate_pct',
                'answers_with_source_no_focal_attribution','source_no_focal_attribution_pct'])
    w.writerows(d)
print('T15 %d rows'%len(d))
for r in d[:4]: print('  ',r)

# --- T16 evidence log: one line per AI answer so every T15 count is traceable ---
log=[]
for r in sorted(ai,key=lambda x:x['run_id']):
    ev=[]
    if r['_chip']: ev.append('source chip in answer text')
    if r['_foc'] and not r['_chip']: ev.append('coded focal citation; chip detail not preserved in answer text')
    if r['_txt'] and not (r['_chip'] or r['_foc']): ev.append('visible Source: credit line in answer text')
    if r['_pic'] and not r['_gen']: ev.append('credit inside a picture only, excluded per protocol 5B')
    if r['_card'] and not r['_gen']: ev.append('image source cards, excluded: run note records no sources shown')
    log.append([r['run_id'],r['query_id'],r['surface'],r['run_no'],r['intent'],
                'yes' if r['_gen'] else 'no','yes' if r['_foc'] else 'no',
                '; '.join(ev) or 'no source evidence'])
with open(os.path.join(OUT,'T16_source_evidence_log.csv'),'w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['run_id','query_id','surface','run_no','intent','cites_any_source','cites_a_focal_brand','evidence'])
    w.writerows(log)
print('T16 %d rows'%len(log))

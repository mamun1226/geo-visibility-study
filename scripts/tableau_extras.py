"""Tableau-ready files, derived from the tables built by build_tables.py.

T6b: T6 with the word 'undefined' left empty, so Tableau reads the overlap columns as numbers.
T10: adds reciprocal_rank = 1 / order_in_answer, or 0 when the brand was not named.

Usage: python3 tableau_extras.py <output folder>   (run after build_tables.py)"""
import csv, os, sys
OUT = sys.argv[1]

with open(os.path.join(OUT, 'T6_jaccard_by_query.csv'), newline='', encoding='utf-8') as f:
    t6 = list(csv.reader(f))
with open(os.path.join(OUT, 'T6b_tableau_ready.csv'), 'w', newline='', encoding='utf-8') as f:
    csv.writer(f).writerows([['' if c == 'undefined' else c for c in r] for r in t6])

p = os.path.join(OUT, 'T10_long_for_tableau.csv')
with open(p, newline='', encoding='utf-8') as f:
    t10 = list(csv.reader(f))
head, body = t10[0], t10[1:]
if 'reciprocal_rank' not in head:
    i = head.index('order_in_answer')
    head = head + ['reciprocal_rank']
    body = [r + [repr(1 / int(r[i])) if r[i] else '0'] for r in body]
    with open(p, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f); w.writerow(head); w.writerows(body)
print('T6b and T10 reciprocal_rank written')

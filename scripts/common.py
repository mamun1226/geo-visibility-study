"""Shared loader for the public dataset (data/geo_collection_public.csv)."""
import csv

def load_runs(path):
    """Read the public dataset. run_no becomes an integer; empty cells become None."""
    rows = []
    with open(path, newline='', encoding='utf-8') as f:
        for d in csv.DictReader(f):
            d = {k: (v if v != '' else None) for k, v in d.items()}
            d['run_no'] = int(d['run_no'])
            rows.append(d)
    assert len(rows) == 400, len(rows)
    return rows

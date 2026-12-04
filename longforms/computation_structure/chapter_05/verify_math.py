"""Exhaustive checks for the displayed SAT and 3-colouring encoding."""
from itertools import product
import json
from pathlib import Path

def sat(v):
    a,b,c=v
    return (a or b) and ((not a) or c) and ((not b) or (not c))
assert sat((1,0,1)) and not sat((0,0,0)) and not sat((1,1,1))
truth_table=[{'assignment':list(v),'satisfies':bool(sat(v))} for v in product((0,1),repeat=3)]

def encoding(edges):
    clauses=[]
    for v in range(4):
        ids=[3*v+c+1 for c in range(3)]
        clauses.append(ids)
        clauses.extend([[-ids[a],-ids[b]] for a in range(3) for b in range(a+1,3)])
    for a,b in edges:
        clauses.extend([[-(3*a+c+1),-(3*b+c+1)] for c in range(3)])
    return clauses

def check(edges):
    cnf=encoding(edges);count=0
    for bits in product((0,1),repeat=12):
        formula=all(any(bool(bits[abs(l)-1])==(l>0) for l in clause) for clause in cnf)
        graph=all(sum(bits[v*3:v*3+3])==1 for v in range(4)) and all(not(bits[3*a+c] and bits[3*b+c]) for a,b in edges for c in range(3))
        assert formula==graph
        count+=formula
    assert len(cnf)==16+3*len(edges)
    return count
edges=[(0,1),(0,2),(1,2),(0,3),(1,3)]
assert check(edges)==6
assert check(edges+[(2,3)])==0
assert (9**3,2**9,25**3,2**25)==(729,512,15625,33554432)
here=Path(__file__).resolve().parent
d=json.loads((here/'timing.json').read_text(encoding='utf-8'))
assert len(d['sentences'])==36 and len(d['scenes'])==25
for key in ('sentences','scenes'):
    items=d[key];assert items[0]['start']==0 and items[-1]['end']==225
    assert all(a['end']==b['start'] for a,b in zip(items,items[1:]))
print('Verified: SAT truth table; all 4096 assignments for each of two graph encodings; arithmetic; exact 225-second timing.')

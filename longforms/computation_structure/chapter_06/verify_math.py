"""Exact educational computation checks, separate from the research proof."""
from itertools import product
from pathlib import Path
import json,numpy as np
from math_data import *
assert Z==10==sum(VALUES)
assert int(np.einsum('abc,acd,bcd->',T1,T2,T3,optimize=True))==Z
for bits,value in zip(ASSIGNMENTS,VALUES):
    a,b,c,d=bits
    assert int(T1[a,b,c]*T2[a,c,d]*T3[b,c,d])==value
assert np.count_nonzero(T1==0)==1 and T1[0,0,1]==0
# Ordinary pairwise tensor-network contraction with explicit equality tensors.
z_copy=int(np.einsum('ab,cd,efg,hi,ace,bfh,dgi->',delta(2),delta(2),delta(3),delta(2),T1,T2,T3,optimize=True))
assert z_copy==Z
rng=np.random.default_rng(6)
A=rng.integers(-3,4,(20,2));B=rng.integers(-3,4,(2,20));C=rng.integers(-3,4,(20,2))
assert np.array_equal((A@B)@C,A@(B@C))
assert ((A@B).size,(B@C).size)==(400,4)
assert (20*2*20+20*20*2,2*20*2+20*2*2)==(1600,160)
assert [(n*n,2**int(np.sqrt(n))) for n in [16,64,256]]==[(256,16),(4096,256),(65536,65536)]
here=Path(__file__).resolve().parent;d=json.loads((here/'timing.json').read_text(encoding='utf-8'))
ends=[8,11,17,22,31,39,43,48,55,61,67,70,78,84,91,99,109,117,121,130,138,145,151,155,164,173,180]
assert [s['end'] for s in d['sentences']]==ends
for key in ['sentences','scenes']:
    rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==180
    assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
source=Path('C:/Users/as042/.codex/attachments/0e0e1283-ff39-416d-a283-083cc38a2afd/붙여넣은 텍스트.txt')
if source.exists():
    quotes=[line[2:].strip() for line in source.read_text(encoding='utf-8-sig').splitlines() if line.startswith('> ')]
    assert quotes==[s['text'] for s in d['sentences']]
print('PASS: 16 assignments, 0/1 tensors, explicit copy tensors, sequential contraction Z=10, matrix-order counts, growth values, 27 exact endpoints.')

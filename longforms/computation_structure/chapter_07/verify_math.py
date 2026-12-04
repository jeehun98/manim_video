"""Verify displayed examples exactly; does not reverify the research proofs."""
from itertools import product,permutations
from pathlib import Path
from fractions import Fraction
import json
import sympy as sp
from math_data import *
a,b,c,d,x=sp.symbols('a b c d x')
assert sp.expand(a*c+a*d+b*c+b*d-(a+b)*(c+d))==0
for values in product(range(-2,3),repeat=4):
    a0,b0,c0,d0=values;assert a0*c0+a0*d0+b0*c0+b0*d0==(a0+b0)*(c0+d0)
assert [(u+v)*(w+z) for u,v,w,z in [(2,3,4,5),(3,3,4,5)]]==[45,54]
assert (4+3,2+1)==(7,3)
for step in gaussian_steps():assert determinant(step)==1
A=[[1,2],[3,4]];B=[[1,2],[0,-2]]
assert (determinant(A),determinant(B),permanent(A),permanent(B))==(-2,-2,10,-2)
assert [parity(p) for p in PERMS]==[1,-1,-1,1,1,-1]
assert sp.expand(sum(vnp_terms(x))-(4*x*x+4*x+1))==0
# Sum over 512 Boolean masks; invalid selections contribute zero.
matrix=[[1,2,3],[4,5,6],[7,8,9]]
terms=[]
for bits in product((0,1),repeat=9):
    mask=[list(bits[i*3:i*3+3]) for i in range(3)]
    terms.append(mask_contribution(matrix,mask))
assert sum(terms)==permanent(matrix)==450
assert sum(v!=0 for v in terms)==6
assert [math_factorial for math_factorial in [2,24,40320]]==[sp.factorial(n) for n in [2,4,8]]
here=Path(__file__).resolve().parent;data=json.loads((here/'timing.json').read_text(encoding='utf-8'))
ends=[6,11,15,21,28,35,41,47,55,60,65,73,81,86,91,96,102,110,114,121,127,138,142,148,156,165,173,180,190,197,200,207,213]
assert [s['end'] for s in data['sentences']]==ends
for key in ['sentences','scenes']:
    rows=data[key];assert rows[0]['start']==0 and rows[-1]['end']==213
    assert all(u['end']==v['start'] for u,v in zip(rows,rows[1:]))
source=Path('C:/Users/as042/.codex/attachments/e0ff3ed6-a8af-471f-9391-4034274290d0/붙여넣은 텍스트.txt')
if source.exists():assert [z[2:].strip() for z in source.read_text(encoding='utf-8-sig').splitlines() if z.startswith('> ')]==[z['text'] for z in data['sentences']]
print('PASS: circuit polynomial identity and 625 inputs; elimination determinants; permanent change; six permutation signs; VNP symbolic sum; all 512 Boolean masks; 33 exact endpoints.')

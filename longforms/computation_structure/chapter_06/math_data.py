"""Exact educational arrays; not the published subexponential algorithm."""
from itertools import product
import numpy as np
CLAUSES=((1,2,-3),(-1,3,4),(-2,-3,4))
AXES=((0,1,2),(0,2,3),(1,2,3))

def evaluate(clause,bits):
    return int(any(bool(bits[abs(l)-1])==(l>0) for l in clause))

def tensor(clause,axes):
    out=np.zeros((2,)*len(axes),dtype=np.int64)
    for bits in product((0,1),repeat=len(axes)):
        assignment=[0]*4
        for i,v in zip(axes,bits):assignment[i]=v
        out[bits]=evaluate(clause,assignment)
    return out
T1,T2,T3=[tensor(c,a) for c,a in zip(CLAUSES,AXES)]
ASSIGNMENTS=list(product((0,1),repeat=4))
VALUES=[int(all(evaluate(c,b) for c in CLAUSES)) for b in ASSIGNMENTS]
M=np.einsum('acd,bcd->abc',T2,T3)
Z=int(np.einsum('abc,abc->',T1,M))

def delta(degree):
    arr=np.zeros((2,)*degree,dtype=np.int64)
    arr[(0,)*degree]=arr[(1,)*degree]=1
    return arr

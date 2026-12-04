"""Exact values used on screen; independent of the research proof."""
from itertools import permutations,product
from fractions import Fraction
PERMS=list(permutations(range(3)))
def parity(p):
    return (-1)**sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))
def permanent(matrix):
    return sum(product_term(matrix,p) for p in permutations(range(len(matrix))))
def product_term(matrix,p):
    v=1
    for i,j in enumerate(p):v*=matrix[i][j]
    return v

def determinant(matrix):
    return sum(parity(p)*product_term(matrix,p) for p in permutations(range(len(matrix))))
def gaussian_steps():
    a=[[Fraction(x) for x in r] for r in [[1,2,1],[2,5,3],[3,8,6]]]
    out=[[[x for x in r] for r in a]]
    for target,source,k in [(1,0,2),(2,0,3),(2,1,2)]:
        a[target]=[x-k*y for x,y in zip(a[target],a[source])]
        out.append([[x for x in r] for r in a])
    return out

def vnp_terms(x):
    return [(x+a)*(x+b) for a,b in product((0,1),repeat=2)]

def mask_contribution(x,mask):
    n=len(x)
    if any(sum(r)!=1 for r in mask) or any(sum(mask[i][j] for i in range(n))!=1 for j in range(n)):return 0
    return product_term(x,tuple(row.index(1) for row in mask))

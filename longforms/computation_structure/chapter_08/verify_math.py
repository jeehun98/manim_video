"""Numerical quantum-state and exact number-theory checks for the visuals."""
from pathlib import Path
from fractions import Fraction
import json,math,numpy as np
from math_data import *
assert [pow(2,x,15) for x in range(16)]==[1,2,4,8]*4
assert [order(2,n) for n in (15,31,77)]==[4,5,30]
assert math.gcd(2,15)==1 and pow(2,2,15)!=14
assert [math.gcd(2**2+s,15) for s in (-1,1)]==[3,5]
H=np.array([[1,1],[1,-1]])/np.sqrt(2)
assert np.allclose(H@np.array([1,1])/np.sqrt(2),[1,0])
assert np.allclose(H@np.array([1,-1])/np.sqrt(2),[0,1])
for th,ph in [(np.pi/2,np.pi/4),(3*np.pi/4,190*np.pi/180)]:assert np.isclose(np.vdot(qubit(th,ph),qubit(th,ph)),1)
Q=16;F=np.exp(2j*np.pi*np.outer(np.arange(Q),np.arange(Q))/Q)/np.sqrt(Q)
assert np.allclose(F.conj().T@F,np.eye(Q))
joint=np.zeros((16,16),complex)
for x in range(16):joint[x,pow(2,x,15)]=.25
assert np.isclose(np.linalg.norm(joint),1)
# Reversible oracle XOR map is a permutation of all 256 basis states.
assert len({(x,y^pow(2,x,15)) for x in range(16) for y in range(16)})==256
for offset,value in enumerate([1,2,4,8]):
    p=float(sum(abs(joint[:,value])**2));assert np.isclose(p,.25)
    psi=joint[:,value]/np.sqrt(p);assert np.allclose(psi,conditional_state(offset=offset))
    expected=np.zeros(16);expected[::4]=.25
    assert np.allclose(abs(qft(psi))**2,expected)
psi=conditional_state();assert np.allclose(qft(psi),F@psi)
assert np.allclose(contributions(psi,1)[::4],[1,1j,-1,-1j]/np.array([8]*4))
assert np.isclose(sum(contributions(psi,1)),0)
assert np.isclose(sum(contributions(psi,4)),.5)
assert np.allclose(np.sum(abs(F@joint)**2,axis=1),expected)
for r in [2,8]:
    s=conditional_state(32,r);prob=abs(qft(s))**2;peaks=np.flatnonzero(prob>1e-10)
    assert np.all(np.diff(peaks)==32//r) and np.allclose(prob[peaks],1/r)
assert Fraction(4,16).denominator==4
# A single result need not yield the order: k=0 no information; k=8 gives denominator 2.
assert Fraction(8,16).denominator==2 and pow(2,2,15)!=1
here=Path(__file__).resolve().parent;d=json.loads((here/'timing.json').read_text(encoding='utf-8'))
ends=[8,12,19,29,36,40,44,49,57,63,70,73,80,86,93,98,105,108,114,122,130,135,143,151,156,163,170,181,188]
assert [s['end'] for s in d['sentences']]==ends
for key in ['scenes','sentences']:
    rows=d[key];assert rows[0]['start']==0 and rows[-1]['end']==188
    assert all(a['end']==b['start'] for a,b in zip(rows,rows[1:]))
p=Path('C:/Users/as042/.codex/attachments/30936a7d-bda9-43ac-9027-911d2410dd97/붙여넣은 텍스트.txt')
if p.exists():assert [x[2:].strip() for x in p.read_text(encoding='utf-8-sig').splitlines() if x.startswith('> ')]==[s['text'] for s in d['sentences']]
print('PASS: orders, GCD, H interference, state normalization, reversible oracle, unitary QFT, all conditional and marginal probabilities, Q32 period/peak spacing, exact 29 sentence endpoints.')

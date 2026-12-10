import numpy as np
X=np.array([[1.,-1.,0.,0.],[0.,0.,1.,-1.]])
BETA=5.
def softmax(a):
 z=np.exp(a-np.max(a));return z/z.sum()
def energy(q):return .5*np.dot(q,q)-np.logaddexp.reduce(BETA*(X.T@q))/BETA
def update(q):return X@softmax(BETA*(X.T@q))
def trajectory():
 qs=[np.array([.7,.4])]
 for _ in range(7):qs.append(update(qs[-1]))
 return qs
A=np.array([list(r) for r in ['0011100','0100010','1000001','1111111','1000001','1000001','1000001']],dtype=int).reshape(-1)*2-1
FLIPS=np.random.default_rng(17).choice(49,9,replace=False)
def recover():
 W=np.outer(A,A)/49;np.fill_diagonal(W,0);s=A.copy();s[FLIPS]*=-1;hist=[s.copy()];es=[-.5*s@W@s]
 for _ in range(5):
  changed=False
  for i in range(49):
   h=W[i]@s;v=1 if h>0 else -1 if h<0 else s[i]
   if v!=s[i]:s[i]=v;hist.append(s.copy());es.append(-.5*s@W@s);changed=True
  if not changed:break
 return hist,es
def e1(q,b):return .5*q*q-np.logaddexp(b*q,-b*q)/b+np.log(2)/b
def minimum(b):
 if b<=1:return 0.
 q=1.
 for _ in range(1500):q=np.tanh(b*q)
 return q

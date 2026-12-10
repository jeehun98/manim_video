import numpy as np
from scipy.linalg import expm
A=np.array([[-.8,.5],[.5,-.8]])
B=np.array([1.,0.])
TIMES=[1.,3.,5.]
def thermal(t,a=.5):return sum(np.exp(-a*(t-s)) for s in TIMES if t>=s)
def components(t):return [expm(A*(t-s))@B for s in TIMES if t>=s]
def discretize(delta):
 aug=np.zeros((3,3));aug[:2,:2]=A;aug[:2,2]=B
 m=expm(aug*delta);return m[:2,:2],m[:2,2]

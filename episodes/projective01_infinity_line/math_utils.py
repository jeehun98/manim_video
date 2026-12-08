import numpy as np

def direction(theta):return np.array([np.cos(theta),np.sin(theta),0.])
def disk(x,y):return np.array([x,y,0.])/np.sqrt(1+x*x+y*y)

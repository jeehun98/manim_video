"""State-vector data for the educational example, positive-sign QFT."""
import math,numpy as np

def order(a,n):
    if math.gcd(a,n)!=1:raise ValueError('Order requires coprime a,N')
    r=1;v=a%n
    while v!=1:r+=1;v=v*a%n
    return r

def conditional_state(Q=16,r=4,offset=0):
    s=np.zeros(Q,dtype=complex);s[offset::r]=1;s/=np.linalg.norm(s);return s

def qft(state):return np.fft.ifft(state)*np.sqrt(len(state))

def contributions(state,k):return state*np.exp(2j*np.pi*np.arange(len(state))*k/len(state))/np.sqrt(len(state))

def qubit(theta,phi):return np.array([math.cos(theta/2),np.exp(1j*phi)*math.sin(theta/2)])

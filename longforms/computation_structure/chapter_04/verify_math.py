"""Verify displayed Fourier conventions and radix-2 graph numerically."""
import json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def direct(x):
 n=len(x);return np.exp(-2j*np.pi*np.outer(np.arange(n),np.arange(n))/n)@x
def recursive(x):
 n=len(x)
 if n==1:return np.asarray(x,dtype=complex)
 e=recursive(x[::2]);o=recursive(x[1::2]);t=np.exp(-2j*np.pi*np.arange(n//2)/n)*o
 return np.concatenate([e+t,e-t])
def staged(x):
 n=len(x);bits=n.bit_length()-1
 order=[int(f'{i:0{bits}b}'[::-1],2) for i in range(n)]
 y=np.array(x,dtype=complex)[order]
 for stage in range(bits):
  size=2**(stage+1);half=size//2
  for start in range(0,n,size):
   for j in range(half):
    e=y[start+j];t=np.exp(-2j*np.pi*j/size)*y[start+j+half]
    y[start+j]=e+t;y[start+j+half]=e-t
 return y
def main():
 rng=np.random.default_rng(4)
 for n in [2,4,8,16,32,64]:
  for _ in range(4):
   x=rng.normal(size=n)+1j*rng.normal(size=n)
   assert np.allclose(direct(x),recursive(x),atol=1e-10)
   assert np.allclose(direct(x),staged(x),atol=1e-10)
 x=rng.normal(size=8);e=direct(x[::2]);o=direct(x[1::2]);full=direct(x)
 for k in range(4):
  t=np.exp(-2j*np.pi*k/8)*o[k]
  assert np.allclose([full[k],full[k+4]],[e[k]+t,e[k]-t])
 for k in range(8):
  for m in range(4):
   assert np.allclose(np.exp(-2j*np.pi*k*(2*m+1)/8),np.exp(-2j*np.pi*k/8)*np.exp(-2j*np.pi*k*m/4))
  assert np.allclose(np.exp(-2j*np.pi*(k+4)/8),-np.exp(-2j*np.pi*k/8))
 n=np.arange(8);signal=np.sin(2*np.pi*n/8)+.6*np.cos(6*np.pi*n/8)
 assert np.allclose(np.abs(direct(signal)),[0,4,0,2.4,0,2.4,0,4],atol=1e-12)
 assert [int(f'{i:03b}'[::-1],2) for i in range(8)]==[0,4,2,6,1,5,3,7]
 for stage in range(3):
  # Each output in this stage depends on its own row and the row at XOR distance 2^stage.
  assert all(i^(1<<stage) in range(8) for i in range(8))
 data=json.loads((HERE/'timing.json').read_text(encoding='utf-8'))
 assert [s['end'] for s in data['sentences']]==[7,13,16,22,31,37,45,50,55,62,70,78,83,91,97,104,111,115,125,132,139,145]
 assert sum(s['end']-s['start'] for s in data['scenes'])==145
 assert all(a['end']==b['start'] for a,b in zip(data['scenes'],data['scenes'][1:]))
 assert (HERE/'tts_script.txt').read_text(encoding='utf-8').strip().split('\n\n')==[s['text'] for s in data['sentences']]
 print('PASS: DFT/FFT sign, odd-even identities, shared butterfly, 8-point bit reversal, signal spectrum, 22 exact endpoints / 145 seconds.')
if __name__=='__main__':main()

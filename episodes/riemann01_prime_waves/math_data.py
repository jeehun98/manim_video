"""Exact arithmetic weights and precomputed symmetric zero sums; no fitted waves."""
import sys
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]))
from episodes.discover03_prime_waves.data import prime_weights,pair_wave,correction
GAMMAS=np.load(HERE/'zeta_gammas.npy')
PRIMES,WEIGHTS,PSI=prime_weights(1000)
def prepare():
 x=np.linspace(2,40,12000)
 waves=np.array([pair_wave(x,g) for g in GAMMAS])
 cumulative=np.cumsum(waves,axis=0)
 np.savez_compressed(HERE/'waves.npz',x=x,**{f'n{n}':correction(x)+cumulative[n-1] for n in [1,2,3,5,10,20,50,100,200,500]})
if __name__=='__main__':prepare()

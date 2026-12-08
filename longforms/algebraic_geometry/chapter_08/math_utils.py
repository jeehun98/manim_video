PRIMES=[2,3,5,7,11,13]
def contains(n,p):return n==0 if p==0 else n%p==0
def closed(n):return [p for p in [0]+PRIMES if contains(n,p)]

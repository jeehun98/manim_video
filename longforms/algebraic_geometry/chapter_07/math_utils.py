"""Affine group law on y^2=x^3-x+1 over F5; None denotes infinity."""

def ec_add(P, Q, modulus=5, a=-1):
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2 and (y1+y2) % modulus == 0:
        return None
    if P == Q:
        m = (3*x1*x1+a) * pow(2*y1, -1, modulus) % modulus
    else:
        m = (y2-y1) * pow((x2-x1) % modulus, -1, modulus) % modulus
    x3 = (m*m-x1-x2) % modulus
    y3 = (m*(x1-x3)-y1) % modulus
    return x3, y3


def scalar_mul(n,P,modulus=5):
    if n<0:return scalar_mul(-n,None if P is None else (P[0],-P[1]%modulus),modulus)
    result=None
    while n:
        if n&1:result=ec_add(result,P,modulus)
        n>>=1
        if n:P=ec_add(P,P,modulus)
    return result

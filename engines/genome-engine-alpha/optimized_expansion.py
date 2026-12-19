"""Separate optimized candidates; preserve baseline."""
from math import lcm
from exact_math_hardened import poly
import math_expansion as baseline
def integer_roots(p,bound=100):
    p=poly(p)
    if not p:raise ValueError("zero polynomial")
    if type(bound) is not int or not 0<=bound<=1000:raise ValueError("bound")
    d=lcm(*(v.denominator for v in p));a=[int(v*d) for v in p]
    def evaluate(x):
        y=0
        for c in reversed(a):y=y*x+c
        return y
    return [x for x in range(-bound,bound+1) if evaluate(x)==0]

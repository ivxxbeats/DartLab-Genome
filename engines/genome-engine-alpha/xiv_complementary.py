"""Bounded complementary candidates, independent implementations of XIV-F1 capabilities."""
from fractions import Fraction as F
def bargaining(total,a,b,w):
    total,a,b,w=map(F,(total,a,b,w))
    s=total-a-b
    if s<0 or not 0<=w<=1:raise ValueError("infeasible")
    return [str(a+w*s),str(b+(1-w)*s)]
def pure_minimax(matrix):
    if not 1<=len(matrix)<=32 or not 1<=len(matrix[0])<=32 or any(len(r)!=len(matrix[0]) for r in matrix):raise ValueError("shape")
    a=[list(map(F,r)) for r in matrix]
    lo=max(map(min,a));hi=min(map(max,zip(*a)))
    return dict(lower=str(lo),upper=str(hi),saddle=lo==hi)
def confusion(actual,predicted):
    if not 1<=len(actual)==len(predicted)<=100000 or any(x not in (0,1) for x in actual+predicted):raise ValueError("binary arrays")
    counts=[0]*4
    for a,b in zip(actual,predicted):counts[2*a+b]+=1
    return dict(tn=counts[0],fp=counts[1],fn=counts[2],tp=counts[3])

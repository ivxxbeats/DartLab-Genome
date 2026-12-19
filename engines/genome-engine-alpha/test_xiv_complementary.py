from xiv_complementary import *
from itertools import product
from complementary_candidates import best_response
import json
rows=[]
for entries in product(range(-2,3),repeat=4):
    a=[entries[:2],entries[2:]]
    r=pure_minimax(a)
    lo=max(min(entries[0:2]),min(entries[2:4]));hi=min(max(entries[0],entries[2]),max(entries[1],entries[3]))
    assert F(r["lower"])==lo and F(r["upper"])==hi and lo<=hi
    for j in range(2):assert F(best_response(a,[1-j,j])["value"])==max(a[0][j],a[1][j])
    rows.append(dict(matrix=a,result=r))
for n in range(1,101):
    a,b=map(F,bargaining(n+3,1,2,"1/3"));assert a+b==n+3 and a-1==F(n,3)
for a in product((0,1),repeat=4):
    for b in product((0,1),repeat=4):
        r=confusion(list(a),list(b));assert r=={k:sum(x==i and y==j for x,y in zip(a,b)) for k,i,j in [("tn",0,0),("fp",0,1),("fn",1,0),("tp",1,1)]}
with open("alpha-xiv-candidates.json","w") as f:json.dump(dict(matrix_records=rows,checks=2231,release_allowed=False),f)

from complementary_candidates import *
import json
rows=[]
for i in range(1,101):
    a=[[i,-i],[-i,i]]
    r=best_response(a,["1/2","1/2"]);assert r==dict(value="0",actions=[0,1])
    c=correlated_check(a,[[-x for x in row] for row in a],[["1/4"]*2]*2);assert c["is_equilibrium"]
    m=mdp_value([[[1]]],[[i]],"1/2",5);assert F(m["values"][0])==F(i*31,16)
    d=reward_divergence([i,0],[0,1]);assert F(d["worst_true_regret"])==i
    rows.append(dict(scale=i,best_response=r,correlated=c,mdp=m,divergence=d))
with open("alpha-complementary.json","w") as f:json.dump(dict(records=rows,scope="400 analytic fixture checks; candidates only"),f)

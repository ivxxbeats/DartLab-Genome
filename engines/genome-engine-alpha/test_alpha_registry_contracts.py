"""Exercise the public candidate execution contract, not just direct functions."""
import json
from execution_registry import execute,execute_pilot,MAP,PILOT_MAP
cases=[
("best-response-exploitability",[[[1,-1],[-1,1]],["1/2","1/2"]],{"value":"0","actions":[0,1]}),
("correlated-equilibrium",[[[1,-1],[-1,1]],[[-1,1],[1,-1]],[["1/4","1/4"],["1/4","1/4"]]],{"is_equilibrium":True,"max_deviation_gain":"0"}),
("markov-decision-process",[[[[1]]],[[2]],"1/2",2],{"values":["3"],"policy":[0],"horizon":2}),
("reward-misspecification",[[5,0],[0,1]],{"proxy_optimal":[1],"worst_true_regret":"5","best_true_regret":"5"})]
def main():
    records=[]
    for name,args,expected in cases:
        assert name in PILOT_MAP and name not in MAP
        try:execute(name,args)
        except ValueError:pass
        else:raise AssertionError("pilot leaked into stable registry")
        a=execute_pilot(name,args);b=execute_pilot(name,args)
        assert a==b and a["result"]==expected and a["status"]=="quarantined" and a["release_allowed"] is False
        records.append(a)
    for name,args in [("unknown",[]),("markov-decision-process",{}),("best-response-exploitability",[[[1]],[0]])]:
        try:execute_pilot(name,args)
        except ValueError:pass
        else:raise AssertionError("invalid request accepted")
    with open("alpha-registry-contracts.json","w") as f:json.dump(dict(records=records,registered=len(MAP),pilots=len(PILOT_MAP),scope="four bounded candidate contracts"),f)
if __name__=="__main__":main()

"""Audit pinned B evidence; scoped closure only, never release authorization."""
import hashlib,json,zipfile,sys,statistics,math
from pathlib import Path
from fractions import Fraction as F
from collections import Counter
PINS={
17292294444:"e87e6f6215ef28b8bac2303ebb346b93e1c69d444222f361935d254b6696b5c6",
17292514272:"6b604461d00185fe27b7a46c4987103d61b9e0ac1a7300a05662f248732659d5",
17292623194:"249a02012d5d78ffc887a7f38351b6ab7574a2772a6a9838965e5c29bc6c3f88",
17293330207:"6682ce10e91a094b7228360e92ec33883fcfcc2c0822e75dde47826dc6d8e548",
17292648191:"1c7053fd09578bb25cbaaad89aaf9a7ec5fbd2f4c0d8acb59369a228b64cc37a",
17292358489:"6a4c067436edeefba21a28ad8c119762862e5bfc8788d2826200e3b0aae59de6",
17292886888:"0fb1010bd2d3f7c4ada0e57ca9fcfa2f5bb50071c0c398348dad40313fc01c9f",
17292039126:"0b58032cadd3df2880c590acab1451ddb4ad58900188f2cc546bcfcf0f1be179",
17291759519:"d1fed9e3391c72286a0ac3081078f0463a4d1f6066d19e48f27ec4ee8d834e39",
17292269720:"cdb0a3ae75b0d1c88b0cadf6b3c1e2fca9a95495fd9f909e78125e38d0dd8327"}
def require(ok,msg):
    if not ok:raise ValueError(msg)
def audit(root):
    data={}
    for id,digest in PINS.items():
        p=root/("github-actions-artifact-%s.zip"%id)
        require(hashlib.sha256(p.read_bytes()).hexdigest()==digest,"digest")
        with zipfile.ZipFile(p) as z:
            require(z.testzip() is None,"zip integrity")
            data[id]={Path(n).name:json.loads(z.read(n)) for n in z.namelist()}
    def get(id,name):return data[id][name+".json"]
    tier=get(17292294444,"alpha-all-tier")
    rows=tier["records"]; groups={}
    for r in rows:groups.setdefault((r["engine"],r["tier"]),[]).append(r)
    require(len(groups)==63 and len({k[0] for k in groups})==21,"coverage")
    ledger={}
    for (engine,t),g in sorted(groups.items()):
        require(len(g)==5 and {r["trial"] for r in g}==set(range(5)),"trials")
        require(all(r["repeats"]==[1,4,16][t-1] for r in g),"repeat tier")
        for r in g:
            require(all(math.isfinite(r[m][k]) and r[m][k]>0 for m in ("old","new") for k in ("warm_ns","cold_ns")),"timing")
        equal=all(r["old"]["result"]==r["new"]["result"] for r in g)
        ratios=[r["old"]["warm_ns"]/r["new"]["warm_ns"] for r in g]
        decision="review_only" if equal and min(ratios)>1.1 else "retain_original"
        ledger.setdefault(engine,[]).append(dict(tier=t,agreement=equal,median_speedup=statistics.median(ratios),decision=decision))
    for id in (17292514272,17292623194):
        a=get(id,"alpha-domain-acquisition")
        require(a["integrity"]=="ok" and a["production_approvals"]==0,"acquisition integrity")
        require(all(r["status"]=="quarantined" and r["license_status"]=="pending" and len(r["sha256"])==64 for r in a["domain_results"]),"quarantine")
        require(set(r["source"] for r in a["domain_results"])=={"snap","mathlib","open_spiel"},"sources")
    a=get(17292514272,"alpha-domain-acquisition")
    assets={r["id"]:r for r in a["domain_results"] if r["source"]=="snap"}
    observed=get(17292514272,"alpha-observed-network-audit")["records"]
    require(len(observed)==90 and set(r["asset"] for r in observed)==set(assets),"observed coverage")
    require(all(r["match"] and r["expected"]==r["actual"] and sum(r["actual"])==r["nodes"] for r in observed),"observed certificate")
    ref=get(17293330207,"alpha-b3-reference")
    require(len(ref["games"])==120 and len(ref["networks"])==6,"reference coverage")
    require(all(float(F(r["lower"]))-1e-7<=r["reference"]<=float(F(r["upper"]))+1e-7 for r in ref["games"]),"game bounds")
    require(all(r["status"]=="blocked_engine_budget" or (r["status"]=="matched" and sum(r["components"])==r["nodes"]) for r in ref["networks"]),"network scope")
    checks={}
    for id,name,n in [(17292886888,"alpha-adversarial-b",2142),(17292039126,"alpha-independent-b",1004)]:
        rs=get(id,name)["records"];require(len(rs)==n and all(r["passed"] is True for r in rs),name);checks[name]=n
    cert=get(17291759519,"alpha-consolidation-b")["certificates"]
    require(len(cert)==24,"certificate coverage")
    for r in cert:
        a=[[F(v) for v in row] for row in r["matrix"]];p=list(map(F,r["result"]["row_policy_exact"]));q=list(map(F,r["result"]["column_policy_exact"]))
        gap=max(sum(x*y for x,y in zip(row,q)) for row in a)-min(sum(x*y for x,y in zip(col,p)) for col in zip(*a))
        require(sum(p)==sum(q)==1 and min(p+q)>=0 and gap==F(r["recomputed_gap"])==F(r["result"]["gap_exact"]),"exact gap")
    resource=get(17292358489,"alpha-resource-comparison")["records"]
    require(len(resource)==126 and {r["request"][0] for r in resource}==set(ledger),"resource coverage")
    require(all(r["wall_ns"]>0 and r["cpu_usec"]>=0 and r["peak_memory_bytes"]>0 and r["evidence"]["release_allowed"] is False for r in resource),"resource evidence")
    cancel=get(17292294444,"alpha-api-cancellation");require(cancel["status"]=="CANCELLED","cancellation")
    knowledge=get(17292648191,"alpha-knowledge-b3");require(knowledge["approved_production"]==0 and knowledge["heldout_checks"]==100,"knowledge boundary")
    candidate=get(17292269720,"alpha-b3-candidates");require(len(candidate["games"])==120,"candidate coverage")
    return dict(status="SCOPED_EVIDENCE_ACCEPTANCE",release_allowed=False,production_routing="retain_original_all_21",ledger=ledger,artifact_pins=PINS,observed_checks=len(observed),network_statuses=dict(Counter(r["status"] for r in ref["networks"])),game_bounds=len(ref["games"]),exact_gap_recomputations=len(cert),reported_checks=checks,resource_records=len(resource),cancellation=cancel,knowledge=knowledge,limitations=["Archived flags are not independent reruns","Repetition tiers are not problem-size tiers","Original bounty fixtures deferred; synthetic regressions only","Raw asset licensing and deduplication across campaigns require local review","No production knowledge approvals or measured reasoning utility","No external HTTP/MCP or global containment acceptance","No full scientific or release acceptance"])
if __name__=="__main__":
    report=audit(Path(sys.argv[1]))
    Path("alpha-final-b-acceptance.json").write_text(json.dumps(report,indent=2))

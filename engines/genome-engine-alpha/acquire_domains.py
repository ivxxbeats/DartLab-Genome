"""Bounded real-source campaign. Raw bytes stay local; report is safe to export."""
import hashlib,json,sqlite3,urllib.request,datetime,sys,gzip,io,re
from acquisition_pipeline import stage,NoRedirect,inventory
from acquire_world_bank import run as world_bank
def fetch(url,cap=8*1024**2):
    with urllib.request.build_opener(NoRedirect()).open(urllib.request.Request(url,headers={"User-Agent":"GenomeAlpha/0.2"}),timeout=20) as r:
        b=r.read(cap+1)
    if len(b)>cap:raise ValueError("download cap")
    return b
def campaign(path):
    wb=world_bank(path)
    db=sqlite3.connect(path);results=[]
    specs=[("snap","https://snap.stanford.edu/data/"+name+".txt.gz","observational",["graph-connectivity"],"https://snap.stanford.edu/data/") for name in ("email-Eu-core","facebook_combined","ca-GrQc","ca-HepTh","p2p-Gnutella08","wiki-Vote")]
    for source,repo,ref,files,engine in [
      ("mathlib","leanprover-community/mathlib4","master",["Mathlib/Data/Nat/GCD/Basic.lean","Mathlib/Algebra/Polynomial/Derivative.lean","Mathlib/LinearAlgebra/Matrix/Determinant/Basic.lean"],"math-bezout"),
      ("open_spiel","google-deepmind/open_spiel","master",["open_spiel/games/matrix_games/matrix_games.cc","open_spiel/algorithms/cfr.cc","open_spiel/algorithms/best_response.cc"],"ai-regret-matching")]:
        try:
            info=json.loads(fetch("https://api.github.com/repos/"+repo+"/commits/"+ref,1024**2))
            sha=info["sha"]
            if not re.fullmatch("[0-9a-f]{40}",sha):raise ValueError("commit")
            for f in files:
                mapping={"Mathlib/Algebra/Polynomial/Derivative.lean":"math-polynomial-derivative","Mathlib/LinearAlgebra/Matrix/Determinant/Basic.lean":"math-exact-determinant"}
                specs.append((source,"https://raw.githubusercontent.com/"+repo+"/"+sha+"/"+f,"formal" if source=="mathlib" else "constructed_benchmark",[mapping.get(f,engine)],"https://github.com/"+repo+"/blob/"+sha+"/LICENSE"))
        except Exception as e:results.append(dict(source=source,status="failed",error=str(e)[:200]))
    for source,url,kind,engines,license_url in specs:
        try:
            raw=fetch(url);metrics={}
            if source=="snap":
                with gzip.GzipFile(fileobj=io.BytesIO(raw)) as f:plain=f.read(64*1024**2+1)
                if len(plain)>64*1024**2:raise ValueError("decompression cap")
                edges=set();nodes=set()
                for line in plain.decode().splitlines():
                    if not line.strip() or line.startswith("#"):continue
                    a,b=map(int,line.split());edges.add((a,b));nodes.update((a,b))
                if not edges:raise ValueError("empty graph")
                metrics=dict(distinct_directed_pairs=len(edges),nodes=len(nodes))
            else:
                s=raw.decode();metrics=dict(source_lines=len(s.splitlines()),declaration_candidates=len(re.findall(r"(?m)^\s*(?:theorem|lemma)\s+",s)) if source=="mathlib" else 0)
                if not s.strip():raise ValueError("empty source")
            digest=hashlib.sha256(raw).hexdigest()
            m=dict(source=source,url=url,license="REVIEW_REQUIRED",license_url=license_url,attribution=source,classification=kind,engine_ids=engines,version=url.split("/")[5] if source!="snap" else digest,sha256=digest,hash_basis="first_seen",retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat())
            key=stage(db,m,raw);results.append(dict(source=source,url=url,status="quarantined",id=key,sha256=digest,metrics=metrics,license_status="pending"))
        except Exception as e:results.append(dict(source=source,url=url,status="failed",error=str(e)[:200]))
    report=dict(world_bank=wb,domain_results=results,inventory=inventory(db),production_approvals=0,integrity=db.execute("PRAGMA integrity_check").fetchone()[0]);db.close();return report
if __name__=="__main__":
    report=campaign(sys.argv[1])
    with open("alpha-domain-acquisition.json","w") as f:json.dump(report,f,indent=2)
    assert report["integrity"]=="ok"
    assert all(any(r["source"]==s and r["status"]=="quarantined" for r in report["domain_results"]) for s in ("snap","mathlib","open_spiel"))

"""Private XIV-F1 source staging. Never execute archive code or publish it."""
import ast,hashlib,json,zipfile
from pathlib import Path
SOURCES={
 "cercl_domain_engines.py":["bandit"],
 "cercl_expansion.py":["bargaining","qlearn"],
 "cercl_more.py":["minimax","confusion"],
 "genome_flagship.py":["game","ai","math_groebner"],
 "research/ai_behavioral/lab.py":["learn","objective"],
 "research/game_theory/lab.py":["equilibria","auction","tournament"],
 "research/mathematical_discovery/lab.py":["recurrence","polynomial"]}
def stage(archive,destination):
    dest=Path(destination)
    dest.mkdir(parents=True,exist_ok=False)
    report=[]
    with zipfile.ZipFile(archive) as z:
        if len(z.namelist())!=len(set(z.namelist())):raise ValueError("duplicate paths")
        for name,functions in SOURCES.items():
            info=z.getinfo("DartLabs-Genome/"+name)
            if info.file_size>1024**2:raise ValueError("source size")
            raw=z.read(info);tree=ast.parse(raw)
            found={n.name for n in tree.body if isinstance(n,ast.FunctionDef)}
            if not set(functions)<=found:raise ValueError("source mismatch")
            target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
            report.append(dict(path=name,sha256=hashlib.sha256(raw).hexdigest(),functions=functions))
    return dict(sources=report,status="private_staged_dependency_review_pending",release_allowed=False)

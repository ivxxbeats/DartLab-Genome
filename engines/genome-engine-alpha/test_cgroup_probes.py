"""Controlled cgroup probes, no arbitrary user code."""
import os,sys,time,json,subprocess,uuid
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
base=Path("/sys/fs/cgroup")
rows=[]
def probe(kind):
    g=base/("alpha-test-"+uuid.uuid4().hex)
    g.mkdir()
    p=None
    try:
        for k,v in {"memory.max":96*1024**2,"memory.swap.max":0,"pids.max":16,"cpu.max":"100000 100000"}.items():(g/k).write_text(str(v))
        scripts={"memory":"a=bytearray(64*1024**2); time.sleep(10)","cpu":"while True: pass","timeout":"time.sleep(10)","cancel":"time.sleep(10)"}
        child="import time; "+scripts[kind] if kind!="cpu" else scripts[kind]
        # Both descendants individually below memory cap, jointly above it.
        script="import subprocess,sys,time; ps=[subprocess.Popen([sys.executable,'-c',"+repr(child)+"]) for _ in range(2)]; time.sleep(10)"
        def join():(g/"cgroup.procs").write_text(str(os.getpid()))
        p=subprocess.Popen([sys.executable,"-c",script],preexec_fn=join)
        start=time.monotonic();reason=None;usage=0
        while time.monotonic()-start<5:
            usage=int(dict(x.split() for x in (g/"cpu.stat").read_text().splitlines())["usage_usec"])
            events=dict(x.split() for x in (g/"memory.events").read_text().splitlines())
            if kind=="memory" and int(events["oom_kill"])>0:reason="MEMORY_LIMIT";break
            if kind=="cpu" and usage>=300000:reason="CPU_LIMIT";break
            if kind in ("timeout","cancel") and time.monotonic()-start>=.5:reason=kind.upper();break
            time.sleep(.01)
        (g/"cgroup.kill").write_text("1");p.wait(timeout=5)
        for _ in range(100):
            if not (g/"cgroup.procs").read_text().strip():break
            time.sleep(.01)
        empty=not (g/"cgroup.procs").read_text().strip()
        expected={"memory":"MEMORY_LIMIT","cpu":"CPU_LIMIT","timeout":"TIMEOUT","cancel":"CANCEL"}[kind]
        return dict(kind=kind,reason=reason,cpu_usec=usage,empty=empty,passed=empty and reason==expected)
    finally:
        (g/"cgroup.kill").write_text("1")
        if p:p.wait()
        g.rmdir()
if __name__=="__main__":
    for kind in ("memory","cpu","timeout","cancel"):rows.append(probe(kind))
    with ThreadPoolExecutor(2) as pool:rows.extend(pool.map(probe,["cpu","timeout"]))
    with open("alpha-cgroup-probes.json","w") as f:json.dump(rows,f)
    assert all(r["passed"] for r in rows)

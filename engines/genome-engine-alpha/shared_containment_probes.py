"""Controlled shared-cgroup acceptance probes; trusted workloads only."""
import os,sys,time,subprocess,uuid,json
from pathlib import Path
ROOT=Path("/sys/fs/cgroup")
def probe(kind):
    g=ROOT/("alpha-shared-"+uuid.uuid4().hex);g.mkdir();ps=[]
    def stat(file):return dict(x.split() for x in (g/file).read_text().splitlines())
    try:
        for k,v in {"memory.max":96*1024**2,"memory.swap.max":0,"pids.max":16,"cpu.max":"100000 100000"}.items():(g/k).write_text(str(v))
        def join():(g/"cgroup.procs").write_text(str(os.getpid()))
        workload="import time; x=bytearray(64*1024**2); time.sleep(10)" if kind=="memory" else "while True: pass"
        for _ in range(2):ps.append(subprocess.Popen([sys.executable,"-c",workload],preexec_fn=join))
        start=time.monotonic();reason=None
        while time.monotonic()-start<5:
            cpu=int(stat("cpu.stat")["usage_usec"]);elapsed=time.monotonic()-start
            if int(stat("memory.events").get("oom_kill",0)):reason="memory";break
            if kind=="cpu" and cpu>=300000:reason="cpu";break
            if kind in ("timeout","cancel") and elapsed>=.3:reason=kind;break
            time.sleep(.005)
        (g/"cgroup.kill").write_text("1")
        for p in ps:p.wait(timeout=5)
        deadline=time.monotonic()+2
        while (g/"cgroup.procs").read_text().strip() and time.monotonic()<deadline:time.sleep(.01)
        empty=not (g/"cgroup.procs").read_text().strip()
        return dict(kind=kind,reason=reason,passed=reason==kind and empty,cpu_usec=int(stat("cpu.stat")["usage_usec"]),peak_memory_bytes=int((g/"memory.peak").read_text()),empty=empty,returncodes=[p.returncode for p in ps])
    finally:
        (g/"cgroup.kill").write_text("1")
        for p in ps:p.wait()
        g.rmdir()
if __name__=="__main__":
    rows=[probe(k) for k in ("memory","cpu","timeout","cancel") for _ in range(3)]
    with open("alpha-shared-containment.json","w") as f:json.dump(dict(records=rows,scope="controlled shared group probes; cancellation simulated by timed trigger; not production integration"),f)
    assert all(r["passed"] for r in rows)

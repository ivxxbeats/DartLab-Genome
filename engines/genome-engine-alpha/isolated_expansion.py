"""Linux CI containment for trusted registered calls, not an untrusted-code sandbox."""
import os,signal,subprocess,sys,json,resource
def limits():
    resource.setrlimit(resource.RLIMIT_AS,(512*1024**2,)*2)
    resource.setrlimit(resource.RLIMIT_CPU,(5,6))
def run(args,timeout=10):
    p=subprocess.Popen([sys.executable,__file__,"worker"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True,preexec_fn=limits)
    try:
        out,err=p.communicate(json.dumps(args).encode(),timeout=timeout)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid,signal.SIGKILL);p.communicate();return {"status":"TIMEOUT"}
    return {"status":"OK","result":json.loads(out)} if p.returncode==0 else {"status":"FAILED","returncode":p.returncode}
if __name__=="__main__":
    import math_expansion as E
    from fractions import Fraction
    name,args=json.load(sys.stdin)
    if name not in {"congruence","integer_roots","recurrence","interpolate","horn","dpll","assignment"}:raise ValueError("not registered")
    print(json.dumps(getattr(E,name)(*args),default=str))

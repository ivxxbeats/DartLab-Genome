import os,sys,subprocess,hashlib,json
from pathlib import Path

def run():
 results=[]
 for seed in ('0','1','42','12345'):
  p=subprocess.run([sys.executable,'examples.py'],cwd=Path(__file__).parent,env=dict(os.environ,PYTHONHASHSEED=seed),capture_output=True,check=True,timeout=60)
  canonical=json.dumps(json.loads(p.stdout),sort_keys=True,allow_nan=False).encode()
  results.append(dict(seed=seed,sha256=hashlib.sha256(canonical).hexdigest()))
 return dict(scope='fresh processes, same machine and interpreter, six smoke examples',runs=results,pass_replay=len({r['sha256'] for r in results})==1)
if __name__=='__main__':
 r=run();print(json.dumps(r,indent=2));sys.exit(not r['pass_replay'])

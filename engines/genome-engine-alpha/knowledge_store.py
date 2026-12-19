"""Bounded exact reference corpus; generated cases are not novel discoveries."""
import sqlite3,json,hashlib,math
from fractions import Fraction as F
from collections import Counter
def canonical(x):return json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(x):return hashlib.sha256(canonical(x).encode()).hexdigest()
SPECS={"math":4000,"network":2000,"game":2000,"statistics":1000,"negative":500,"benchmark":500}
ENGINES={"math":"math-bezout","network":"graph-connectivity","game":"pure-nash","statistics":"queue-mm1","negative":"queue-mm1","benchmark":"math-exact-determinant"}
def generate(kind,i):
    a=i+2;b=2*i+3
    if kind=="math":return [a,b],math.gcd(a,b)
    if kind=="network":return [a%128+2,i],1 if i%2==0 else 2
    if kind=="game":return [a,b],[[1,1]]
    if kind=="statistics":return [a,b],str(F(1,b-a))
    if kind=="negative":return [a,a], "ABSTAIN"
    if kind=="benchmark":return [a,b],a*b-1
def verify(kind,args,value):
    a,b=args
    if kind=="math":
        x,y=a,b
        while y:x,y=y,x%y
        return x==value
    if kind=="network":
        edges=[(j,j+1) for j in range(a-1) if b%2==0 or j!=0]
        unseen=set(range(a));count=0
        while unseen:
            count+=1;todo=[unseen.pop()]
            while todo:
                u=todo.pop()
                for v,w in edges:
                    t=w if v==u else v if w==u else -1
                    if t in unseen:unseen.remove(t);todo.append(t)
        return count==value
    if kind=="game":
        m=[[0,0],[0,a]];n=[[0,0],[0,b]]
        # Strict equilibria only; ties excluded.
        return value==[[i,j] for i in range(2) for j in range(2) if m[i][j]>m[1-i][j] and n[i][j]>n[i][1-j]]
    if kind=="statistics":return F(value)*(b-a)==1 and 0<=a<b
    if kind=="negative":return a>=b and value=="ABSTAIN"
    if kind=="benchmark":return value==sum((a*b,-1))
    return False
class Store:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.executescript("""CREATE TABLE IF NOT EXISTS records(id TEXT PRIMARY KEY,engine TEXT,kind TEXT,payload TEXT,status TEXT,review TEXT);
        CREATE INDEX IF NOT EXISTS lookup ON records(engine,kind,status);
        CREATE TABLE IF NOT EXISTS deps(child TEXT,parent TEXT,PRIMARY KEY(child,parent));
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,id TEXT,event TEXT,detail TEXT);""")
    def seed(self):
        with self.db:
            for kind,count in SPECS.items():
                for i in range(count):
                    args,value=generate(kind,i)
                    p=dict(kind=kind,index=i,engine=ENGINES[kind],inputs=args,value=value,classification="bounded_computational_reference",license="Apache-2.0",source="independently authored synthetic reference generator",version=1,scope="exact fixture only; no empirical or general theorem claim")
                    key=digest(p)
                    self.db.execute("INSERT OR IGNORE INTO records VALUES(?,?,?,?,?,?)",(key,p["engine"],kind,canonical(p),"quarantined",None))
                    if verify(kind,args,value):
                        self.db.execute("UPDATE records SET status='machine_checked' WHERE id=? AND status='quarantined'",(key,))
    def approve(self,key,review):
        if not isinstance(review,str) or not review.strip():raise ValueError("review required")
        with self.db:
            row=self.db.execute("SELECT status FROM records WHERE id=?",(key,)).fetchone()
            if not row or row[0]!="machine_checked":raise ValueError("not eligible")
            if self.db.execute("SELECT 1 FROM deps JOIN records ON parent=id WHERE child=? AND status!='approved'",(key,)).fetchone():raise ValueError("dependency not approved")
            self.db.execute("UPDATE records SET status='approved',review=? WHERE id=?",(review,key))
            self.db.execute("INSERT INTO events(id,event,detail) VALUES(?,?,?)",(key,"approved",review))
    def link(self,child,parent):
        with self.db:
            if child==parent or self.db.execute("SELECT count(*) FROM records WHERE id IN (?,?)",(child,parent)).fetchone()[0]!=2:raise ValueError("invalid dependency")
            if self.db.execute("WITH RECURSIVE ancestors(x) AS (SELECT parent FROM deps WHERE child=? UNION SELECT parent FROM deps JOIN ancestors ON child=x) SELECT 1 FROM ancestors WHERE x=?",(parent,child)).fetchone():raise ValueError("cycle")
            if self.db.execute("SELECT status FROM records WHERE id=?",(child,)).fetchone()[0]=="approved":raise ValueError("approved dependencies immutable")
            self.db.execute("INSERT OR IGNORE INTO deps VALUES(?,?)",(child,parent))
    def revoke(self,key,reason):
        with self.db:
            ids=[r[0] for r in self.db.execute("WITH RECURSIVE affected(x) AS (SELECT ? UNION SELECT child FROM deps JOIN affected ON parent=x) SELECT x FROM affected",(key,))]
            for k in ids:
                self.db.execute("UPDATE records SET status='revoked' WHERE id=?",(k,))
                self.db.execute("INSERT INTO events(id,event,detail) VALUES(?,?,?)",(k,"revoked",reason))
    def retrieve(self,engine,kind,limit=8):
        if type(limit) is not int or not 1<=limit<=32:raise ValueError("limit")
        return [(k,json.loads(p)) for k,p in self.db.execute("SELECT id,payload FROM records WHERE engine=? AND kind=? AND status='approved' ORDER BY id LIMIT ?",(engine,kind,limit))]

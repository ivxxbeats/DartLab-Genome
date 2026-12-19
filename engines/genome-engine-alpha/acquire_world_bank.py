"""Acquire World Bank observations in quarantine; first-seen hashes are not independent verification."""
import json,hashlib,sqlite3,urllib.request,datetime,sys
from acquisition_pipeline import stage,NoRedirect,inventory
COUNTRIES=("USA","CAN","GBR","DEU","FRA","JPN","BRA","IND","ZAF","AUS")
INDICATORS=("SP.POP.TOTL","SP.DYN.LE00.IN","NY.GDP.MKTP.CD","SL.UEM.TOTL.ZS","FP.CPI.TOTL.ZG")
def run(path):
    db=sqlite3.connect(path);results=[]
    opener=urllib.request.build_opener(NoRedirect())
    for country in COUNTRIES:
        for indicator in INDICATORS:
            url=f"https://api.worldbank.org/v2/country/{country}/indicator/{indicator}?format=json&per_page=100"
            try:
                with opener.open(url,timeout=15) as r:raw=r.read(2*1024**2+1)
                if len(raw)>2*1024**2:raise ValueError("size")
                header,rows=json.loads(raw)
                if header["pages"]!=1 or not rows or any(x["indicator"]["id"]!=indicator or x["countryiso3code"]!=country for x in rows):raise ValueError("unexpected response")
                years=[x["date"] for x in rows]
                if len(set(years))!=len(years):raise ValueError("duplicate years")
                n=sum(x["value"] is not None for x in rows)
                if not n:raise ValueError("no observations")
                m=dict(source="world_bank",url=url,license="REVIEW_REQUIRED",license_url="https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets",attribution="World Bank, World Development Indicators; indicator-specific terms pending",classification="observational",engine_ids=["shared-stratified-effect"],version=str(header.get("lastupdated","unknown")),sha256=hashlib.sha256(raw).hexdigest(),hash_basis="first_seen_not_independently_verified",retrieved_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope="descriptive observational series; no causal identification")
                key=stage(db,m,raw);results.append(dict(country=country,indicator=indicator,id=key,observations=n,status="quarantined"))
            except Exception as e:results.append(dict(country=country,indicator=indicator,status="failed",error=str(e)[:300]))
    report=dict(results=results,inventory=inventory(db));db.close();return report
if __name__=="__main__":
    report=run(sys.argv[1])
    with open("world-bank-acquisition.json","w") as f:json.dump(report,f,indent=2)
    print(json.dumps(report["inventory"]))
    if not any(r["status"]=="quarantined" for r in report["results"]):sys.exit(1)

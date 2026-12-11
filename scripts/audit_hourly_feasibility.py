"""Read-only feasibility audit. No training or persistent raw archive."""
import csv, hashlib, io, json, re, urllib.request, zipfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urljoin

BASE="https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/"
GROUPS={"air_temperature":("TU",["TT_TU","RF_TU"]),"pressure":("P0",["P","P0"]),"wind":("FF",["F","D"]),"sun":("SD",["SD_SO"]),"precipitation":("RR",["R1"]),"cloudiness":("N",["V_N"]),"weather_phenomena":("WW",["WW"])}
STATIONS=("03379","01262")
START=datetime(2009,1,1)
END=datetime(2026,1,1)
EXPECTED=int((END-START).total_seconds()/3600)
class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]
    def handle_starttag(self,tag,attrs):
        if tag=="a":
            self.links.extend(v for k,v in attrs if k=="href" and v)
def get(url):
    with urllib.request.urlopen(url,timeout=90) as f:
        return f.read(50_000_001)
def inspect(data,station,variables):
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip(): raise ValueError("CRC failure")
        products=[n for n in z.namelist() if Path(n).name.startswith("produkt_") and n.endswith(".txt")]
        if len(products)!=1: raise ValueError("unexpected product count "+str(products))
        reader=csv.DictReader(io.StringIO(z.read(products[0]).decode("latin1")),delimiter=";")
        reader.fieldnames=[x.strip() for x in reader.fieldnames]
        cols=reader.fieldnames
        present=[v for v in variables if v in cols]
        counts={v:Counter() for v in present}; valid={v:set() for v in present}
        seen=Counter(); invalid=Counter()
        for row in reader:
            if row.get("STATIONS_ID","").strip().zfill(5)!=station:
                invalid["station"]+=1; continue
            try: t=datetime.strptime(row["MESS_DATUM"].strip(),"%Y%m%d%H")
            except (ValueError,KeyError): invalid["timestamp"]+=1; continue
            if not START<=t<END: continue
            seen[t]+=1
            for v in present:
                try:
                    x=float(row[v].strip())
                    if x==-999: counts[v]["sentinel"]+=1
                    elif not __import__("math").isfinite(x): counts[v]["nonfinite"]+=1
                    else:
                        counts[v]["numeric"]+=1
                        if (v=="RF_TU" and not 0<=x<=100) or (v in ("F","R1") and x<0) or (v=="D" and not 0<=x<=360) or (v=="SD_SO" and not 0<=x<=60):
                            counts[v]["range_flag"]+=1
                        else: valid[v].add(t)
                except (ValueError,AttributeError,KeyError): counts[v]["parse_error"]+=1
        return {"columns":cols,"metadata_files":[n for n in z.namelist() if n not in products],"expected_hours":EXPECTED,"unique_hours":len(seen),"duplicate_rows":sum(n-1 for n in seen.values()),"invalid_keys":dict(invalid),"variables":{v:{**counts[v],"valid_unique":len(valid[v]),"coverage":round(len(valid[v])/EXPECTED,6),"by_year":dict(Counter(t.year for t in valid[v]))} for v in present},"missing_expected_columns":sorted(set(variables)-set(present))},valid
def main():
    report=[]; sets={}
    for group,(code,variables) in GROUPS.items():
        url=BASE+group+"/historical/"
        try:
            p=Links(); p.feed(get(url).decode("utf-8"))
        except Exception as e:
            report.extend({"group":group,"station":s,"status":"catalog_error","error":str(e)} for s in STATIONS); continue
        for station in STATIONS:
            row={"group":group,"station":station}
            try:
                matches=sorted(set(x for x in p.links if re.fullmatch(r"stundenwerte_"+code+"_"+station+r"_\d{8}_\d{8}_hist\.zip",x)))
                row["catalog_matches"]=matches
                if len(matches)!=1:
                    row["status"]="missing_archive" if not matches else "ambiguous_archive"; continue
                row["url"]=urljoin(url,matches[0]); data=get(row["url"])
                if len(data)>50_000_000: raise ValueError("download limit exceeded")
                row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
                detail,valid=inspect(data,station,variables); row.update(detail)
                sets.update({(station,group,v):s for v,s in valid.items()})
                row["status"]="inspected" if not detail["missing_expected_columns"] else "schema_review"
            except Exception as e: row.update(status="error",error=str(e))
            finally:
                report.append(row); print(json.dumps(row,ensure_ascii=False),flush=True)
    core=[sets.get((s,"air_temperature",v),set()) for s in STATIONS for v in ("TT_TU","RF_TU")]
    common=set.intersection(*core)
    result={"expected_hours":EXPECTED,"core_common_hours":len(common),"core_common_by_year":dict(Counter(t.year for t in common)),"archives":report,"limitations":["Numeric coverage only; QN and metadata semantics require WP04 review","Historical publication latency not verified","No training or automatic station selection"]}
    Path("hourly_feasibility.json").write_text(json.dumps(result,indent=2,ensure_ascii=False))
    print("CORE_COMMON_HOURS",len(common),"OF",EXPECTED,flush=True)
    if any(r["status"]!="inspected" for r in report if r["group"]=="air_temperature") or not common: raise SystemExit(1)
if __name__=="__main__": main()

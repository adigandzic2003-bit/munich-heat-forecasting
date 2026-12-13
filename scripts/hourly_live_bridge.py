"""WP23/24: bridge daily hourly reference and candidate 10-minute observations.

The -10 minute alignment is an exploratory mapping, not operational approval.
No retrospective backdating of acquisition times or public forecast output.
"""
import argparse,json,hashlib
from datetime import datetime,timezone,timedelta
from pathlib import Path
from scripts.hourly_live_audit import parse_zip,window_status,TEN
from scripts.hourly_live import BASE,STATIONS,fetch

def bridge(hourly,recent,current,issue,delay):
    cutoff=issue-timedelta(hours=delay)
    result={}; sources={}; conflicts=[]
    for i in range(25):
        t=cutoff-timedelta(hours=i)
        if t in hourly and None not in hourly[t]:
            result[t]=hourly[t];sources[t]="hourly_reference";continue
        k=t-timedelta(minutes=10)
        a,b=recent.get(k),current.get(k)
        if a is not None and b is not None and a!=b:
            conflicts.append(t.isoformat());continue
        v=b if b is not None else a
        if v is not None and None not in v:
            result[t]=v;sources[t]="ten_now_minus10" if b is not None else "ten_recent_minus10"
    return result,sources,conflicts

def acquire(out,get=fetch,clock=lambda:datetime.now(timezone.utc)):
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    parsed={};evidence={}
    for s in STATIONS:
        parsed[s]={};evidence[s]={}
        urls={"hourly":BASE+f"stundenwerte_TU_{s}_akt.zip","recent":TEN+f"recent/10minutenwerte_TU_{s}_akt.zip","now":TEN+f"now/10minutenwerte_TU_{s}_now.zip"}
        for name,url in urls.items():
            try:
                raw=get(url);retrieved=clock()
                (out/f"{s}_{name}.zip").write_bytes(raw)
                rows=parse_zip(raw,s,name!="hourly",retrieved)
                parsed[s][name]=rows
                evidence[s][name]={"url":url,"retrieved_at_utc":retrieved.isoformat(),"sha256":hashlib.sha256(raw).hexdigest(),"rows":len(rows),"latest_reference_utc":max(rows).isoformat()}
            except Exception as exc:
                evidence[s][name]={"url":url,"error":type(exc).__name__,"detail":str(exc)[:180]}
    captured=clock();issue=captured.replace(minute=0,second=0,microsecond=0)
    report={"status":"CANDIDATE_BRIDGE_NOT_OPERATIONAL","production_ready":False,"availability_verified":False,"capture_completed_utc":captured.isoformat(),"nominal_issue_utc":issue.isoformat(),"mapping":"hourly reference preferred; preceding minute 50 candidate otherwise; no interpolation","sources":evidence,"scenarios":{}}
    for d in (1,2,6):
        window={};checks={}
        for s in STATIONS:
            p=parsed[s]
            rows,labels,conflicts=bridge(p.get("hourly",{}),p.get("recent",{}),p.get("now",{}),issue,d)
            window[s]={t.isoformat():v for t,v in sorted(rows.items())}
            checks[s]={**window_status(rows,issue,d),"source_counts":{name:list(labels.values()).count(name) for name in sorted(set(labels.values()))},"conflicting_candidate_hours":conflicts}
        complete=all(c["complete"] for c in checks.values())
        report["scenarios"][str(d)]={"complete":complete,"stations":checks}
        if complete:
            (out/f"candidate_observations_d{d}.json").write_text(json.dumps(window,indent=2,allow_nan=False))
            # Verify actual feature generation with the production-equivalent
            # historical feature functions, still without publication permission.
            from scripts.hourly_live_inference import issue_features
            frame=issue_features({s:{datetime.fromisoformat(t):v for t,v in vals.items()} for s,vals in window.items()},issue,d)
            report["scenarios"][str(d)]["feature_columns"]=len(frame.columns)
    (out/"report.json").write_text(json.dumps(report,indent=2,allow_nan=False))
    print(json.dumps(report,indent=2,allow_nan=False))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True);a=p.parse_args();acquire(a.out)

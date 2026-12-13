"""WP13/14 local research demo; real forecasts fail closed."""
import json
import math
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
try:
    from .hourly_live import probe
except ImportError:
    from hourly_live import probe

def forecast(mode="real",now=None):
    if mode!="demo":
        return 503,{"schema_version":1,"status":"blocked","reason":"Scientific model and live availability not released","forecasts":[]}
    now=now or datetime.now(timezone.utc)
    if now.tzinfo is None: raise ValueError("aware clock required")
    issue=now.astimezone(timezone.utc).replace(minute=0,second=0,microsecond=0)
    rows=[]
    for h in range(1,13):
        t=issue+timedelta(hours=h)
        temp=12+5*math.sin(2*math.pi*(t.hour-8)/24)
        rh=65-2*(temp-12)
        rows.append({"horizon_hours":h,"target_time_utc":t.isoformat(),
                     "temperature_c":round(temp,2),"temperature_lower_c":round(temp-2,2),"temperature_upper_c":round(temp+2,2),
                     "relative_humidity_pct":round(rh,2),"humidity_lower_pct":round(max(0,rh-8),2),"humidity_upper_pct":round(min(100,rh+8),2)})
    return 200,{"schema_version":1,"status":"synthetic_demo","issue_time_utc":issue.isoformat(),
                "interval_type":"illustrative_not_calibrated","forecasts":rows}

class Handler(BaseHTTPRequestHandler):
    replay = None
    def send_json(self,status,payload):
        self.respond(status,json.dumps(payload,allow_nan=False).encode(),"application/json")
    def respond(self,status,body,content_type):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/":
            self.respond(200,Path(__file__).with_name("hourly_dashboard.html").read_bytes(),"text/html; charset=utf-8")
        elif path=="/api/v1/demo": self.send_json(*forecast("demo"))
        elif path=="/api/v1/replay":
            if self.replay is None:
                self.send_json(503,{"status":"blocked","reason":"Trusted retrospective models not configured","forecasts":[]})
            else:
                try:
                    query=parse_qs(urlsplit(self.path).query)
                    self.send_json(200,self.replay.predict(query.get("issue",[None])[0]))
                except (ValueError,TypeError):
                    self.send_json(400,{"status":"invalid_issue","forecasts":[]})
        elif path=="/api/v1/forecast": self.send_json(*forecast())
        elif path=="/api/v1/health": self.send_json(200,{"status":"retrospective_replay" if self.replay is not None else "research_demo","production_ready":False})
        elif path=="/api/v1/source": self.send_json(200,probe())
        else: self.send_json(404,{"error":"not found"})

if __name__=="__main__":
    import argparse
    p=argparse.ArgumentParser();p.add_argument("--port",type=int,default=8000)
    p.add_argument("--features");p.add_argument("--experiments")
    p.add_argument("--host",choices=["127.0.0.1","0.0.0.0"],default="127.0.0.1")
    p.add_argument("--approval",default="docs/v2/core_release.json")
    p.add_argument("--delay",type=int,choices=[1,2,6],default=2)
    args=p.parse_args()
    if bool(args.features)!=bool(args.experiments): p.error("provide both trusted features and experiments")
    if args.features:
        try:
            from .hourly_replay import Replay
        except ImportError:
            from hourly_replay import Replay
        Handler.replay=Replay(args.features,args.experiments,args.approval,args.delay)
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()

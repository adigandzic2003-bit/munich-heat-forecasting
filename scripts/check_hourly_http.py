"""HTTP contract checks against a running product instance."""
import argparse
import json
from urllib.request import urlopen
from urllib.error import HTTPError

def read(base,path,status=200):
    try:
        with urlopen(base+path,timeout=10) as r:
            assert r.status==status
            return r.read()
    except HTTPError as e:
        assert e.code==status,(path,e.code,status)
        return e.read()

def check(base,replay=False):
    html=read(base,"/").decode()
    assert "Historische ML-Prognose" in html
    health=json.loads(read(base,"/api/v1/health"))
    assert health["production_ready"] is False
    demo=json.loads(read(base,"/api/v1/demo"))
    assert demo["status"]=="synthetic_demo"
    assert [r["horizon_hours"] for r in demo["forecasts"]]==list(range(1,13))
    assert json.loads(read(base,"/api/v1/forecast",503))["forecasts"]==[]
    read(base,"/not-found",404)
    if replay:
        result=json.loads(read(base,"/api/v1/replay"))
        assert result["status"]=="retrospective_replay" and result["production_ready"] is False
        assert [r["horizon_hours"] for r in result["forecasts"]]==list(range(1,13))
        for row in result["forecasts"]:
            assert 0<=row["humidity_lower_pct"]<=row["relative_humidity_pct"]<=row["humidity_upper_pct"]<=100
            assert row["temperature_lower_c"]<=row["temperature_c"]<=row["temperature_upper_c"]
        read(base,"/api/v1/replay?issue=invalid",400)
    else:
        read(base,"/api/v1/replay",503)
    print("HTTP_CONTRACT_VERIFIED", "replay" if replay else "demo")

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--base",default="http://127.0.0.1:8000")
    p.add_argument("--replay",action="store_true")
    a=p.parse_args();check(a.base,a.replay)

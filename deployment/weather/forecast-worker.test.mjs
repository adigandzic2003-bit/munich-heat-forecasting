import test from 'node:test';
import assert from 'node:assert/strict';
import worker,{valid} from './forecast-worker.mjs';
const req=new Request('https://example.invalid/api/v1/forecast');
test('closed by default',async()=>assert.equal((await worker.fetch(req,{})).status,503));
test('candidate never served',async()=>assert.equal((await worker.fetch(req,{LIVE_ENABLED:'true',FORECAST_KV:{get:async()=>({status:'candidate_inference_not_for_publication'})}})).status,503));
test('valid and stale',()=>{const t=Date.UTC(2026,11,13,12);const x={schema_version:1,status:'live_forecast',production_ready:true,issue_time_utc:new Date(t).toISOString(),forecasts:Array.from({length:12},(_,i)=>({horizon_hours:i+1,target_time_utc:new Date(t+(i+1)*3600000).toISOString(),temperature_c:5,temperature_lower_c:2,temperature_upper_c:8,relative_humidity_pct:80,humidity_lower_pct:70,humidity_upper_pct:90}))};assert.ok(valid(x,t));assert.ok(!valid(x,t+7200001));x.forecasts[0].humidity_upper_pct=101;assert.ok(!valid(x,t));});

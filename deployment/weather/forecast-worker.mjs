export function valid(x,now=Date.now()){
 if(x?.schema_version!==1||x.status!=="live_forecast"||x.production_ready!==true||!Array.isArray(x.forecasts)||x.forecasts.length!==12)return false;
 const t=Date.parse(x.issue_time_utc);
 if(!Number.isFinite(t)||t>now||now-t>7200000||t%3600000!==0)return false;
 return x.forecasts.every((r,i)=>r.horizon_hours===i+1&&Date.parse(r.target_time_utc)===t+(i+1)*3600000&&["temperature_c","temperature_lower_c","temperature_upper_c","relative_humidity_pct","humidity_lower_pct","humidity_upper_pct"].every(k=>Number.isFinite(r[k]))&&r.temperature_lower_c<=r.temperature_c&&r.temperature_c<=r.temperature_upper_c&&0<=r.humidity_lower_pct&&r.humidity_lower_pct<=r.relative_humidity_pct&&r.relative_humidity_pct<=r.humidity_upper_pct&&r.humidity_upper_pct<=100);
}
const headers={"content-type":"application/json","cache-control":"no-store","access-control-allow-origin":"https://kitepages.de","x-content-type-options":"nosniff"};
const reply=(x,status=200)=>new Response(JSON.stringify(x),{status,headers});
export default {async fetch(req,env){
 if(new URL(req.url).pathname!=="/api/v1/forecast")return reply({status:"not_found"},404);
 if(req.method!=="GET")return reply({status:"method_not_allowed"},405);
 if(env.LIVE_ENABLED!=="true")return reply({status:"unavailable",reason:"live_release_pending"},503);
 try{const x=await env.FORECAST_KV.get("forecast.json",{type:"json",cacheTtl:60});
 return valid(x)?reply(x):reply({status:"unavailable",reason:"missing_invalid_or_stale"},503);
 }catch{return reply({status:"unavailable",reason:"storage_error"},503);}
}};

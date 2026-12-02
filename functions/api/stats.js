import {json,verifyToken,getAdmin} from '../_util.js';
export async function onRequestGet({request,env}){
  const a=await getAdmin(env);
  if(!a) return json({ok:false},503);
  const t=(request.headers.get('Authorization')||'').replace(/^Bearer /,'');
  if(!(await verifyToken(a.secret,a.username,t))) return json({ok:false},401);
  const [tot,vis,feats,evs]=await Promise.all([
    env.DB.prepare('SELECT COUNT(*) c FROM events').first(),
    env.DB.prepare('SELECT COUNT(DISTINCT vid) c FROM events').first(),
    env.DB.prepare('SELECT event,COUNT(*) c,COUNT(DISTINCT vid) u FROM events GROUP BY event ORDER BY c DESC LIMIT 60').all(),
    env.DB.prepare('SELECT vid,event,detail,ts FROM events ORDER BY ts DESC LIMIT 400').all(),
  ]);
  return json({ok:true,totalEvents:tot.c,uniqueVisitors:vis.c,features:feats.results,events:evs.results});
}
export async function onRequestPost(){return json({ok:false},405);}

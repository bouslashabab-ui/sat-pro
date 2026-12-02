import {json} from '../_util.js';
export async function onRequestPost({request,env}){
  try{
    const b=await request.json();
    const v=String(b.v||'').slice(0,64), e=String(b.e||'').slice(0,64), d=String(b.d||'').slice(0,200);
    if(!/^[a-zA-Z0-9_-]{8,64}$/.test(v)) return json({ok:false},400);
    if(!/^[a-z0-9:_.\u0600-\u06FF -]{1,64}$/iu.test(e)) return json({ok:false},400);
    await env.DB.prepare('INSERT INTO events (vid,event,detail,ts) VALUES (?,?,?,?)').bind(v,e,d,Date.now()).run();
    return json({ok:true});
  }catch(err){return json({ok:false},400);}
}
export async function onRequestGet(){return json({ok:false},405);}

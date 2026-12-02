import {json,pbkdf2,verifyToken,getAdmin,randHex} from '../_util.js';
export async function onRequestPost({request,env}){
  try{
    const a=await getAdmin(env);
    if(!a) return json({ok:false},503);
    const t=(request.headers.get('Authorization')||'').replace(/^Bearer /,'');
    if(!(await verifyToken(a.secret,a.username,t))) return json({ok:false},401);
    const b=await request.json();
    if((await pbkdf2(String(b.old||''),a.salt))!==a.pwhash) return json({ok:false,err:'wrong_old'},403);
    const nw=String(b.new||'');
    if(nw.length<6) return json({ok:false,err:'short'},400);
    const salt=randHex(16);
    await env.DB.prepare('UPDATE admin SET pwhash=?,salt=?,secret=? WHERE id=1').bind(await pbkdf2(nw,salt),salt,randHex(32)).run();
    return json({ok:true});
  }catch(err){return json({ok:false},400);}
}
export async function onRequestGet(){return json({ok:false},405);}

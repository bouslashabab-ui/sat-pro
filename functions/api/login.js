import {json,pbkdf2,signToken,getAdmin} from '../_util.js';
export async function onRequestPost({request,env}){
  try{
    const b=await request.json();
    const u=String(b.u||'').slice(0,64), p=String(b.p||'');
    const a=await getAdmin(env);
    if(!a) return json({ok:false,err:'not_init'},503);
    const h=await pbkdf2(p,a.salt);
    if(u!==a.username||h!==a.pwhash){
      await new Promise(r=>setTimeout(r,500));
      return json({ok:false},401);
    }
    const exp=Date.now()+7*24*3600*1000;
    return json({ok:true,token:await signToken(a.secret,a.username,exp)});
  }catch(err){return json({ok:false},400);}
}
export async function onRequestGet(){return json({ok:false},405);}

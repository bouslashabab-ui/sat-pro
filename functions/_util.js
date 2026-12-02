export const enc=new TextEncoder();
export function hex(buf){return [...new Uint8Array(buf)].map(b=>b.toString(16).padStart(2,'0')).join('');}
export function fromHex(h){const a=new Uint8Array(h.length/2);for(let i=0;i<a.length;i++)a[i]=parseInt(h.substr(i*2,2),16);return a;}
export async function pbkdf2(pass,saltHex){
  const key=await crypto.subtle.importKey('raw',enc.encode(pass),'PBKDF2',false,['deriveBits']);
  const bits=await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:fromHex(saltHex),iterations:100000},key,256);
  return hex(bits);
}
export function randHex(n){const a=new Uint8Array(n);crypto.getRandomValues(a);return hex(a.buffer);}
export async function signToken(secret,username,exp){
  const key=await crypto.subtle.importKey('raw',fromHex(secret),{name:'HMAC',hash:'SHA-256'},false,['sign']);
  const sig=await crypto.subtle.sign('HMAC',key,enc.encode(username+'.'+exp));
  return exp+'.'+hex(sig);
}
export async function verifyToken(secret,username,token){
  if(!token)return false;
  const i=token.indexOf('.');
  if(i<1)return false;
  const exp=parseInt(token.slice(0,i),10);
  if(!exp||exp<Date.now())return false;
  return (await signToken(secret,username,exp))===token;
}
export function json(data,status=200){return new Response(JSON.stringify(data),{status,headers:{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store, no-cache, must-revalidate','CDN-Cache-Control':'no-store','Cloudflare-CDN-Cache-Control':'no-store'}});}
export async function getAdmin(env){return env.DB.prepare('SELECT * FROM admin WHERE id=1').first();}

import {toolCb,toolReply,TOOLS_HOME,toolsKb} from './_tools.js';
// Sat Pro Telegram bot webhook. FTA only. Token in env.TG_TOKEN, optional env.TG_SECRET.
const SATS=[['7w','نايل سات','7° غربًا'],['26e','بدر / عرب سات','26° شرقًا'],['25_5e','سهيل سات','25.5° شرقًا'],['13e','هوتبيرد','13° شرقًا'],['19_2e','أسترا','19.2° شرقًا'],['42e','ترك سات','42° شرقًا'],['52_5e','ياه سات','52.5° شرقًا']];
const FMT={sdx:['ملف ريسيفر ميني (sdx)','sat_pro_%s.sdx'],bin:['ملف ريسيفر (bin)','sat_pro_%s.bin'],e2:['ملف Enigma2 (zip)','sat_pro_enigma2_%s.zip'],pdf:['جدول مطبوع PDF (بيشتغل مع أي جهاز)','sat_pro_frequencies_%s.pdf']};
const SITE='https://sat-pro.pages.dev';
const CREDIT='Designed & Programmed by Ahmed Samy';
const cache=new Map();
const norm=t=>String(t).toLowerCase().replace(/[\u064B-\u0652\u0670\u0640]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/\s+/g,' ').trim();
async function satData(slug){const c=cache.get(slug);if(c&&Date.now()-c.t<3600000)return c.d;const r=await fetch(`${SITE}/data/sat_${slug}.json`);const d=(await r.json()).channels.map(x=>({...x,_n:norm(x.ar)+' '+norm(x.en||'')}));cache.set(slug,{t:Date.now(),d});return d;}
const api=(env,m,b)=>fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/${m}`,{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(b)}).then(r=>r.json());
const say=(env,chat,text,kb,rm)=>api(env,'sendMessage',{chat_id:chat,text:text.slice(0,4000),parse_mode:'HTML',disable_web_page_preview:true,...(rm?{reply_markup:rm}:kb?{reply_markup:{inline_keyboard:kb}}:{})});
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const menu=[[{text:'📥 حمّل قايمة القنوات',callback_data:'dl'}],[{text:'🔎 دوّر على قناة',callback_data:'srch'}],[{text:'🧪 افحص ملف قنوات',callback_data:'chk'}],[{text:'🧰 أدوات الستالايت (حاسبات وأدلة وأعطال)',callback_data:'tm'}],[{text:'❓ مساعدة',callback_data:'help'}]];
const HOME=`أهلًا بيك في <b>سات برو</b> 📡\nقنوات الستالايت المفتوحة المجانية بس، بالمصري وببساطة.\n\nاختار من تحت، أو اكتب اسم أي قناة وأنا أجيبلك ترددها.\n\n<i>${CREDIT}</i>`;
const HELP=`<b>إزاي أستخدم البوت؟</b>\n١) اكتب اسم قناة (مثلًا: الحياة) وهجيبلك ترددها.\n٢) اضغط «حمّل قايمة القنوات»، اختار القمر، وبعدين نوع الملف.\n٣) لو مش عارف نوع جهازك، اختار «جدول مطبوع PDF» لأنه بيشتغل مع أي جهاز.\n٤) ابعتلي ملف قنوات (sdx أو bin أو zip) وأنا أفحصه وأقولك فيه إيه.\n\nالموقع: ${SITE}\nملحوظة: سات برو للقنوات المفتوحة بس.\n<i>${CREDIT}</i>`;
const satKb=pre=>SATS.map(s=>[{text:`${s[1]} (${s[2]})`,callback_data:`${pre}:${s[0]}`}]);
async function search(q){
  const nq=norm(q);const out=[];
  const asNum=/^\d{4,5}$/.test(nq)?+nq:null;
  const all=await Promise.all(SATS.map(async s=>{try{return [s,await satData(s[0])];}catch(e){return [s,[]];}}));
  for(const [s,d] of all){for(const c of d){if(!c.free)continue;if(asNum?c.f===asNum:c._n.includes(nq))out.push({s,c});if(out.length>=40)break;}}
  return out;
}
function fmtRes(r,q){
  if(!r.length)return `مالقيتش «${esc(q)}» 🤔\nجرّب اسم تاني أو جزء من الاسم. ممكن القناة مشفرة أو مش موجودة عندنا.`;
  const seen=new Set();const lines=[];
  for(const {s,c} of r){const k=s[0]+c.ar+c.f+c.p;if(seen.has(k))continue;seen.add(k);lines.push(`📺 <b>${esc(c.ar)}</b>\n   ${s[1]} ${s[2]}\n   التردد: <code>${c.f}</code> ${c.p==='H'?'أفقي':'رأسي'}\n   السرعة: ${c.sr}${c.fec?' | الحماية: '+c.fec:''}`);if(lines.length>=8)break;}
  return lines.join('\n\n')+`\n\nلو محتاج تضيفها يدوي ادخل على قايمة الريسيفر ← بحث يدوي.`;
}
function u32(b,o){return b[o]|b[o+1]<<8|b[o+2]<<16|(b[o+3]<<24>>>0);}
function u16(b,o){return b[o]|b[o+1]<<8;}
async function inflate(raw){const ds=new DecompressionStream('deflate-raw');const w=ds.writable.getWriter();w.write(raw);w.close();return new Uint8Array(await new Response(ds.readable).arrayBuffer());}
async function inspect(name,buf){
  const b=new Uint8Array(buf);const ext=(name.split('.').pop()||'').toLowerCase();const L=[`📄 <b>${esc(name)}</b>`,`الحجم: ${(b.length/1024).toFixed(1)} كيلوبايت`];
  if(ext==='zip'||(b[0]===0x50&&b[1]===0x4b)){
    let e=-1;for(let i=b.length-22;i>=Math.max(0,b.length-70000);i--){if(b[i]===0x50&&b[i+1]===0x4b&&b[i+2]===5&&b[i+3]===6){e=i;break;}}
    if(e<0){L.push('❌ الملف ده مش zip سليم (الملف ممكن يكون ناقص أو بايظ).');return L.join('\n');}
    const n=u16(b,e+10);let o=u32(b,e+16);const ents=[];
    for(let k=0;k<n&&o<b.length;k++){const nl=u16(b,o+28),xl=u16(b,o+30),cl=u16(b,o+32);ents.push({n:new TextDecoder().decode(b.slice(o+46,o+46+nl)),m:u16(b,o+10),cs:u32(b,o+20),lo:u32(b,o+42)});o+=46+nl+xl+cl;}
    L.push(`جوّه الملف ${ents.length} ملفات: ${ents.slice(0,8).map(x=>esc(x.n)).join('، ')}`);
    const lam=ents.find(x=>/lamedb$/.test(x.n));
    if(!lam){L.push('⚠️ مفيش ملف lamedb، يعني ده مش ملف قنوات Enigma2 كامل.');return L.join('\n');}
    try{const lo=lam.lo;const nl=u16(b,lo+26),xl=u16(b,lo+28);const raw=b.slice(lo+30+nl+xl,lo+30+nl+xl+lam.cs);const t=new TextDecoder().decode(lam.m===8?await inflate(raw):raw);
      const sv=t.split('services\n')[1]||'';const lines=sv.split('\n');const names=[];const seen=new Map();let dup=0;
      for(let i=0;i+2<lines.length&&lines[i]!=='end';i+=3){if(!lines[i+1])continue;const id=lines[i];names.push(lines[i+1]);if(seen.has(id))dup++;seen.set(id,1);}
      const tr=(t.split('transponders\n')[1]||'').split('\nend')[0].split('/\n').length-1;
      L.push(`📡 عدد القنوات: <b>${names.length}</b>`,`📶 عدد الترددات: ${tr}`,dup?`⚠️ قنوات مكررة: ${dup}`:'✅ مفيش قنوات مكررة',names.length?'✅ الملف سليم ويتقرأ':'❌ مالقيتش قنوات جوّه الملف');
    }catch(err){L.push('❌ معرفتش أقرأ lamedb جوّه الملف');}
    return L.join('\n');
  }
  if(ext==='sdx'||ext==='bin'){
    const same=SATS.map(s=>s[0]);
    L.push(`نوع الملف: ${ext}`);
    L.push(b.length<2000?'⚠️ الملف صغير جدًا، غالبًا ناقص.':'الحجم معقول.');
    let z=0;for(let i=0;i<Math.min(b.length,4096);i++)if(b[i]===0)z++;
    if(z===Math.min(b.length,4096))L.push('❌ بداية الملف فاضية بالكامل، غالبًا بايظ.');
    L.push('ملحوظة صريحة: الفحص هنا سطحي (الحجم والبداية). مقدرش أعد القنوات جوّه ملف '+ext+' من غير برنامج الجهاز. للفحص الكامل استخدم محرر القنوات في الموقع: '+SITE);
    return L.join('\n');
  }
  L.push('الصيغة دي مش مدعومة. ابعت sdx أو bin أو zip.');return L.join('\n');
}
async function onMsg(env,m){
  const chat=m.chat.id;
  if(m.document){
    const nm=m.document.file_name||'file';
    if(!/\.(sdx|bin|zip)$/i.test(nm)){return say(env,chat,'ابعتلي ملف بامتداد sdx أو bin أو zip وأنا أفحصه 🧪');}
    if((m.document.file_size||0)>8e6)return say(env,chat,'الملف كبير أوي (أكتر من 8 ميجا). ابعت ملف أصغر.');
    const f=await api(env,'getFile',{file_id:m.document.file_id});
    if(!f.ok)return say(env,chat,'معرفتش أنزّل الملف، جرّب تبعته تاني.');
    const r=await fetch(`https://api.telegram.org/file/bot${env.TG_TOKEN}/${f.result.file_path}`);
    return say(env,chat,await inspect(nm,await r.arrayBuffer()));
  }
  const t=(m.text||'').trim();
  if(!t)return;
  if(m.reply_to_message&&m.reply_to_message.text&&m.reply_to_message.text.includes('⟦')){const r=await toolReply(env,chat,t,m.reply_to_message.text,say);if(r)return r;}
  if(/^\/(tools|أدوات)/.test(t))return say(env,chat,TOOLS_HOME,toolsKb);
  if(/^\/(start|menu)/.test(t))return say(env,chat,HOME,menu);
  if(/^\/help/.test(t))return say(env,chat,HELP,menu);
  if(/^\/(dl|download)/.test(t))return say(env,chat,'اختار القمر:',satKb('s'));
  if(/(كارت|سوفت|cccam|biss|مفتاح|مشفر|iptv|فك تشفير)/i.test(t))return say(env,chat,'سات برو للقنوات المفتوحة المجانية بس، ومنقدرش نساعد في الحاجات التانية 🙏',menu);
  if(t.startsWith('/'))return say(env,chat,HOME,menu);
  if(norm(t).length<2)return say(env,chat,'اكتب اسم القناة كامل شوية 🙂');
  const r=await search(t);
  return say(env,chat,fmtRes(r,t),[[{text:'📥 حمّل قايمة القنوات',callback_data:'dl'}]]);
}
async function onCb(env,q){
  const chat=q.message.chat.id;const d=q.data||'';
  await api(env,'answerCallbackQuery',{callback_query_id:q.id});
  if(d==='home')return say(env,chat,HOME,menu);
  {const r=await toolCb(env,chat,d,say);if(r)return r;}
  if(d==='dl')return say(env,chat,'اختار القمر اللي عندك عليه الطبق:',satKb('s'));
  if(d==='srch')return say(env,chat,'اكتب اسم القناة (أو التردد) وأنا أدوّرلك 🔎');
  if(d==='chk')return say(env,chat,'ابعتلي الملف هنا (sdx أو bin أو zip) وأنا أفحصه 🧪');
  if(d==='help')return say(env,chat,HELP,menu);
  if(d.startsWith('s:')){const s=SATS.find(x=>x[0]===d.slice(2));if(!s)return;
    return say(env,chat,`<b>${s[1]}</b> (${s[2]})\nاختار نوع الملف. لو مش عارف جهازك اختار الجدول المطبوع:`,[...Object.entries(FMT).map(([k,v])=>[{text:v[0],callback_data:`f:${k}:${s[0]}`}]),[{text:'↩️ قمر تاني',callback_data:'dl'}]]);}
  if(d.startsWith('f:')){const [,k,sl]=d.split(':');if(!FMT[k]||!SATS.find(x=>x[0]===sl))return;
    const fn=FMT[k][1].replace('%s',sl);const url=`${SITE}/dl/${fn}`;
    const h=await fetch(url,{cf:{cacheTtl:0}});
    if(!h.ok)return say(env,chat,'الملف ده مش متاح دلوقتي، جرّب الجدول المطبوع PDF.');
    const blob=await h.blob();
    const cap=k==='pdf'?'جدول الترددات، بيشتغل مع أي جهاز.':'الملف جاهز. انقله على فلاشة بوصلة OTG وبعدين من الريموت: Menu ثم تحديث من USB.';
    const fd=new FormData();fd.append('chat_id',String(chat));fd.append('caption',cap+'\n'+CREDIT);fd.append('document',blob,fn);
    const r=await fetch(`https://api.telegram.org/bot${env.TG_TOKEN}/sendDocument`,{method:'POST',body:fd}).then(x=>x.json()).catch(()=>({ok:false}));
    if(!r.ok)return say(env,chat,`حمّله من هنا: ${url}`);
    return say(env,chat,'محتاج حاجة تانية؟',menu);}
}
export async function onRequestPost({request,env}){
  if(!env.TG_TOKEN)return new Response('no',{status:503});
  if(env.TG_SECRET&&request.headers.get('x-telegram-bot-api-secret-token')!==env.TG_SECRET)return new Response('no',{status:403});
  let u;try{u=await request.json();}catch(e){return new Response('ok');}
  try{if(u.message)await onMsg(env,u.message);else if(u.callback_query)await onCb(env,u.callback_query);}catch(e){}
  return new Response('ok');
}
export async function onRequestGet(){return new Response('Sat Pro bot',{headers:{'cache-control':'no-store'}});}

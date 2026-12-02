// Sat Pro bot: satellite tools (calculators, guides, links). Stateless: state lives in callback_data or in a hidden marker of a force_reply prompt.
import {TRB,TRBA,CITIES,TSATS,DISH,LNBT,INST,METER,MOTOR,FAULTS,EXTS,TERMS,REM,DEVICES} from './_botdata.js';
const SITE='https://sat-pro.pages.dev';
const DISH_N={0:{n:60,s:70,t:'إشارة نايل سات قوية في كل مصر.'},1:{n:70,s:80,t:'بدر ٢٦ تغطيته كويسة في مصر.'},2:{n:70,s:80,t:'سهيل سات قريب من بدر في القوة.'},3:{n:70,s:90,t:'هوتبيرد كويس في الشمال، وأضعف شوية في الصعيد.'},4:{n:110,s:180,t:'أسترا ١٩ موجّه لأوروبا، إشارته ضعيفة في مصر ومحتاج طبق كبير، وفي الصعيد صعب جدًا.'},5:{n:90,s:120,t:'ترك سات تغطيته في شمال مصر أحسن من الصعيد.'},6:{n:60,s:80,t:'ياه سات تغطيته كويسة في مصر.'}};
const AR='٠١٢٣٤٥٦٧٨٩';
const eg=n=>String(n).replace(/\d/g,d=>AR[d]);
const num=s=>String(s).replace(/[٠-٩]/g,d=>AR.indexOf(d)).replace(/[٫،,]/g,'.').replace(/[−–]/g,'-');
const nums=s=>(num(s).match(/-?\d+(\.\d+)?/g)||[]).map(Number);
const esc=s=>String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
// site text has a few <b>/<br> tags: keep bold, turn <br> into newlines, drop the rest
const clean=s=>String(s).replace(/<br\s*\/?>/gi,'\n').replace(/<(?!\/?b>)[^>]*>/g,'').replace(/&(?!amp;|lt;|gt;)/g,'&amp;');
const r1=x=>Math.round(x*10)/10;
const BACK=[{text:'⬅️ أدوات الستالايت',callback_data:'tm'},{text:'🏠 الرئيسية',callback_data:'home'}];
const chunk=(a,n)=>{const o=[];for(let i=0;i<a.length;i+=n)o.push(a.slice(i,i+n));return o;};
const cityKb=pre=>chunk(CITIES.map((c,i)=>({text:c[0],callback_data:`${pre}:${i}`})),3);
const satKb2=pre=>TSATS.map((s,i)=>[{text:s[0],callback_data:`${pre}:${i}`}]);
const prompt=(marker,text)=>({text:`${text}\n\n<tg-spoiler>⟦${marker}⟧</tg-spoiler>`,force:true});

function look(ci,si){
  const [,lat,lon]=CITIES[ci],slon=TSATS[si][1];
  const rad=Math.PI/180,deg=180/Math.PI,la=lat*rad,dL=(slon-lon)*rad;
  const c=Math.cos(dL)*Math.cos(la);
  if(c<0.15127)return null;
  const el=Math.atan((c-0.15127)/Math.sqrt(1-c*c))*deg;
  const az=(180-Math.atan(Math.tan(dL)/Math.sin(la))*deg+360)%360;
  const skew=Math.atan(Math.sin(dL)/Math.tan(la))*deg;
  return {az,el,skew,lat,lon};
}
const dirOf=az=>az>200?'جنوب غرب':az>160?'جنوب':'جنوب شرق';
const skewTxt=s=>`${eg(Math.round(Math.abs(s)))}° ${s<0?'عكس':'مع'} عقارب الساعة`;
const below=(ci)=>`⚠️ القمر ده تحت الأفق من ${CITIES[ci][0]}، مش هتقدر تستقبله من هناك.`;


function sunPos(doy){const g=(357.529+0.98560028*doy)%360,q=(280.459+0.98564736*doy)%360;const L=(q+1.915*Math.sin(g*Math.PI/180)+0.020*Math.sin(2*g*Math.PI/180))*Math.PI/180;const e=(23.439-0.00000036*doy)*Math.PI/180;return {ra:Math.atan2(Math.cos(e)*Math.sin(L),Math.cos(L))*180/Math.PI,dec:Math.asin(Math.sin(e)*Math.sin(L))*180/Math.PI};}
function sunHits(lat,lon,satLon){
  const R=6378.137,Re=42164.17,dLon=(satLon-lon)*Math.PI/180,la=lat*Math.PI/180,cl=Math.cos(la),sl=Math.sin(la);
  const px=Re*Math.cos(dLon)-R*cl,py=Re*Math.sin(dLon),pz=-R*sl;const E=py,N=-sl*px+cl*pz,U=cl*px+sl*pz;
  const azSat=(Math.atan2(E,N)*180/Math.PI+360)%360,elSat=Math.atan2(U,Math.sqrt(E*E+N*N))*180/Math.PI;
  const now=new Date(),year=now.getUTCFullYear();let start=null;
  for(const c of [{y:year,m:3},{y:year,m:10},{y:year+1,m:3}]){const end=new Date(Date.UTC(c.y,c.m-1,1+45));if(end>=now){start=c;break;}}
  const hits=[];
  for(let off=0;off<45;off++){
    const dt=new Date(Date.UTC(start.y,start.m-1,1+off));const doy=Math.floor((dt-Date.UTC(start.y,0,1))/86400000)+1;let best=null;
    for(let m=0;m<1440;m+=2){const ut=m/60,sp=sunPos(doy);const gmst=(6.697374558+0.06570982441908*doy+1.00273790935*ut)%24;const lst=(gmst*15+lon)*Math.PI/180;const ha=lst-sp.ra*Math.PI/180,dec=sp.dec*Math.PI/180;
      const el2=Math.asin(Math.sin(la)*Math.sin(dec)+Math.cos(la)*Math.cos(dec)*Math.cos(ha));const az2=(Math.atan2(Math.sin(ha),Math.cos(ha)*Math.sin(la)-Math.tan(dec)*Math.cos(la))*180/Math.PI+540)%360;
      const sep=Math.sqrt(Math.pow((az2-azSat)*Math.cos(el2),2)+Math.pow(el2*180/Math.PI-elSat,2));if(!best||sep<best.sep)best={sep,min:m};}
    if(best&&best.sep<0.9){const when=new Date(dt.getTime()+best.min*60000);
      hits.push({d:when.toLocaleDateString('ar-EG',{day:'numeric',month:'long',timeZone:'Africa/Cairo'}),t:when.toLocaleTimeString('ar-EG',{hour:'numeric',minute:'2-digit',timeZone:'Africa/Cairo'}),sep:best.sep.toFixed(2)});}
  }
  return hits;
}

export const TOOLS_HOME=`🧰 <b>أدوات الستالايت</b>\nحاسبات وأدلة وحلول أعطال، كلها جوه تليجرام ببساطة. اختار:`;
export const toolsKb=[
  [{text:'🧮 حاسبات',callback_data:'tc'},{text:'📚 أدلة وشروحات',callback_data:'tg'}],
  [{text:'🩺 مستكشف الأعطال',callback_data:'tf'},{text:'🧭 شخّص الإشارة',callback_data:'tr:q1'},{text:'📱 جهازي مدعوم؟',callback_data:'td'}],
  [{text:'🌐 صفحات الموقع (خرايط وأدوات بصرية)',callback_data:'tw'}],
  [{text:'🏠 الرئيسية',callback_data:'home'}]];

const CALCS=[['dc','🧭 زاوية الطبق'],['ds','🍽️ مقاس الطبق'],['ob','🏢 كاشف العوائق'],['mh','📏 ارتفاع العمود'],['cb','🔌 فقد الكابل'],['sp','📐 المسافة بين قمرين'],['ls','📡 تباعد العدسات'],['spl','🔀 توزيع الإشارة'],['wd','🔌 مخطط التوصيلات'],['ic','💰 تكلفة التركيب'],['pa','🎯 زوايا كل الأقمار'],['dq','🔀 DiSEqC'],['so','☀️ انقطاع الشمس']];
const GUIDES=[['gl','📡 أنواع العدسات LNB'],['gi','🔧 تركيب الطبق خطوة بخطوة'],['gm','📟 جهاز قياس الإشارة'],['gt','🔄 الطبق المتحرك (موتور)'],['ge','📄 امتدادات الملفات'],['gr','🎮 دليل الريموت'],['gd','📖 قاموس المصطلحات'],['gs','🛰️ الأقمار اللي بتنزل في مصر'],['gu','💾 فاحص الفلاشة'],['gn','📊 أرقام سات برو']];
const LINKS=[['🧙 معالج الإعداد خطوة بخطوة','wiz'],['⚡ اختبار سرعة النت','tools'],['🧭 وجّه طبقك بالبوصلة','aim'],['📶 إشارة الريسيفر لايف','signal'],['🧰 الخريطة وتقويم الشمس والرسوم','tools'],['🧪 استوديو فحص الملفات','lab'],['⭐ اعمل قايمتك','mine'],['⚖️ قارن بين قمرين','compare'],['💾 نسخة احتياطية','backup'],['🤖 المساعد الذكي','ai'],['🔀 طرق النقل','transfer'],['🆕 أحدث التغييرات','changes'],['📲 توصيل القايمة للريسيفر','how'],['🆘 عندي مشكلة','help']];

async function sendPrompt(say,env,chat,p){
  return say(env,chat,p.text,null,{force_reply:true,input_field_placeholder:'اكتب هنا',selective:false});
}
const out=(say,env,chat,text,kb)=>say(env,chat,text,kb||[BACK]);

export async function toolCb(env,chat,d,say){
  const P=d.split(':');const k=P[0];const bk=[BACK];
  if(k==='tm')return say(env,chat,TOOLS_HOME,toolsKb);
  if(k==='tc')return say(env,chat,'🧮 <b>الحاسبات</b>\nاختار حاسبة:',[...chunk(CALCS.map(c=>({text:c[1],callback_data:c[0]})),2),bk]);
  if(k==='tg')return say(env,chat,'📚 <b>أدلة وشروحات</b>\nاختار:',[...chunk(GUIDES.map(c=>({text:c[1],callback_data:c[0]})),2),bk]);
  if(k==='tw')return say(env,chat,'🌐 <b>صفحات الموقع</b>\nالحاجات دي محتاجة شاشة كبيرة أو كاميرا أو بوصلة، فبتفتح الصفحة على طول:',[...LINKS.map(l=>[{text:l[0],url:`${SITE}/#${l[1]}`}]),bk]);
  // ---- dish angle
  if(k==='dc'&&P.length===1)return say(env,chat,'🧭 <b>زاوية الطبق</b>\nاختار محافظتك:',[...cityKb('dc1'),bk]);
  if(k==='dc1')return say(env,chat,`${CITIES[+P[1]][0]}: اختار القمر:`,[...TSATS.map((s,i)=>[{text:s[0],callback_data:`dc2:${P[1]}:${i}`}]),bk]);
  if(k==='dc2'){const ci=+P[1],si=+P[2],L=look(ci,si);if(!L)return out(say,env,chat,below(ci));
    return out(say,env,chat,`🧭 <b>${esc(TSATS[si][0])}</b> من <b>${esc(CITIES[ci][0])}</b>\n\n• السمت الحقيقي (الاتجاه): <b>${eg(Math.round(L.az))}°</b> ${dirOf(L.az)}\n• ارتفاع الطبق: <b>${eg(Math.round(L.el))}°</b>\n• ميل العدسة (Skew): <b>${skewTxt(L.skew)}</b> وانت باصص للطبق\n\nلو عايز توجّه بالبوصلة والكاميرا افتح صفحة «وجّه طبقك».`,[[{text:'🧭 وجّه بالبوصلة',url:`${SITE}/#aim`}],BACK]);}
  // ---- dish size
  if(k==='ds'&&P.length===1)return say(env,chat,'🍽️ <b>مقاس الطبق</b>\nاختار محافظتك:',[...cityKb('ds1'),bk]);
  if(k==='ds1')return say(env,chat,`${CITIES[+P[1]][0]}: اختار القمر:`,[...TSATS.map((s,i)=>[{text:s[0],callback_data:`ds2:${P[1]}:${i}`}]),bk]);
  if(k==='ds2'){const ci=+P[1],si=+P[2];const d2=DISH_N[si];const size=CITIES[ci][1]>=29?d2.n:d2.s;
    return out(say,env,chat,`🍽️ <b>${eg(size)} سم</b>\nأنصح مقاس طبق لـ${esc(TSATS[si][0])} في ${esc(CITIES[ci][0])}.\n\n${d2.t} لو تقدر تجيب أكبر بـ١٠ سم هيبقى أثبت في المطر والجو الوحش. المقاسات دي لأطباق الصاج العادية، وأطباق الفايبر أحسن بنفس المقاس.`);}
  // ---- obstacle / mount height
  if((k==='ob'||k==='mh')&&P.length===1)return say(env,chat,(k==='ob'?'🏢 <b>كاشف العوائق</b>':'📏 <b>ارتفاع العمود</b>')+'\nاختار محافظتك:',[...cityKb(k+'1'),bk]);
  if(k==='ob1'||k==='mh1')return say(env,chat,`${CITIES[+P[1]][0]}: اختار القمر:`,[...TSATS.map((s,i)=>[{text:s[0],callback_data:`${k[0]+k[1]}2:${P[1]}:${i}`}]),bk]);
  if(k==='ob2'||k==='mh2'){const ci=+P[1],si=+P[2];if(!look(ci,si))return out(say,env,chat,below(ci));
    return sendPrompt(say,env,chat,prompt(`${k[0]+k[1]}|${ci}|${si}`,`اكتب <b>ارتفاع العائق فوق الطبق</b> ثم <b>مسافته عن الطبق</b> بالمتر.\nمثال: <code>6 10</code> يعني عائق ارتفاعه ٦ متر على بعد ١٠ متر.\n(رد على الرسالة دي)`));}
  // ---- cable
  if(k==='cb'&&P.length===1)return say(env,chat,'🔌 <b>فقد الكابل</b>\nنوع الكابل:',[[{text:'RG6 (الأبيض الشائع)',callback_data:'cb1:0'}],[{text:'RG11 (الأتخن)',callback_data:'cb1:1'}],[{text:'RG59 (الرفيع القديم)',callback_data:'cb1:2'}],bk]);
  if(k==='cb1')return sendPrompt(say,env,chat,prompt(`cb|${P[1]}`,`اكتب <b>طول الكابل بالمتر</b> ثم <b>عدد الوصلات</b> اللي في النص.\nمثال: <code>25 2</code>\n(رد على الرسالة دي)`));
  // ---- separation between two sats
  if(k==='sp'&&P.length===1)return say(env,chat,'📐 <b>المسافة بين قمرين</b>\nاختار القمر الأول:',[...TSATS.map((s,i)=>[{text:s[0],callback_data:`sp1:${i}`}]),bk]);
  if(k==='sp1')return say(env,chat,'القمر التاني:',[...TSATS.map((s,i)=>[{text:s[0],callback_data:`sp2:${P[1]}:${i}`}]),bk]);
  if(k==='sp2'){const a=TSATS[+P[1]],b=TSATS[+P[2]];if(a===b)return out(say,env,chat,'اختار قمرين مختلفين 😄');const sep=Math.abs(a[1]-b[1]);
    const v=sep<=3?'✅ مسافة صغيرة جدًا، ممكن تلقطهم بعدستين على طبق ٨٠ إلى ٩٠ سم.':sep<=6?'✅ مناسب لطبق واحد بعدستين، هتحتاج طبق ٩٠ سم أو أكبر وضبط دقيق.':sep<=10?'🟡 ممكن بطبق كبير (١١٠ سم+) بعدستين، بس الإشارة هتبقى أضعف شوية من الطبق المنفصل.':`🔴 المسافة كبيرة (${eg(Math.round(sep))} درجة)، الأفضل والأسهل طبقين منفصلين مع مفتاح DiSEqC.`;
    return out(say,env,chat,`📐 المسافة بين ${esc(a[0])} و ${esc(b[0])}: <b>${eg(r1(sep))}°</b>\n\n${v}`,[[{text:'📡 احسب تباعد العدسات',callback_data:`ls2:${P[1]}:${P[2]}`}],BACK]);}
  // ---- LNB spacing
  if(k==='ls'&&P.length===1)return say(env,chat,'📡 <b>تباعد العدسات</b>\nالقمر الأول:',[...TSATS.map((s,i)=>[{text:s[0],callback_data:`ls1:${i}`}]),bk]);
  if(k==='ls1')return say(env,chat,'القمر التاني:',[...TSATS.map((s,i)=>[{text:s[0],callback_data:`ls2:${P[1]}:${i}`}]),bk]);
  if(k==='ls2'){const sz=[60,80,90,110,120,150].map(x=>({text:`${eg(x)} سم`,callback_data:`ls3:${P[1]}:${P[2]}:${x}`}));return say(env,chat,'مقاس الطبق بالسنتي:',[sz.slice(0,3),sz.slice(3),bk]);}
  if(k==='ls3'){const a=TSATS[+P[1]],b=TSATS[+P[2]],D=+P[3];const d2=Math.abs(a[1]-b[1]);if(!d2)return out(say,env,chat,'اختار قمرين مختلفين.');
    const F=D*0.6,off=F*Math.tan(d2*Math.PI/180)*0.85;let m=`العدسة التانية تبعد حوالي <b>${eg(off.toFixed(1))} سم</b> عن العدسة المركزية (الفرق بين القمرين ${eg(d2.toFixed(1))}°).`;
    if(off>12||d2>10)m+='\n⚠️ المسافة كبيرة: الإشارة هتضعف على العدسة الجانبية. الأحسن طبقين منفصلين أو طبق أكبر أو موتور.';else if(D<80&&off>6)m+='\n⚠️ الطبق صغير على المسافة دي، الأفضل ٩٠ سم أو أكتر.';else m+=`\n✅ مناسبة لطبق ${eg(D)} سم. ركّب على الذراع المتعدد وظبط بالإشارة.`;
    return out(say,env,chat,`📡 ${esc(a[0])} + ${esc(b[0])}\n\n${m}`);}
  // ---- splitter
  if(k==='spl'&&P.length===1)return say(env,chat,'🔀 <b>توزيع الإشارة</b>\nعدد الريسيفرات اللي عايز توصلهم:',[[{text:'٢',callback_data:'spl1:2'},{text:'٣',callback_data:'spl1:3'},{text:'٤',callback_data:'spl1:4'},{text:'٥ أو أكتر',callback_data:'spl1:8'}],bk]);
  if(k==='spl1')return say(env,chat,'نوع العدسة عندك:',[[{text:'Single',callback_data:`spl2:${P[1]}:single`},{text:'Twin',callback_data:`spl2:${P[1]}:twin`},{text:'Quad',callback_data:`spl2:${P[1]}:quad`}],bk]);
  if(k==='spl2'){const n=+P[1],lnb=P[2];let h;
    if(n===2&&lnb!=='single')h=`✅ عدستك ${lnb} فيها مخارج تكفي: وصّل سلك مستقل من كل مخرج لكل ريسيفر، من غير أي أجهزة زيادة.`;
    else if(n===2)h='🟡 عدستك Single مخرج واحد. الحل الصح: غيّرها لـTwin (رخيصة) ووصّل سلك لكل جهاز.\n⚠️ بلاش سبليتر عادي على سلك واحد، الريسيفرين هيتخانقوا على الاستقطاب.';
    else if(n<=4&&(lnb==='quad'))h=`✅ عدستك ${lnb} تكفي: سلك مستقل من كل مخرج لكل ريسيفر.`;
    else if(n<=4)h=`🟡 محتاج عدسة Quad (٤ مخارج): سلك مستقل لكل ريسيفر، وده أنضف وأرخص حل لـ${eg(n)} أجهزة.`;
    else h='🔴 للعمارة: عدسة Quattro + سويتش Multiswitch مركزي (زي 5×8 أو 9×8)، كل شقة تاخد مخرج من السويتش. دي شغلانة فني محترف مش تركيب بيتي.';
    return out(say,env,chat,`🔀 ${h}\n\nقاعدة ذهبية: كل ريسيفر محتاج مساره المستقل للعدسة، لأن الريسيفر بيتحكم في العدسة بالفولت (١٣/١٨) ونغمة 22KHz.`);}
  // ---- wiring
  if(k==='wd'&&P.length===1)return say(env,chat,'🔌 <b>مخطط التوصيلات</b>\nكام قمر (طبق) عايز؟',[[1,2,3,4].map(n=>({text:eg(n),callback_data:`wd1:${n}`})),bk]);
  if(k==='wd1')return say(env,chat,'وكام ريسيفر؟',[[1,2,3,4,6].map(n=>({text:eg(n),callback_data:`wd2:${P[1]}:${n}`})),bk]);
  if(k==='wd2'){const ns=+P[1],nr=+P[2];let svg='',parts=[];
    const sat=i=>'🛰️ طبق '+(ns>1?eg(i+1)+' ':'')+'+ عدسة';
    if(ns===1&&nr===1){svg='🛰️ الطبق + عدسة Single\n⬇️ سلك RG6\n📺 الريسيفر';parts=['طبق بمقاس مناسب','عدسة Single','كابل RG6 بالطول المطلوب + فيشتين'];}
    else if(ns===1){const lnb=nr<=2?'Twin':nr<=4?'Quad':'Quattro + Multiswitch';svg=`🛰️ الطبق + عدسة ${lnb}\n`+Array(nr).fill(0).map((_,i)=>'⬇️ سلك '+eg(i+1)).join('  ')+'\n'+Array(nr).fill(0).map((_,i)=>'📺 ريسيفر '+eg(i+1)).join('  ');parts=['طبق بمقاس مناسب','عدسة '+lnb,eg(nr)+' كابل RG6 مستقل (واحد لكل جهاز)','فيش لكل طرف سلك'];}
    else if(nr===1){svg=Array(ns).fill(0).map((_,i)=>sat(i)).join('\n')+`\n⬇️ سلك لكل طبق\n🔀 مفتاح DiSEqC ${eg(ns)}×1\n⬇️ سلك واحد\n📺 الريسيفر`;parts=[eg(ns)+' طبق (أو طبق واحد بعدسات لو الأقمار قريبة)',eg(ns)+' عدسة Single','مفتاح DiSEqC '+eg(ns)+'×1',eg(ns+1)+' كابل RG6','فيش'];}
    else{svg=Array(ns).fill(0).map((_,i)=>sat(i)).join('\n')+'\n⬇️⬇️⬇️\n🔀 Multiswitch مركزي\n'+Array(nr).fill(0).map((_,i)=>'⬇️ لريسيفر '+eg(i+1)).join('  ');parts=[eg(ns)+' طبق بعدسات Quattro',`Multiswitch (${eg(ns*4)} مدخل × ${eg(nr)} مخرج على الأقل)`,eg(nr)+' كابل للشقق أو الأجهزة','تركيب فني محترف'];}
    return out(say,env,chat,`${svg}\n\n<b>🛒 المشتريات:</b>\n• ${parts.join('\n• ')}`+(ns>1?'\n\nفي الريسيفر: ظبط DiSEqC لكل قمر على المنفذ الصح (من حاسبة DiSEqC).':''));}
  // ---- install cost
  if(k==='ic')return sendPrompt(say,env,chat,prompt('ic','💰 <b>تكلفة التركيب</b>\nاكتب ٨ أرقام بالترتيب وبينهم مسافة:\n١) عدد الأطباق ٢) سعر الطبق ٣) سعر العدسة ٤) طول الكابل بالمتر ٥) سعر المتر ٦) عدد الريسيفرات ٧) مفتاح وفيش ومثبتات ٨) أجرة الفني\n\nمثال: <code>1 350 150 20 15 1 100 200</code>\n(رد على الرسالة دي)'));
  // ---- all sats table
  if(k==='pa'&&P.length===1)return say(env,chat,'🎯 <b>زوايا كل الأقمار</b>\nاختار محافظتك:',[...cityKb('pa1'),bk]);
  if(k==='pa1'){const ci=+P[1];const rows=TSATS.map(([n],si)=>{const L=look(ci,si);return L?`• ${esc(n)}\n   سمت <b>${eg(r1(L.az))}°</b> | ارتفاع <b>${eg(r1(L.el))}°</b> | ميل ${skewTxt(L.skew)}`:`• ${esc(n)}: تحت الأفق`;});
    return out(say,env,chat,`🎯 <b>زوايا الأقمار من ${esc(CITIES[ci][0])}</b>\n\n${rows.join('\n')}\n\nالسمت حقيقي (مش بوصلة الموبايل). للتوجيه بالبوصلة افتح «وجّه طبقك».`,[[{text:'🧭 وجّه بالبوصلة',url:`${SITE}/#aim`}],BACK]);}
  // ---- DiSEqC
  if(k==='dq')return say(env,chat,'🔀 <b>DiSEqC</b>\nكام قمر على المفتاح؟',[[2,3,4].map(n=>({text:eg(n),callback_data:`dq1:${n}`})),bk]);
  if(k==='dq1'){const n=+P[1];return sendPrompt(say,env,chat,prompt(`dq|${n}`,`اكتب أرقام الأقمار اللي على المفتاح بترتيب المداخل (مدخل ١ ثم ٢...)، من القايمة:\n${TSATS.map((s,i)=>`${eg(i+1)}) ${esc(s[0])}`).join('\n')}\n\nمثال لـ${eg(n)} أقمار: <code>${[1,2,4,5].slice(0,n).join(' ')}</code>\n(رد على الرسالة دي)`));}
  // ---- sun outage
  if(k==='so'&&P.length===1)return say(env,chat,'☀️ <b>انقطاع الشمس</b>\nاختار محافظتك:',[...cityKb('so1'),bk]);
  if(k==='so1')return say(env,chat,`${CITIES[+P[1]][0]}: اختار القمر:`,[...TSATS.map((s,i)=>[{text:s[0],callback_data:`so2:${P[1]}:${i}`}]),bk]);
  if(k==='so2'){const ci=+P[1],si=+P[2];const [,lat,lon]=CITIES[ci];const h=sunHits(lat,lon,TSATS[si][1]);
    if(!h.length)return out(say,env,chat,'✅ مفيش انقطاع شمس متوقع على القمر ده في الفترة الجاية.');
    return out(say,env,chat,`☀️ <b>أيام التشويش المتوقعة</b>\n${esc(TSATS[si][0])} من ${esc(CITIES[ci][0])}\n(بتوقيت مصر)\n\n`+h.map(x=>`• ${x.d} الساعة ${x.t}`).join('\n')+'\n\nالقناة هتشوّش أو تفصل كام دقيقة حوالين الوقت ده وبعدين ترجع لوحدها. متحركش الطبق ومتقلقش.');}
  // ---- troubleshooter
  if(k==='tr'){const id=P[1];if(TRBA[id])return out(say,env,chat,clean(TRBA[id]).replace(/«|»/g,'"'),[[{text:'🧭 شخّص من الأول',callback_data:'tr:q1'}],BACK]);
    const nd=TRB[id];if(!nd)return;return say(env,chat,`🧭 <b>${esc(nd.q)}</b>`,[...nd.opts.map(o=>[{text:o[0].slice(0,60),callback_data:`tr:${o[1]}`}]),bk]);}
  // ---- stats
  if(k==='gn'){let d;try{d=await (await fetch(`${SITE}/data/index.json`)).json();}catch(e){}
    if(!d||!d.sats)return out(say,env,chat,'مقدرتش أجيب الأرقام دلوقتي، جرّب بعد شوية.');
    return out(say,env,chat,'📊 <b>أرقام سات برو</b>\n\n'+d.sats.map(x=>`• <b>${esc(x.name)}</b>: ${eg(x.tv)} قناة`).join('\n')+(d.updated?`\n\nآخر تحديث للبيانات: ${esc(String(d.updated).slice(0,16).replace('T',' '))}`:''));}
  // ---- guides
  if(k==='gl')return say(env,chat,'📡 <b>أنواع العدسات (LNB)</b>\nاختار النوع:',[...LNBT.map((l,i)=>[{text:l[0].split('—')[0].trim(),callback_data:`gl1:${i}`}]),bk]);
  if(k==='gl1'){const l=LNBT[+P[1]];return out(say,env,chat,`<b>${esc(l[0])}</b>\n${esc(clean(l[1]))}`,[[{text:'📡 كل الأنواع',callback_data:'gl'}],BACK]);}
  if(k==='gi')return out(say,env,chat,'🔧 <b>تركيب الطبق خطوة بخطوة</b>\n\n'+INST.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}`).join('\n\n'));
  if(k==='gm')return out(say,env,chat,'📟 <b>جهاز قياس الإشارة</b>\n\n'+METER.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}`).join('\n\n'));
  if(k==='gt')return out(say,env,chat,'🔄 <b>الطبق المتحرك (موتور)</b>\n\n'+MOTOR.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}`).join('\n\n'));
  if(k==='ge')return out(say,env,chat,'📄 <b>امتدادات الملفات</b>\n\n'+EXTS.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}\n${esc(clean(s[2]||''))}`).join('\n\n'));
  if(k==='gr')return out(say,env,chat,'🎮 <b>دليل الريموت</b>\n\n'+REM.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}`).join('\n\n'));
  if(k==='gd')return out(say,env,chat,'📖 <b>قاموس المصطلحات</b>\n\n'+TERMS.map(s=>`<b>${esc(s[0])}</b>\n${esc(clean(s[1]))}`).join('\n\n'));
  if(k==='gs')return out(say,env,chat,'🛰️ <b>الأقمار اللي بتنزل في مصر</b>\n\n• <b>نايل سات (7° غربًا)</b>: الأساسي في مصر، إشارة قوية في كل مكان.\n• <b>بدر / عرب سات (26° شرقًا)</b> و<b>سهيل سات (25.5° شرقًا)</b>: كويسين وقريبين من بعض.\n• <b>هوتبيرد (13° شرقًا)</b>: كويس في الشمال، أضعف في الصعيد.\n• <b>ترك سات (42° شرقًا)</b> و<b>ياه سات (52.5° شرقًا)</b>: محتاجين طبق أكبر شوية.\n• <b>أسترا (19.2° شرقًا)</b>: موجّه لأوروبا، محتاج طبق كبير جدًا.\n\nالقنوات المجانية بس. اضغط «حمّل قايمة القنوات» من الرئيسية.');
  if(k==='gu')return out(say,env,chat,'💾 <b>فاحص الفلاشة</b>\nقبل ما تنقل أي ملف للريسيفر:\n\n١) الفلاشة تكون <b>FAT32</b> (مش NTFS ولا exFAT)، وده أهم سبب إن الريسيفر مايشوفهاش.\n٢) حجم صغير (٨ أو ١٦ جيجا) أضمن مع الأجهزة القديمة.\n٣) حط الملف في أول الفلاشة، مش جوه فولدر.\n٤) اسم الملف بحروف إنجليزي وأرقام بس.\n٥) لو بتوصلها بالموبايل استخدم كابل OTG.\n\nلو الريسيفر مش شايفها، جرّب فلاشة تانية أصغر وفورمات FAT32.');
  // ---- faults
  if(k==='tf')return say(env,chat,'🩺 <b>مستكشف الأعطال</b>\nاختار المشكلة، أو اكتب كلمة زي «تقطيع» أو «مفيش إشارة» وأنا ألاقيها:',[...FAULTS.map((f,i)=>[{text:f[0].slice(0,40),callback_data:`tf1:${i}`}]),[{text:'🔎 دوّر بكلمة',callback_data:'tfq'}],bk]);
  if(k==='tf1'){const f=FAULTS[+P[1]];if(!f)return;return out(say,env,chat,`🩺 <b>${esc(f[0])}</b>\n\n${esc(clean(f[1]))}`,[[{text:'🩺 كل الأعطال',callback_data:'tf'}],BACK]);}
  if(k==='tfq')return sendPrompt(say,env,chat,prompt('tfq','اكتب كلمة عن المشكلة (مثال: تقطيع، إشارة، فلاشة).\n(رد على الرسالة دي)'));
  // ---- devices
  if(k==='td')return sendPrompt(say,env,chat,prompt('td','📱 اكتب اسم الريسيفر أو جزء منه (مثال: وان ستار، ستارسات، تايجر) وأقولك إيه الملف المناسب.\n(رد على الرسالة دي)'));
}

function devSearch(q){const nq=q.toLowerCase();return DEVICES.filter(d=>(d.n+' '+d.p).toLowerCase().includes(nq)).slice(0,6);}

// returns a promise if handled, otherwise undefined
export async function toolReply(env,chat,text,markerSrc,say){
  const m=/⟦([a-z]+)\|?([^⟧]*)⟧/.exec(markerSrc||'');if(!m)return;
  const k=m[1],A=m[2].split('|');const n=nums(text);const bk=[BACK];
  if(k==='tfq'){const q=text.trim();const r=FAULTS.filter(f=>(f[0]+f[1]).toLowerCase().includes(q.toLowerCase())).slice(0,4);
    if(!r.length)return say(env,chat,'مالقيتش عطل بالكلمة دي 🤔 جرّب كلمة تانية أو شوف القايمة.',[[{text:'🩺 قايمة الأعطال',callback_data:'tf'}],bk]);
    return say(env,chat,r.map(f=>`🩺 <b>${esc(f[0])}</b>\n${esc(clean(f[1]))}`).join('\n\n'),[[{text:'🩺 قايمة الأعطال',callback_data:'tf'}],bk]);}
  if(k==='td'){const q=text.trim();if(q.length<2)return say(env,chat,'اكتب اسم الجهاز أطول شوية.');const r=devSearch(q);
    if(!r.length)return say(env,chat,'مالقيتش الجهاز ده في القايمة 🤔 جرّب جزء تاني من الاسم. لو مش متأكد اختار «الجدول المطبوع PDF» من تحميل القنوات، بيشتغل مع أي جهاز.',[[{text:'📥 حمّل قايمة القنوات',callback_data:'dl'}],bk]);
    return say(env,chat,r.map(d=>`📱 <b>${esc(d.n)}</b>\nالملف المناسب: <b>${esc(d.f)}</b>\n${esc(clean(d.p))}`).join('\n\n'),[[{text:'📥 حمّل قايمة القنوات',callback_data:'dl'}],bk]);}
  if(k==='ob'||k==='mh'){if(n.length<2||!(n[0]>=0&&n[1]>0))return say(env,chat,'مفهمتش الأرقام 🤔 اكتب رقمين زي: <code>6 10</code>');
    const ci=+A[0],si=+A[1],h=n[0],d=n[1],L=look(ci,si);if(!L)return say(env,chat,below(ci),[bk[0]]);
    const rad=Math.PI/180,deg=180/Math.PI;
    if(k==='ob'){const ang=Math.atan(h/d)*deg,clear=L.el-ang;let v,ex;
      if(clear>=3){v='✅ مفيش مشكلة، العائق مش حاجب القمر';ex=`عندك فرق أمان ${eg(r1(clear))}° فوق العائق. ركّب براحتك.`;}
      else if(clear>=0){v='🟡 على الحد، ممكن يلقط بس أي حاجة ممكن تحجب';ex=`الفرق ${eg(r1(clear))}° بس. الأفضل ترفع الطبق أو تبعده شوية عشان تاخد هامش أمان ٣° على الأقل.`;}
      else{const need=Math.tan((L.el+3)*rad)*d-h;v='🔴 العائق حاجب القمر';ex=`العائق أعلى من خط الرؤية بـ${eg(r1(Math.abs(clear)))}°. الحلول: ارفع الطبق <b>${eg(Math.ceil(need*10)/10)} متر</b> على الأقل فوق مستواه الحالي، أو انقله لمكان تاني يشوف القمر.`;}
      return say(env,chat,`🏢 <b>كاشف العوائق</b>\n${esc(TSATS[si][0])} من ${esc(CITIES[ci][0])}\n\n• ارتفاع القمر: <b>${eg(r1(L.el))}°</b>\n• زاوية قمة العائق: <b>${eg(r1(ang))}°</b>\n\n<b>${v}</b>\n${ex}`,[bk[0]]);}
    const need=Math.tan((L.el+3)*rad)*d,free=h-need;
    const v=free>=0?`✅ الطبق على ارتفاع ${eg(h)}م يكفي، العائق مش هيحجب (هامش أمان ${eg(r1(free))}م)`:`🔴 لازم ترفع الطبق لـ ${eg(Math.ceil(need*10)/10)} متر على الأقل\nيعني زيادة ${eg(Math.ceil((need-h)*10)/10)} متر عن الارتفاع اللي كتبته.`;
    return say(env,chat,`📏 <b>ارتفاع العمود</b>\n• ارتفاع القمر من ${esc(CITIES[ci][0])}: <b>${eg(r1(L.el))}°</b>\n• أقل ارتفاع للطبق (مع ٣° أمان): <b>${eg(Math.ceil(need*10)/10)} م</b>\n\n${v}`,[bk[0]]);}
  if(k==='cb'){if(!(n[0]>0))return say(env,chat,'اكتب طول الكابل بالمتر الأول، مثال: <code>25 2</code>');
    const CAB=[['RG6',31],['RG11',21],['RG59',40]][+A[0]]||['RG6',31];const len=n[0],conn=n[1]||0;const loss=len*CAB[1]/100+conn*0.5;let v,ex;
    if(loss<15){v='✅ ممتاز، الإشارة هتوصل قوية';ex='الفقد قليل، الكابل ده مناسب جدًا للمسافة دي.';}
    else if(loss<23){v='🟡 شغال بس على الحد';ex='الفقد متوسط. قلل الوصلات قد ما تقدر، ولو لسه بتركب جديد فكّر في كابل أتخن (RG11).';}
    else{v='🔴 الفقد كبير، الإشارة غالبًا هتضعف';ex='الحلول بالترتيب: ١) استخدم كابل RG11 بدل الحالي ٢) قصّر المسافة ٣) شيل أي وصلات في النص وخلي الكابل قطعة واحدة.';}
    return say(env,chat,`🔌 <b>فقد الكابل</b>\nكابل ${CAB[0]} ${eg(len)} متر + ${eg(conn)} وصلة\n\nإجمالي الفقد: <b>${eg(r1(loss))} dB</b>\n\n<b>${v}</b>\n${ex}`,[bk[0]]);}
  if(k==='ic'){if(n.length<8)return say(env,chat,'محتاج ٨ أرقام بالترتيب، مثال: <code>1 350 150 20 15 1 100 200</code>');
    const g=i=>n[i]||0;const items=[['الأطباق',g(0)*g(1)],['العدسات',g(0)*g(2)],['الكابل',g(3)*g(4)*Math.max(1,g(5))],['مفتاح وفيش ومثبتات',g(6)],['أجرة الفني',g(7)]];const tot=items.reduce((a,b)=>a+b[1],0);
    return say(env,chat,`💰 <b>تكلفة التركيب</b>\n\n${items.map(i=>`• ${i[0]}: ${eg(Math.round(i[1]))} جنيه`).join('\n')}\n\n<b>الإجمالي: ${eg(Math.round(tot))} جنيه</b>`,[bk[0]]);}
  if(k==='dq'){const cnt=+A[0];const idx=n.map(x=>x-1).filter(i=>TSATS[i]);if(idx.length<2)return say(env,chat,'اكتب أرقام قمرين على الأقل من القايمة، مثال: <code>1 2</code>');
    const rows=idx.slice(0,cnt).map((si,i)=>[i+1,TSATS[si][0]]);const names=rows.map(r=>r[1]);const dups=names.filter((x,i)=>names.indexOf(x)!==i);
    const sw=rows.length<=2?'٢×١':'٤×١';
    let h=rows.map(r=>`🔌 سلك قمر <b>${esc(r[1])}</b> في مدخل <b>${eg(r[0])}</b>\n   في إعدادات القمر بالريسيفر: DiSEqC 1.0 ← Port <b>${eg(r[0])}</b>`).join('\n\n');
    return say(env,chat,`🔀 <b>DiSEqC</b>\nمفتاح مناسب: <b>${sw}</b>\n\n${h}${dups.length?'\n\n⚠️ في قمر مكرر في أكتر من مدخل.':''}\n\nلو الريسيفر مايغيرش القمر، جرّب DiSEqC 1.1 أو شوف إن المفتاح شغال.`,[bk[0]]);}
}

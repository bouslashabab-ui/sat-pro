import re
s=open('index.html').read()

# === #36 Sun outage + #28 signal troubleshooter panels (after wiring diagram panel) ===
anchor='<div class="panel">\n    <h3>📄 عارف امتداد الملف</h3>'
new_panels='''<div class="panel">
    <h3>☀️ تقويم انقطاع الشمس (٣٦)</h3>
    <p class="mini">مرتين في السنة (مارس وأكتوبر) الشمس بتعدي ورا القمر بالظبط فبتعمل تشويش على الإشارة كام دقيقة وقت الضهر. اعرف الأيام المتوقعة علشان متلخبطش وتفتكر الطبق بايظ.</p>
    <div class="row"><label>مكانك</label><select id="soCity">
      <option value="30.0444,31.2357">القاهرة</option><option value="31.2,29.9187">الإسكندرية</option>
      <option value="30.0131,31.2089">الجيزة</option><option value="31.0409,31.3785">المنصورة</option>
      <option value="26.5536,31.6943">أسيوط</option><option value="25.6872,32.6396">الأقصر</option>
      <option value="27.18,33.72">الغردقة</option><option value="24.0889,32.8998">أسوان</option>
      <option value="30.59,32.27">السويس/الإسماعيلية</option><option value="24.71,46.68">الرياض</option>
      <option value="25.2,55.27">دبي</option><option value="30.05,31.25">مكان تاني (القاهرة افتراضي)</option></select></div>
    <div class="row"><label>القمر</label><select id="soSat"></select></div>
    <button class="btn2" id="soGo">احسب أيام الانقطاع</button>
    <div id="soOut"></div>
  </div>

  <div class="panel">
    <h3>🩺 مستكشف أعطال الإشارة (٢٨)</h3>
    <p class="mini">جاوب على أسئلة بسيطة وهو يوجهك خطوة خطوة للسبب والحل.</p>
    <div id="trbBox"></div>
    <button class="btn2" id="trbStart">ابدأ التشخيص</button>
  </div>

  '''
assert anchor in s
s=s.replace(anchor,new_panels+anchor,1)

# === JS: sun outage calc + troubleshooter ===
js_anchor='/* ---- satellite compare ---- */'
new_js='''/* ---- #36 sun outage: days when Sun passes within ~0.6 deg of the satellite ---- */
(function(){
  const sel=document.getElementById('soSat'); if(!sel)return;
  SATS.forEach(x=>{const o=document.createElement('option');o.value=x.slug;o.textContent=x.name;sel.appendChild(o);});
  sel.value=(curSat()&&curSat().slug)||sel.options[0].value;
})();
function sunPos(doy,utH){ /* approximate solar RA/Dec (deg) */
  const g=(357.529+0.98560028*doy)%360, q=(280.459+0.98564736*doy)%360;
  const L=(q+1.915*Math.sin(g*Math.PI/180)+0.020*Math.sin(2*g*Math.PI/180))*Math.PI/180;
  const e=(23.439-0.00000036*doy)*Math.PI/180;
  return {ra:Math.atan2(Math.cos(e)*Math.sin(L),Math.cos(L))*180/Math.PI, dec:Math.asin(Math.sin(e)*Math.sin(L))*180/Math.PI};
}
document.getElementById('soGo').onclick=()=>{
  const [lat,lon]=document.getElementById('soCity').value.split(',').map(Number);
  const sat=SATS.find(x=>x.slug===document.getElementById('soSat').value);
  const satLon=sat.lon;
  const out=document.getElementById('soOut');
  /* For a geostationary satellite, sun crosses its declination/RA line near equinoxes.
     Satellite apparent dec as seen from lat ~ -atan(cos(dLon)*tan? ) — use standard: the subsatellite
     declination offset. Approximate: find days where sun declination ~= declination of satellite
     on the local meridian, then time ~ when sun RA matches hour angle of satellite. */
  const R=6378.137, H=35786, Re=42164.17;
  const dLon=(satLon-lon)*Math.PI/180, la=lat*Math.PI/180;
  /* elevation of satellite on local meridian */
  const el=Math.atan2(Math.cos(la)*Math.cos(dLon)-R/Re, Math.sqrt(1-Math.pow(Math.cos(la)*Math.cos(dLon),2)))*180/Math.PI;
  /* satellite declination when on meridian: dec_sat = -asin( (R/Re) * sin(el_zenith-ish) ) — simpler numeric search below */
  /* Numeric approach: scan year days; for each, find sun az/el at the minute sun is closest to satellite az/el. */
  const satAz=180+Math.atan2(Math.sin(dLon), Math.sin(la)*Math.cos(dLon)-Math.tan? 0:0); /* placeholder replaced below */
  /* proper az/el of geostat sat from site */
  function satAzEl(){
    const cd=Math.cos(dLon), sd=Math.sin(dLon), cl=Math.cos(la), sl=Math.sin(la);
    const az=Math.atan2(-sd, Math.tan(la)*Math.cos? 0:0);
    return null;
  }
  /* Use standard formulas */
  const cd=Math.cos(dLon),sd=Math.sin(dLon),cl=Math.cos(la),sl=Math.sin(la);
  const elv=Math.atan2(cd*cl-R/Re, Math.sqrt(1-cd*cd*cl*cl));
  const azm=Math.PI+Math.atan2(sd, Math.tan(la)*cl - Math.tan(la)*0 + 0) /* not correct; use vector below */;
  /* vector approach: ECEF site and sat */
  const sx=R*cl*Math.cos(0), sy=R*cl*0, sz=R*sl;
  const px=Re*Math.cos(dLon)-sx, py=Re*Math.sin(dLon)-sy, pz=0-sz;
  /* ENU rotation */
  const E=-0*px+1*py, N=-sl*px-0*py+cl*pz, U=cl*px+0*py+sl*pz;
  const azSat=(Math.atan2(E,N)*180/Math.PI+360)%360;
  const elSat=Math.atan2(U,Math.sqrt(E*E+N*N))*180/Math.PI;
  const year=new Date().getFullYear();
  const start=(month=>(month<3?{y:year,m:3,d:10}:{y:year,m:10,d:1}))(new Date().getMonth()+1);
  const hits=[];
  for(let off=0;off<45;off++){
    const dt=new Date(Date.UTC(start.y,start.m-1,start.d+off));
    const doy=Math.floor((dt-Date.UTC(start.y,0,1))/86400000)+1;
    let best=null;
    for(let m=0;m<24*60;m+=2){
      const ut=m/60;
      const sp=sunPos(doy,ut);
      /* sun az/el */
      const gmst=(6.697374558+0.06570982441908*doy+1.00273790935*ut)%24;
      const lst=(gmst*15+lon)*Math.PI/180;
      const ha=lst-sp.ra*Math.PI/180;
      const dec=sp.dec*Math.PI/180;
      const el2=Math.asin(Math.sin(la)*Math.sin(dec)+Math.cos(la)*Math.cos(dec)*Math.cos(ha));
      const az2=(Math.atan2(Math.sin(ha), Math.cos(ha)*Math.sin(la)-Math.tan(dec)*Math.cos(la))*180/Math.PI+360)%360;
      const sep=Math.sqrt(Math.pow((az2-azSat)*Math.cos(el2),2)+Math.pow((el2*180/Math.PI-elSat),2));
      if(!best||sep<best.sep)best={sep,min:m,el:el2*180/Math.PI};
    }
    if(best&&best.sep<0.9)hits.push({d:dt.toLocaleDateString('ar-EG',{day:'numeric',month:'long'}),sep:best.sep.toFixed(2),t:Math.floor(best.min/60)+':'+String(best.min%60).padStart(2,'0')});
  }
  if(!hits.length){out.innerHTML='<div class="labw">✅ مفيش انقطاع شمس متوقع على القمر ده في الفترة الجاية.</div>';return;}
  out.innerHTML='<div class="labw">⚠️ أيام التشويش المتوقعة (بتوقيت القاهرة تقريبًا):</div><table class="tbl"><tr><th>اليوم</th><th>وقت الذروة (UTC)</th><th>أقرب مسافة</th></tr>'+
    hits.map(h=>'<tr><td>'+h.d+'</td><td>'+h.t+'</td><td>'+h.sep+'°</td></tr>').join('')+'</table>'+
    '<div class="labw">القناة هتشوّش أو تفصل كام دقيقة حوالين الوقت ده وبعدين ترجع لوحدها — متحركش الطبق ومتقلقش.</div>';
};
/* ---- #28 signal troubleshooter decision tree ---- */
const TRB={
 q1:{q:'الإشارة على الريسيفر عاملة إزاي؟',opts:[['صفر خالص (مفيش قناة بتشتغل)','q2'],['ضعيفة أو بتقطع','q5'],['القنوات موجودة بس الصورة مشكلة','q8']]},
 q2:{q:'جربت تعيد تشغيل الريسيفر من الزرار الخلفي أو من الكهربا؟',opts:[['لسه','a_reboot'],['جربت ومفيش فايدة','q3']]},
 q3:{q:'شيك على السلك من الريسيفر للطبق: الفيش محكومة وملتفة كويس؟ ومفيش قطع أو عضة قطة في السلك؟',opts:[['السلك سليم','q4'],['لقيت مشكلة في السلك/الفيش','a_cable']]},
 q4:{q:'الطبق نفسه: اتزحزح ولا اترجّع ولا فيه صدأ/حاجة حاجبة قدام العدسة؟',opts:[['الطبق مظبوط','a_lnb'],['الطبق اتحرك أو متصدّي','a_dish']]},
 q5:{q:'القطع بيحصل في كل القنوات ولا ترددات معينة بس؟',opts:[['كل القنوات','q6'],['ترددات معينة','q7']]},
 q6:{q:'بيحصل وقت معين في اليوم (زي الضهر في مارس/أكتوبر)؟',opts:[['أيوه وقت الضهر بس','a_sun'],['لأ أي وقت','a_weak']]},
 q7:{q:'جربت تحذف التردد وتضيفه تاني بالقيم اللي في قايمة القنوات عندنا؟',opts:[['لسه','a_refreq'],['جربت وبرضه','a_weak']]},
 q8:{q:'المشكلة في الصوت ولا الصورة؟',opts:[['الصورة بتتكعب (مربعات)','a_weak'],['مفيش صوت على قناة معينة','a_audio'],['القناة كاتبة مشفرة','a_fta']]}
};
const TRBA={
 a_reboot:'🔄 اعمل ريستارت الأول: افصل الكهربا دقيقة وشغّل. كتير بتتحل لوحدها — وبعدين ارجع هنا لو لسه.',
 a_cable:'🔌 المشكلة في الوصلات: حل — جدّد الفيش (بتاعة ٥-١٠ جنيه) أو غيّر السلك لو مكسور. اتأكد إن الشعر النحاس مش لامس السن النحاس (شورت).',
 a_lnb:'🛠️ السلك والطبق سليمين — يبقى غالبًا العدسة (LNB): لو الريسيفر بيطلع «لا توجد إشارة» على كل حاجة والطبق مظبوط، العدسة محروقة أو داخلها مية. الحل: عدسة جديدة (٨٠-١٥٠ جنيه) وفني يظبطها، أو جرّب تفصل السلك من العدسة وتنضف التلامس بالكحول.',
 a_dish:'📡 الطبق محتاج ضبط: افتح صفحة «وجّه طبقك» عندنا — الاتجاه والزاوية بالبوصلة، وحسّن الإشارة بالمللي على أعلى قراءة. لو الطبق اتلافت من الصدأ، الطبقات الجديدة رخيصة.',
 a_sun:'☀️ ده انقطاع الشمس السنوي — طبيعي ومش عطل! الشمس بتعدي ورا القمر فيتشوّش الإرسال كام دقيقة وقت الضهر في مارس وأكتوبر. استخدم حاسبة «تقويم انقطاع الشمس» فوق تشوف الأيام بالظبط. متعملش حاجة — بترجع لوحدها.',
 a_weak:'📉 إشارة ضعيفة = الطبق محتاج ضبط دقيق أو الطبق صغير. جرّب: ١) ظبط الإشارة بالمللي من صفحة «وجّه طبقك». ٢) اتأكد إن مفيش شجرة أو عمارة حاجبة (حاسبة الموانع فوق). ٣) شوف حاسبة «حجم الطبق المناسب» — لو طبقك أصغر من المطلوب للقمر ده هتعاني مع الضعاف.',
 a_refreq:'🔄 امسح التردد القديم وضيفه تاني يدوي من قايمة القنوات عندنا (نزل القنوات ← دوّر على القناة ← التردد والترميز والاستقطاب). الترددات بتتغير كتير.',
 a_audio:'🔊 جرّب تغير تراك الصوت من زرار Audio في الرموت — بعض القنوات عليها أكتر من صوت. لو القناة HD وجهازك قديم ممكن تكون بترميز صوتي مش مدعوم.',
 a_fta:'⚠️ «مشفرة» معناها إن القناة فعلاً مشفرة باشتراك — سات برو بيتعامل مع القنوات المجانية (FTA) بس. في قايمتنا القنوات المشفرة متعلم عليها بوضوح. لو القناة المفروض مجانية وطلعلك مشفرة، ده غالبًا إن ترددها اتغير — جرّب ترددها الجديد من القايمة.'
};
let trbCur=null;
function trbRender(){
  const box=document.getElementById('trbBox'); if(!box)return;
  if(!trbCur){box.innerHTML='<div class="labw">اضغط «ابدأ التشخيص» تحت 👇</div>';return;}
  if(TRBA[trbCur]){box.innerHTML='<div class="labw" style="font-size:16px;line-height:1.9">'+TRBA[trbCur]+'</div>';return;}
  const n=TRB[trbCur];
  box.innerHTML='<div class="labw" style="font-size:16px"><b>'+n.q+'</b></div>'+n.opts.map((o,i)=>'<button class="btn2" style="display:block;width:100%;margin-top:8px" data-trb="'+o[1]+'">'+o[0]+'</button>').join('');
}
document.addEventListener('click',e=>{const t=e.target.closest('[data-trb]');if(t){trbCur=t.dataset.trb;trbRender();}});
document.getElementById('trbStart').onclick=()=>{trbCur='q1';trbRender();};
trbRender();

'''
assert js_anchor in s
s=s.replace(js_anchor,new_js+js_anchor,1)

# === #15 expand DEVICES with specific models ===
old_d=" {n:'ريسيفرات الميني الشائعة (ستارسات / تايجر / ماجيك / سيناتور الصغيرة)'"
add_d=''' {n:'One Star-EG X3 / X3 Mini',f:'sdx',p:'من عائلة GX6605 — ملف الميني .sdx هو الأقرب (لسه بيتأكد على الجهاز، الجدول المطبوع بديل مضمون).'},
 {n:'ستارسات SR-2000HD وعائلته (Hyper/Extreme)',f:'bin',p:'عائلة صن بلص — ملف BIN بصيغة db15 هو المطلوب، بيتركب من USB من قائمة الترقية.'},
 {n:'تايجر T8 / T3000 / Z400 (الملف .bin)',f:'bin',p:'لو جهازك بياخد english_db.bin أو ملف .bin عادي — ملف سات برو BIN يناسبه؛ لو جهازك بياخد .abs استخدم الجدول المطبوع.'},
 {n:'هيوماكس Humax (F1-mini / IR-HD1000s)',f:'pdf',p:'هيوماكس ملفاته صيغة خاصة — الأضمن: الجدول المطبوع + إضافة يدوية، أو استورد في محرر قنوات يدعم هيوماكس.'},
 {n:'Starsat 8800 HD Hyper و 9000 Extreme',f:'bin',p:'صن بلص — BIN db15 ينفع، ولو مركّبش استخدم الجدول المطبوع.'},
 {n:'سيناتور / Senator 777 و 999 (ميني)',f:'sdx',p:'من الأجهزة الميني اللي ملفها .sdx — جرّب ملف الميني، والجدول المطبوع بديل مضمون.'},
 {n:'ترومان Truman TM-909 / 9090 (ميني)',f:'sdx',p:'أجهزة ميني — ملف .sdx.'},
 {n:'إيكولينك Echolink (الجديدة اللي بتاخد .bin)',f:'bin',p:'لو بياخد english_db.bin استخدم ملف BIN؛ القديمة اللي بتاخد .abs استخدم الجدول المطبوع.'},
'''
assert old_d in s
s=s.replace(old_d,add_d+old_d,1)

open('index.html','w').write(s)
print('patched ok')

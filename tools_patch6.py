#!/usr/bin/env python3
"""Patch index.html: technician calculators —
#35 satellite separation, #34 mount/obstacle height, #32 splitter, #31 wiring diagram."""
site = '/home/sandbox/nilesat/site/index.html'
src = open(site, encoding='utf-8').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'match count %d for: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

rep("""  <div class="panel">
    <h3>📄 عارف امتداد الملف</h3>""",
"""  <div class="panel">
    <h3>📐 حاسبة المسافة بين قمرين</h3>
    <p class="mini">عايز تستقبل قمرين بطبق واحد بعدستين؟ شوف المسافة بينهم مناسبة ولا لأ.</p>
    <div class="cmp-sel"><select id="spSat1"></select><select id="spSat2"></select></div>
    <button class="btn2" id="spGo">احسب</button>
    <div id="spOut"></div>
  </div>

  <div class="panel">
    <h3>📏 حاسبة ارتفاع العمود</h3>
    <p class="mini">قدامك سور أو مبنى؟ احسب أقل ارتفاع للطبق عشان يشوف القمر من فوقه.</p>
    <div class="cmp-sel"><select id="mhCity"></select><select id="mhSat"></select></div>
    <div class="cmp-sel">
      <input id="mhH" type="number" min="0" max="200" step="0.5" placeholder="ارتفاع السور/المبنى عن الأرض بالمتر" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
      <input id="mhD" type="number" min="1" max="500" step="0.5" placeholder="مسافة الطبق منه بالمتر" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
    </div>
    <button class="btn2" id="mhGo">احسب الارتفاع</button>
    <div id="mhOut"></div>
  </div>

  <div class="panel">
    <h3>🔀 حاسبة توزيع الإشارة (سبليتر/سويتش)</h3>
    <p class="mini">عايز تشغّل كام ريسيفر من نفس الطبق؟ قولي العدد وهقولك الطريقة الصح وأسهل حل.</p>
    <div class="cmp-sel">
      <select id="splN">
        <option value="2">ريسيفرين</option>
        <option value="3">٣ ريسيفرات</option>
        <option value="4">٤ ريسيفرات</option>
        <option value="8">٨ ريسيفرات أو أكتر (عمارة)</option>
      </select>
      <select id="splLnb">
        <option value="single">العدسة الحالية Single (مخرج واحد)</option>
        <option value="twin">Twin (مخرجين)</option>
        <option value="quad">Quad (٤ مخارج)</option>
      </select>
    </div>
    <button class="btn2" id="splGo">إزاي أوزّع؟</button>
    <div id="splOut"></div>
  </div>

  <div class="panel">
    <h3>🔌 مخطط التوصيلات</h3>
    <p class="mini">ارسم تركيبتك: قمر أو أكتر، مفتاح DiSEqC أو لأ، وعدد الريسيفرات — وهطلعلك الرسمة والمشتريات.</p>
    <div class="cmp-sel">
      <select id="wdSats"><option value="1">قمر واحد</option><option value="2">قمرين</option><option value="3">٣ أقمار</option><option value="4">٤ أقمار</option></select>
      <select id="wdRx"><option value="1">ريسيفر واحد</option><option value="2">ريسيفرين</option><option value="3">٣ ريسيفرات</option><option value="4">٤ ريسيفرات</option></select>
    </div>
    <button class="btn2" id="wdGo">ارسم التوصيلات</button>
    <div id="wdOut"></div>
  </div>

  <div class="panel">
    <h3>📄 عارف امتداد الملف</h3>""")

rep("""  // file extensions
  const EXTS=""",
"""  // satellite separation (#35)
  const spS1=document.getElementById('spSat1'),spS2=document.getElementById('spSat2');
  TSATS.forEach((s,i)=>{spS1.appendChild(new Option(s[0],i));spS2.appendChild(new Option(s[0],i));});
  spS2.value=1;
  document.getElementById('spGo').onclick=()=>{
    const out=document.getElementById('spOut');
    const a=TSATS[+spS1.value],b=TSATS[+spS2.value];
    if(a===b){out.innerHTML='<div class="labw" style="margin-top:10px">اختار قمرين مختلفين 😄</div>';return;}
    const sep=Math.abs(a[1]-b[1]);
    let verdict;
    if(sep<=3)verdict='✅ مسافة صغيرة جدًا — ممكن تلقطهم بعدستين على طبق ٨٠-٩٠ سم (أو عدسة واحدة مركبة لو قريبين أوي).';
    else if(sep<=6)verdict='✅ مناسب لطبق واحد بعدستين — هتحتاج طبق ٩٠ سم أو أكبر وضبط دقيق.';
    else if(sep<=10)verdict='🟡 ممكن بطبق كبير (١١٠ سم+) بعدستين — بس الإشارة هتبقى أضعف شوية من الطبق المنفصل.';
    else verdict='🔴 المسافة كبيرة ('+egNum(Math.round(sep))+' درجة) — الأفضل والأسهل طبقين منفصلين مع مفتاح DiSEqC.';
    out.innerHTML='<div class="labc" style="margin-top:12px"><div><b>'+egNum(Math.round(sep*10)/10)+'°</b><span>المسافة الزاوية بين '+a[0]+' و '+b[0]+'</span></div></div><div class="mini" style="margin-top:8px">'+verdict+'</div>';
  };
  // mount height (#34)
  const mhC=document.getElementById('mhCity'),mhS=document.getElementById('mhSat');
  CITIES.forEach((c,i)=>mhC.appendChild(new Option(c[0],i)));
  TSATS.forEach((s,i)=>mhS.appendChild(new Option(s[0],i)));
  document.getElementById('mhGo').onclick=()=>{
    const out=document.getElementById('mhOut');
    const h=parseFloat(document.getElementById('mhH').value),d=parseFloat(document.getElementById('mhD').value);
    if(!(h>=0&&d>0)){out.innerHTML='<div class="labw" style="margin-top:10px">⚠️ اكتب ارتفاع العائق ومسافته الأول.</div>';return;}
    const [,lat,lon]=CITIES[+mhC.value],[,slon]=TSATS[+mhS.value];
    const rad=Math.PI/180,deg=180/Math.PI,la=lat*rad,dL=(slon-lon)*rad;
    const c=Math.cos(dL)*Math.cos(la);
    if(c<0.15127){out.innerHTML='<div class="labw" style="margin-top:10px">⚠️ القمر ده تحت الأفق من '+CITIES[+mhC.value][0]+' أصلًا.</div>';return;}
    const el=Math.atan((c-0.15127)/Math.sqrt(1-c*c))*deg;
    const need=Math.tan((el+3)*rad)*d;
    const free=h-need;
    let verdict;
    if(free>=0)verdict='<h4 style="color:var(--ok);margin-top:8px">✅ الطبق على ارتفاع '+egNum(h)+'م يكفي — العائق مش هيحجب (مع هامش أمان '+egNum(Math.round(free*10)/10)+'م)</h4>';
    else verdict='<h4 style="color:#ff8080;margin-top:8px">🔴 لازم ترفع الطبق لـ '+egNum(Math.ceil(need*10)/10)+' متر على الأقل</h4><div class="mini">يعني زيادة '+egNum(Math.ceil((need-h)*10)/10)+' متر عن الارتفاع اللي كتبته — أو قلل المسافة من العائق.</div>';
    out.innerHTML='<div class="labc" style="margin-top:12px"><div><b>'+egNum(Math.round(el*10)/10)+'°</b><span>ارتفاع القمر من '+CITIES[+mhC.value][0]+'</span></div><div><b>'+egNum(Math.ceil(need*10)/10)+' م</b><span>أقل ارتفاع للطبق (مع ٣° أمان)</span></div></div>'+verdict;
  };
  // splitter (#32)
  document.getElementById('splGo').onclick=()=>{
    const out=document.getElementById('splOut');
    const n=+document.getElementById('splN').value,lnb=document.getElementById('splLnb').value;
    let h='';
    if(n===2&&lnb!=='single')h='✅ عدستك '+lnb+' فيها مخارج تكفي: وصّل سلك مستقل من كل مخرج لكل ريسيفر — من غير أي أجهزة زيادة.';
    else if(n===2)h='🟡 عدستك Single مخرج واحد. الحل الصح: غيّرها لـTwin (رخيصة) ووصّل سلك لكل جهاز.<br>⚠️ بلاش سبليتر عادي على سلك واحد — الريسيفرين هيتخانقوا على الاستقطاب (لو واحد شغال رأسي والتاني أفقي واحد فيهم هيفصل).';
    else if(n<=4&&(lnb==='quad'||(n<=2&&lnb==='twin')))h='✅ عدستك '+lnb+' تكفي: سلك مستقل من كل مخرج لكل ريسيفر.';
    else if(n<=4)h='🟡 محتاج عدسة Quad (٤ مخارج) — سلك مستقل لكل ريسيفر، وده أنضف وأرخص حل لـ'+n+' أجهزة.';
    else h='🔴 للعمارة: عدسة Quattro + سويتش Multiswitch مركزي (زي 5×8 أو 9×8) — كل شقة تاخد مخرج من السويتش. دي شغلانة فني محترف، مش تركيب بيتي.';
    out.innerHTML='<div class="labw" style="margin-top:10px">'+h+'</div><div class="mini" style="margin-top:6px">قاعدة ذهبية: كل ريسيفر محتاج مساره المستقل للعدسة — لأن الريسيفر بيتحكم في العدسة بالفولت (١٣/١٨) ونغمة 22KHz، واتنين على نفس السلك بيتعارضوا.</div>';
  };
  // wiring diagram (#31)
  document.getElementById('wdGo').onclick=()=>{
    const out=document.getElementById('wdOut');
    const ns=+document.getElementById('wdSats').value,nr=+document.getElementById('wdRx').value;
    const sat=i=>'🛰️ طبق '+(ns>1?egNum(i+1)+' ':'')+'+ عدسة';
    let svg='<div class="labw" style="margin-top:10px;text-align:center;line-height:2.2">';
    let parts=[];
    if(ns===1&&nr===1){
      svg+='🛰️ الطبق + عدسة Single<br>⬇️ سلك RG6<br>📺 الريسيفر';
      parts=['طبق بمقاس مناسب (شوف حاسبة المقاس)','عدسة Single','كابل RG6 بالطول المطلوب + فيشتين'];
    }else if(ns===1){
      const lnb=nr<=2?'Twin':nr<=4?'Quad':'Quattro + Multiswitch';
      svg+='🛰️ الطبق + عدسة '+lnb+'<br>'+Array(nr).fill(0).map((_,i)=>'⬇️ سلك '+egNum(i+1)).join('    ')+'<br>'+Array(nr).fill(0).map((_,i)=>'📺 ريسيفر '+egNum(i+1)).join('    ');
      parts=['طبق بمقاس مناسب','عدسة '+lnb,egNum(nr)+' كابل RG6 مستقل (واحد لكل جهاز)','فيش لكل طرف سلك'];
    }else if(nr===1){
      svg+=Array(ns).fill(0).map((_,i)=>sat(i)).join('    ')+'<br>'+Array(ns).fill('⬇️ سلك').join('    ')+'<br>🔀 مفتاح DiSEqC '+ns+'×1<br>⬇️ سلك واحد<br>📺 الريسيفر';
      parts=[egNum(ns)+' طبق (أو طبق واحد بعدسات لو الأقمار قريبة)',egNum(ns)+' عدسة Single','مفتاح DiSEqC '+ns+'×1',egNum(ns+1)+' كابل RG6','فيش'];
    }else{
      svg+=Array(ns).fill(0).map((_,i)=>sat(i)).join('    ')+'<br>⬇️⬇️⬇️<br>🔀 Multiswitch مركزي<br>'+Array(nr).fill(0).map((_,i)=>'⬇️ لريسيفر '+egNum(i+1)).join('  ');
      parts=[egNum(ns)+' طبق بعدسات Quattro','Multiswitch ('+(ns*4)+' مدخل × '+nr+' مخرج على الأقل)',egNum(nr)+' كابل للشقق/الأجهزة','تركيب فني محترف'];
    }
    svg+='</div><div class="mini" style="margin-top:8px"><b>🛒 المشتريات:</b><br>• '+parts.join('<br>• ')+'</div>';
    if(ns>1)svg+='<div class="mini" style="margin-top:6px">في الريسيفر: ظبط DiSEqC لكل قمر على المنفذ الصح — حاسبة DiSEqC فوق بتظبطهالك.</div>';
    out.innerHTML=svg;
  };
  // file extensions
  const EXTS=""")

open(site, 'w', encoding='utf-8').write(src)
print('patched OK, size', len(src))

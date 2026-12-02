#!/usr/bin/env python3
"""Patch index.html: installer calculators chunk
#25 cable length/loss, #33 obstacle checker, #23 dish size.
"""
site = '/home/sandbox/nilesat/site/index.html'
src = open(site, encoding='utf-8').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'match count %d for: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

# ---------- HTML panels ----------
rep("""  <div class="panel">
    <h3>📄 عارف امتداد الملف</h3>""",
"""  <div class="panel">
    <h3>🔌 حاسبة الكابل وفقد الإشارة</h3>
    <p class="mini">اختار نوع الكابل وطوله، وهقولك الإشارة هتوصل كويس ولا لأ — ولو الكابل طويل أوي هقترحلك الحل.</p>
    <div class="cmp-sel">
      <select id="cbType">
        <option value="0">RG6 (الأبيض الشائع، ٦ مم)</option>
        <option value="1">RG11 (الأتخن، ١٠ مم — للمسافات الطويلة)</option>
        <option value="2">RG59 (الرفيع القديم، ٥ مم)</option>
      </select>
      <input id="cbLen" type="number" min="1" max="500" placeholder="طول الكابل بالمتر (مثال: 25)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
    </div>
    <div class="cmp-sel">
      <input id="cbConn" type="number" min="0" max="20" placeholder="عدد الوصلات/الفيش في النص (مثال: 2)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
    </div>
    <button class="btn2" id="cbGo">احسب</button>
    <div id="cbOut"></div>
  </div>

  <div class="panel">
    <h3>🏢 كاشف العوائق (مبنى أو شجرة حاجبة القمر؟)</h3>
    <p class="mini">قولي ارتفاع العائق فوق مستوى الطبق ومسافته عنك، وهقولك حاجب القمر ولا لأ — ولو حاجبه هقولك ترفع الطبق قد إيه.</p>
    <div class="cmp-sel"><select id="obCity"></select><select id="obSat"></select></div>
    <div class="cmp-sel">
      <input id="obH" type="number" min="0" max="200" step="0.5" placeholder="ارتفاع العائق فوق الطبق بالمتر (مثال: 6)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
      <input id="obD" type="number" min="1" max="500" step="0.5" placeholder="مسافة العائق عن الطبق بالمتر (مثال: 10)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">
    </div>
    <button class="btn2" id="obGo">افحص</button>
    <div id="obOut"></div>
  </div>

  <div class="panel">
    <h3>🍽️ حاسبة مقاس الطبق</h3>
    <p class="mini">اختار محافظتك والقمر، وهقولك أنصح مقاس طبق لاستقبال ثابت في الصيف والشتاء.</p>
    <div class="cmp-sel"><select id="dsCity"></select><select id="dsSat"></select></div>
    <button class="btn2" id="dsGo">احسب المقاس</button>
    <div id="dsOut"></div>
  </div>

  <div class="panel">
    <h3>📄 عارف امتداد الملف</h3>""")

# ---------- JS wiring (append inside initTools, right before file extensions block) ----------
rep("""  // file extensions
  const EXTS=""",
"""  // cable loss calculator (#25)
  const CABLES=[['RG6',31],['RG11',21],['RG59',40]]; // dB per 100m at 2150MHz
  document.getElementById('cbGo').onclick=()=>{
    const out=document.getElementById('cbOut');
    const len=parseFloat(document.getElementById('cbLen').value),conn=parseFloat(document.getElementById('cbConn').value)||0;
    if(!(len>0)){out.innerHTML='<div class="labw" style="margin-top:10px">⚠️ اكتب طول الكابل بالمتر الأول.</div>';return;}
    const [cn,per100]=CABLES[+document.getElementById('cbType').value];
    const loss=len*per100/100+conn*0.5;
    const L=egNum(Math.round(loss*10)/10);
    let verdict,extra='';
    if(loss<15){verdict='<h4 style="color:var(--ok);margin-top:8px">✅ ممتاز — الإشارة هتوصل قوية</h4>';extra='الفقد قليل، الكابل ده مناسب جدًا للمسافة دي.';}
    else if(loss<23){verdict='<h4 style="color:var(--gold);margin-top:8px">🟡 شغال بس على الحد</h4>';extra='الفقد متوسط. قلل الوصلات قد ما تقدر، ولو لسه بتركب جديد فكّر في كابل أتخن (RG11).';}
    else{verdict='<h4 style="color:#ff8080;margin-top:8px">🔴 الفقد كبير — الإشارة غالبًا هتضعف</h4>';extra='الحلول بالترتيب: ١) استخدم كابل RG11 بدل الحالي ٢) قصّر المسافة (قرّب الريسيفر أو الطبق) ٣) شيل أي وصلات في النص وخلي الكابل قطعة واحدة.';}
    out.innerHTML='<div class="labc" style="margin-top:12px"><div><b>'+L+' dB</b><span>إجمالي فقد الإشارة (كابل '+cn+' '+egNum(len)+' متر + '+egNum(conn)+' وصلة)</span></div></div>'+verdict+'<div class="mini">'+extra+'</div>';
  };
  // obstacle checker (#33)
  const obC=document.getElementById('obCity'),obS=document.getElementById('obSat');
  CITIES.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=c[0];obC.appendChild(o);});
  TSATS.forEach((s,i)=>{const o=document.createElement('option');o.value=i;o.textContent=s[0];obS.appendChild(o);});
  document.getElementById('obGo').onclick=()=>{
    const out=document.getElementById('obOut');
    const h=parseFloat(document.getElementById('obH').value),d=parseFloat(document.getElementById('obD').value);
    if(!(h>=0&&d>0)){out.innerHTML='<div class="labw" style="margin-top:10px">⚠️ اكتب ارتفاع العائق ومسافته بالمتر الأول.</div>';return;}
    const [,lat,lon]=CITIES[+obC.value],[,slon]=TSATS[+obS.value];
    const rad=Math.PI/180,deg=180/Math.PI,la=lat*rad,dL=(slon-lon)*rad;
    const c=Math.cos(dL)*Math.cos(la);
    if(c<0.15127){out.innerHTML='<div class="labw" style="margin-top:10px">⚠️ القمر ده أصلًا تحت الأفق من '+CITIES[+obC.value][0]+' — مش مشكلة عوائق.</div>';return;}
    const el=Math.atan((c-0.15127)/Math.sqrt(1-c*c))*deg;
    const ang=Math.atan(h/d)*deg;
    const clear=el-ang;
    let verdict,extra='';
    if(clear>=3){verdict='<h4 style="color:var(--ok);margin-top:8px">✅ مفيش مشكلة — العائق مش حاجب القمر</h4>';extra='عندك فرق أمان '+egNum(Math.round(clear*10)/10)+'° فوق العائق. ركّب براحتك.';}
    else if(clear>=0){verdict='<h4 style="color:var(--gold);margin-top:8px">🟡 على الحد — ممكن يلقط بس أي حاجة ممكن تحجب</h4>';extra='الفرق '+egNum(Math.round(clear*10)/10)+'° بس. الأفضل ترفع الطبق أو تبعده شوية عشان تاخد هامش أمان ٣° على الأقل.';}
    else{const need=Math.tan((el+3)*rad)*d-h;verdict='<h4 style="color:#ff8080;margin-top:8px">🔴 العائق حاجب القمر</h4>';extra='العائق أعلى من خط الرؤية بـ'+egNum(Math.round(Math.abs(clear)*10)/10)+'°. الحلول: ارفع الطبق <b>'+egNum(Math.ceil(need*10)/10)+' متر</b> على الأقل فوق مستواه الحالي، أو انقله لمكان تاني يشوف القمر من ناحية '+(TSATS[+obS.value][1]>lon?'الجنوب الشرقي':'الجنوب الغربي')+'.';}
    out.innerHTML='<div class="labc" style="margin-top:12px"><div><b>'+egNum(Math.round(el*10)/10)+'°</b><span>ارتفاع القمر فوق الأفق من '+CITIES[+obC.value][0]+'</span></div><div><b>'+egNum(Math.round(ang*10)/10)+'°</b><span>زاوية قمة العائق من عند الطبق</span></div></div>'+verdict+'<div class="mini">'+extra+'</div>';
  };
  // dish size calculator (#23)
  const dsC=document.getElementById('dsCity'),dsS=document.getElementById('dsSat');
  CITIES.forEach((c,i)=>{const o=document.createElement('option');o.value=i;o.textContent=c[0];dsC.appendChild(o);});
  TSATS.forEach((s,i)=>{const o=document.createElement('option');o.value=i;o.textContent=s[0];dsS.appendChild(o);});
  const DISH={
    0:{base:60,north:60,south:70,note:'إشارة نايل سات قوية في كل مصر.'},
    1:{base:70,north:70,south:80,note:'بدر ٢٦ تغطيته كويسة في مصر.'},
    2:{base:70,north:70,south:80,note:'سهيل سات قريب من بدر في القوة.'},
    3:{base:70,north:70,south:90,note:'هوتبيرد كويس في الشمال، وأضعف شوية في الصعيد.'},
    4:{base:120,north:110,south:180,note:'أسترا ١٩ موجّه لأوروبا — إشارته ضعيفة في مصر ومحتاج طبق كبير، وفي الصعيد صعب جدًا.'},
    5:{base:90,north:90,south:120,note:'ترك سات تغطيته في شمال مصر أحسن من الصعيد.'},
    6:{base:60,north:60,south:80,note:'ياه سات تغطيته كويسة في مصر.'}
  };
  document.getElementById('dsGo').onclick=()=>{
    const out=document.getElementById('dsOut');
    const ci=+dsC.value,si=+dsS.value;
    const [,lat]=CITIES[ci];
    const d=DISH[si];
    const size=lat>=29?d.north:d.south;
    out.innerHTML='<div class="labc" style="margin-top:12px"><div><b>'+egNum(size)+' سم</b><span>أنصح مقاس طبق لـ'+TSATS[si][0]+' في '+CITIES[ci][0]+'</span></div></div>'+
    '<div class="mini" style="margin-top:8px">'+d.note+' لو تقدر تجيب أكبر بـ١٠ سم هيبقى أثبت في المطر والجو الوحش. المقاسات دي لأطباق الصاج العادية — أطباق الفايبر أحسن بنفس المقاس.</div>';
  };
  // file extensions
  const EXTS=""")

open(site, 'w', encoding='utf-8').write(src)
print('patched OK, size', len(src))

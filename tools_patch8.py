import re,datetime
s=open('index.html').read()
anchor='<div class="panel">\n    <h3>☀️ تقويم انقطاع الشمس (٣٦)</h3>'
assert anchor in s
panels='''<div class="panel">
    <h3>📡 تباعد العدسات لقمرين على طبق واحد (٣٠)</h3>
    <p class="mini">لو هتركّب عدستين على طبق واحد، اعرف تبعد العدسة التانية كام سم عن الأولى. الرقم تقريبي، والضبط النهائي بالإشارة.</p>
    <div class="row"><label>قطر الطبق (سم)</label><input type="number" id="lsD" value="90" min="60" max="240"></div>
    <div class="row"><label>القمر الأول</label><select id="lsA"></select></div>
    <div class="row"><label>القمر التاني</label><select id="lsB"></select></div>
    <button class="btn2" id="lsGo">احسب التباعد</button>
    <div id="lsOut"></div>
  </div>

  <div class="panel">
    <h3>🔍 كاشف تلف الملف (٨)</h3>
    <p class="mini">افحص ملف القنوات اللي حمّلته فوق في «معمل الملفات» (اعمل فحص للملف الأول)، وهو يدوّر على قنوات فيها أخطاء: تردد أو سيمبول ريت مش منطقي، اسم فاضي أو حروفه بايظة، أو تكرار.</p>
    <button class="btn2" id="crGo">افحص التلف</button>
    <div id="crOut"></div>
  </div>

  '''
s=s.replace(anchor,panels+anchor,1)
js='''/* ---- #30 multi-LNB spacing + #8 corruption detector ---- */
const LSAT=[['نايل سات 7°غ',-7],['بدر 26°ش',26],['سهيل سات 25.5°ش',25.5],['هوتبيرد 13°ش',13],['أسترا 19.2°ش',19.2],['ترك سات 42°ش',42],['ياه سات 52.5°ش',52.5]];
['lsA','lsB'].forEach((id,i)=>{const e=document.getElementById(id);LSAT.forEach((x,j)=>{const o=document.createElement('option');o.value=x[1];o.textContent=x[0];e.appendChild(o);});e.selectedIndex=i?3:0;});
document.getElementById('lsGo').onclick=()=>{
  const D=+document.getElementById('lsD').value,a=+document.getElementById('lsA').value,b=+document.getElementById('lsB').value;
  const out=document.getElementById('lsOut');
  const d=Math.abs(a-b);
  if(!d){out.innerHTML='<div class="labw">اختار قمرين مختلفين.</div>';return;}
  const F=D*0.6, off=F*Math.tan(d*Math.PI/180)*0.85;
  let msg='العدسة التانية تبعد حوالي <b>'+egNum(off.toFixed(1))+' سم</b> عن العدسة المركزية (الفرق بين القمرين '+egNum(d.toFixed(1))+'°).';
  if(off>12||d>10)msg+='<br>⚠️ المسافة كبيرة: الإشارة هتضعف على العدسة الجانبية. الأحسن طبقين منفصلين أو طبق أكبر أو مُوتورايزد.';
  else if(D<80&&off>6)msg+='<br>⚠️ الطبق صغير على المسافة دي، الأفضل ٩٠ سم أو أكتر.';
  else msg+='<br>✅ مناسبة لطبق '+egNum(D)+' سم. ركّب على الذراع المتعدد وظبط بالإشارة.';
  out.innerHTML='<div class="labw" style="line-height:1.9">'+msg+'</div>';
};
document.getElementById('crGo').onclick=()=>{
  const out=document.getElementById('crOut');
  if(typeof LABR==='undefined'||!LABR||!LABR.rows){out.innerHTML='<div class="labw">افحص ملف الأول في معمل الملفات الأول.</div>';return;}
  const rows=LABR.rows,bad=[],seen=new Map(),dup=[];
  rows.forEach((r,i)=>{
    const p=[];const f=+r.f,sr=+r.sr;
    if(r.f&&(f<3000||f>13000))p.push('تردد مش منطقي ('+r.f+')');
    if(r.sr&&(sr<1000||sr>45000))p.push('سيمبول ريت مش منطقي ('+r.sr+')');
    if(!r.name||!String(r.name).trim())p.push('اسم فاضي');
    else if(/[\\u0000-\\u001f\\ufffd]|[ÃÂÇáÒåÑ]{3,}/.test(r.name))p.push('حروف بايظة');
    const k=normAr(r.name||'')+'|'+r.f+'|'+(r.p||'');
    if(seen.has(k))dup.push(r);else seen.set(k,1);
    if(p.length)bad.push((r.name||'(بدون اسم)')+': '+p.join('، '));
  });
  out.innerHTML='<div class="labw">تم فحص <b>'+egNum(rows.length)+'</b> قناة.</div>'+
   (bad.length?'<h4 style="color:#ff8080">⛔ قنوات فيها خطأ: '+egNum(bad.length)+'</h4><div class="labw">'+bad.slice(0,25).map(escH).join('<br>')+(bad.length>25?'<br>… و'+egNum(bad.length-25)+' تانية':'')+'</div>':'<div class="labw" style="color:var(--ok)">✅ مفيش تردد أو اسم بايظ.</div>')+
   (dup.length?'<div class="labw">🔁 مكررة: '+egNum(dup.length)+' (الحل: «تنضيف عميق» في أدوات التعديل)</div>':'<div class="labw">✅ مفيش تكرار.</div>');
};

'''
a2='/* ---- satellite compare ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

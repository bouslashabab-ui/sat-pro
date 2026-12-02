import re,datetime
s=open('index.html').read()
anchor='<div class="panel">\n    <h3>☀️ تقويم انقطاع الشمس (٣٦)</h3>'
assert anchor in s
panels='''<div class="panel">
    <h3>🎯 زوايا دقيقة لكل الأقمار (٢١)</h3>
    <p class="mini">اكتب إحداثياتك بالظبط (خط العرض والطول من خرايط جوجل) وهتاخد جدول بزوايا كل الأقمار بكسور عشرية، مع تصحيح الانحراف المغناطيسي.</p>
    <div class="row"><label>خط العرض</label><input type="number" step="0.0001" id="paLat" value="30.0444"></div>
    <div class="row"><label>خط الطول</label><input type="number" step="0.0001" id="paLon" value="31.2357"></div>
    <button class="btn2" id="paGo">اعرض الجدول</button>
    <div id="paOut"></div>
  </div>

  <div class="panel">
    <h3>💰 تقدير تكلفة التركيب (٤١)</h3>
    <p class="mini">أسعار تقريبية بالجنيه ومتغيرة من محل لمحل، عدّل أي رقم بسعر محلك وهيتحسب الإجمالي.</p>
    <div class="row"><label>عدد الأطباق</label><input type="number" id="icDish" value="1" min="1" max="4"></div>
    <div class="row"><label>سعر الطبق</label><input type="number" id="icDishP" value="600"></div>
    <div class="row"><label>سعر العدسة</label><input type="number" id="icLnbP" value="120"></div>
    <div class="row"><label>عدد الريسيفرات</label><input type="number" id="icRx" value="1" min="1" max="6"></div>
    <div class="row"><label>طول الكابل (متر)</label><input type="number" id="icCab" value="20"></div>
    <div class="row"><label>سعر المتر</label><input type="number" id="icCabP" value="12"></div>
    <div class="row"><label>مفتاح DiSEqC / فيش / مثبتات</label><input type="number" id="icMisc" value="150"></div>
    <div class="row"><label>أجرة الفني</label><input type="number" id="icLab" value="300"></div>
    <button class="btn2" id="icGo">احسب الإجمالي</button>
    <div id="icOut"></div>
  </div>

  '''
s=s.replace(anchor,panels+anchor,1)
js='''/* ---- #21 precise angles table + #41 install cost ---- */
document.getElementById('paGo').onclick=()=>{
  const lat=+document.getElementById('paLat').value,lon=+document.getElementById('paLon').value,out=document.getElementById('paOut');
  if(!isFinite(lat)||!isFinite(lon)||Math.abs(lat)>90||Math.abs(lon)>180){out.innerHTML='<div class="labw">راجع الإحداثيات.</div>';return;}
  const rad=Math.PI/180,deg=180/Math.PI,la=lat*rad,decl=declAt(lat,lon);
  const rows=TSATS.map(([n,slon])=>{
    const dL=(slon-lon)*rad,c=Math.cos(dL)*Math.cos(la);
    if(c<0.15127)return '<tr><td>'+escH(n)+'</td><td colspan="4">تحت الأفق</td></tr>';
    const el=Math.atan((c-0.15127)/Math.sqrt(1-c*c))*deg;
    const az=(180-Math.atan(Math.tan(dL)/Math.sin(la))*deg+360)%360;
    const skew=Math.atan(Math.sin(dL)/Math.tan(la))*deg;
    const f=x=>egNum((Math.round(x*10)/10).toFixed(1));
    return '<tr><td>'+escH(n)+'</td><td>'+f(az)+'°</td><td>'+f((az-decl+360)%360)+'°</td><td>'+f(el)+'°</td><td>'+f(Math.abs(skew))+'° '+(skew<0?'عكس':'مع')+'</td></tr>';
  }).join('');
  out.innerHTML='<table class="tbl" style="margin-top:10px"><tr><th>القمر</th><th>سمت حقيقي</th><th>بوصلة الموبايل</th><th>ارتفاع</th><th>ميل العدسة</th></tr>'+rows+'</table><div class="mini">الانحراف المغناطيسي عندك: '+egNum((Math.round(decl*10)/10).toFixed(1))+'°. «بوصلة الموبايل» هي الرقم اللي تصوّب عليه بالبوصلة.</div>';
};
document.getElementById('icGo').onclick=()=>{
  const g=id=>+document.getElementById(id).value||0;
  const items=[['الأطباق',g('icDish')*g('icDishP')],['العدسات',g('icDish')*g('icLnbP')],['الكابل',g('icCab')*g('icCabP')*Math.max(1,g('icRx'))],['مفتاح وفيش ومثبتات',g('icMisc')],['أجرة الفني',g('icLab')]];
  const tot=items.reduce((a,b)=>a+b[1],0);
  document.getElementById('icOut').innerHTML='<table class="tbl" style="margin-top:10px">'+items.map(i=>'<tr><td>'+i[0]+'</td><td>'+egNum(Math.round(i[1]))+' جنيه</td></tr>').join('')+'<tr><td><b>الإجمالي</b></td><td><b>'+egNum(Math.round(tot))+' جنيه</b></td></tr></table><div class="mini">الكابل محسوب لكل ريسيفر لو من غير مفتاح تقسيم. الأرقام تقريبية، اسأل فني محلك.</div>';
};
'''
a2='/* ---- #19 batch converter ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

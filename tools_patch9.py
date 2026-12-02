import re,datetime
s=open('index.html').read()
anchor='<div class="panel">\n    <h3>☀️ تقويم انقطاع الشمس (٣٦)</h3>'
assert anchor in s
panel='''<div class="panel">
    <h3>📊 رسوم توزيع القنوات (١٧)</h3>
    <p class="mini">إحصائية للقمر المختار فوق: القنوات المجانية حسب التصنيف، والاستقطاب، وأكتر الترددات زحمة.</p>
    <button class="btn2" id="chGo">اعرض الرسوم</button>
    <div id="chOut"></div>
  </div>

  '''
s=s.replace(anchor,panel+anchor,1)
js='''/* ---- #17 distribution charts ---- */
function chBars(title,pairs,color){
  const mx=Math.max(1,...pairs.map(p=>p[1]));
  return '<h4 style="margin-top:14px">'+title+'</h4>'+pairs.map(p=>'<div style="display:flex;align-items:center;gap:8px;margin:5px 0;font-size:13px"><span style="width:38%;text-align:right">'+escH(String(p[0]))+'</span><span style="flex:1;background:rgba(255,255,255,.07);border-radius:6px;overflow:hidden"><span style="display:block;height:16px;width:'+Math.max(2,Math.round(p[1]/mx*100))+'%;background:'+(color||'var(--gold)')+'"></span></span><b style="width:44px">'+egNum(p[1])+'</b></div>').join('');
}
document.getElementById('chGo').onclick=()=>{
  const out=document.getElementById('chOut');
  const fr=DATA.filter(c=>c.free&&c.typ==='tv');
  if(!fr.length){out.innerHTML='<div class="labw">مفيش بيانات لسه، استنى التحميل.</div>';return;}
  const cnt=(arr,f)=>{const m={};arr.forEach(c=>{const k=f(c);m[k]=(m[k]||0)+1;});return Object.entries(m).sort((a,b)=>b[1]-a[1]);};
  const cats=cnt(fr,c=>c.cat||'غير مصنف').slice(0,10);
  const pols=cnt(fr,c=>c.p==='V'?'رأسي V':c.p==='H'?'أفقي H':(c.p||'؟'));
  const tps=cnt(fr,c=>c.f+' '+(c.p||'')).slice(0,8);
  const hd=fr.filter(c=>c.hd).length;
  const sat=SATS.find(x=>x.slug===CUR_SAT);
  out.innerHTML='<div class="labw">القمر: <b>'+escH(sat?sat.name:'')+'</b> · قنوات تلفزيون مجانية: <b>'+egNum(fr.length)+'</b>'+(DATA.some(c=>c.hd!==undefined)?' · HD: <b>'+egNum(hd)+'</b>':'')+'</div>'+
    chBars('📺 حسب التصنيف',cats)+chBars('📡 حسب الاستقطاب',pols,'#5fb3ff')+chBars('🎯 أزحم الترددات (قنوات على نفس التردد)',tps,'#7be0a0');
};
'''
a2='/* ---- #30 multi-LNB spacing'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

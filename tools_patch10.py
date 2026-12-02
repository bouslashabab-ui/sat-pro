import re,datetime
s=open('index.html').read()
i=s.index('function dqRender(){'); j=s.index('\n}\n',i)+3
new='''function dqRender(){
  const out=document.getElementById('dqOut'); if(!out)return;
  const rows=[];
  for(let i=1;i<=4;i++){const s=document.getElementById('dq'+i);if(s&&s.value!=='')rows.push([i,TSATS[+s.value][0],+s.value]);}
  if(!rows.length){out.innerHTML='حدد الأقمار على المداخل فوق وهتلاقي الإعدادات هنا.';return;}
  const seen={},dups=[];rows.forEach(r=>{if(seen[r[2]])dups.push(r[1]);seen[r[2]]=1;});
  const n=rows.length, sw=n<=2?'2×1':'4×1';
  let h=rows.map(r=>'🔌 سلك قمر <b>'+r[1]+'</b> في مدخل '+r[0]+' → في إعدادات القمر ده في الريسيفر خلّي DiSEqC = <b>Port '+r[0]+' ('+String.fromCharCode(64+r[0])+')</b>').join('<br>');
  if(dups.length)h='<div style="color:#ff8080;margin-bottom:8px">⚠️ نفس القمر مختار في أكتر من مدخل: '+dups.map(escH).join('، ')+'. غالبًا غلط، راجع المداخل.</div>'+h;
  h+='<hr style="border:0;border-top:1px solid var(--line);margin:12px 0">'+
   '<b>🛒 المفتاح المناسب:</b> مفتاح DiSEqC <b>'+sw+'</b> (DiSEqC 1.0) ويكفي لحد 4 أقمار. فوق 4 محتاج 1.1 (16 مدخل).'+
   '<br><b>⚙️ خطوات الريسيفر:</b><br>١) Menu ← تثبيت ← اختار القمر.<br>٢) خانة DiSEqC: اختار الـPort من فوق.<br>٣) تردد العدسة (L.O.): Universal = 9750 / 10600، و22KHz = Auto.<br>٤) اعمل بحث للقمر ده لوحده وبعدين التاني.'+
   '<br><span class="mini">لو قمر جاب قنوات قمر تاني يبقى سلكين متبدلين في المفتاح. لو مفيش إشارة على قمر كله، شيك الفيشة في المدخل بتاعه.</span>';
  out.innerHTML=h;
}
'''
s=s[:i]+new+s[j:]
s=re.sub(r"const APPV='\\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

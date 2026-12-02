import re,datetime
s=open('index.html').read()
anchor='  <div class="panel" id="labCmpPanel" style="display:none">'
assert anchor in s
panel='''  <div class="panel" id="edPanel">
    <h3 style="margin-bottom:8px">✏️ محرر القنوات بالسحب والإفلات (١)</h3>
    <p class="mini" style="margin-bottom:10px">افحص ملف قنوات فوق الأول، وبعدين افتح المحرر: اسحب القناة لمكان جديد (أو استخدم أسهم ⬆️⬇️ و«لأول القايمة»)، غيّر اسمها، أو امسحها. «طبّق» بتحط التعديلات في الملف، وبعدها حوّله أو نزّله بالأزرار فوق (وفيه تراجع).</p>
    <div class="bar"><button class="btn2" id="edOpen">✏️ افتح المحرر</button><input id="edQ" type="text" placeholder="🔍 دوّر بالاسم" style="flex:1;min-width:140px;background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:10px;font:inherit;font-weight:800"></div>
    <div id="edBox"></div>
  </div>
'''
s=s.replace(anchor,panel+anchor,1)
js='''/* ---- #1 drag & drop editor ---- */
let ED=null,EDPG=0;
function edDraw(){
  const box=document.getElementById('edBox');if(!ED){box.innerHTML='';return;}
  const q=normAr((document.getElementById('edQ').value||'').trim());
  const idx=ED.map((r,i)=>i).filter(i=>!q||normAr(ED[i].name||'').includes(q));
  const per=100,pages=Math.max(1,Math.ceil(idx.length/per));EDPG=Math.min(EDPG,pages-1);
  const view=idx.slice(EDPG*per,EDPG*per+per);
  box.innerHTML='<div class="labw">'+egNum(ED.length)+' قناة · صفحة '+egNum(EDPG+1)+' من '+egNum(pages)+' <button class="btn2 alt" id="edPrev">◀</button><button class="btn2 alt" id="edNext">▶</button> <button class="btn2" id="edApply">✅ طبّق التعديلات</button></div>'+
   '<div id="edList">'+view.map(i=>'<div class="edrow" draggable="true" data-i="'+i+'" style="display:flex;align-items:center;gap:6px;padding:6px 8px;margin:4px 0;background:var(--card);border:1px solid var(--line);border-radius:10px"><span style="cursor:grab">☰</span><span style="width:34px;font-size:12px">'+egNum(i+1)+'</span><input value="'+escH(ED[i].name||'').replace(/"/g,'&quot;')+'" data-n="'+i+'" style="flex:1;min-width:0;background:transparent;border:0;border-bottom:1px solid var(--line);color:var(--txt);font:inherit"><span style="font-size:11px;opacity:.7" dir="ltr">'+(ED[i].f||'')+' '+(ED[i].p||'')+'</span><button class="btn2 alt" data-up="'+i+'">⬆️</button><button class="btn2 alt" data-dn="'+i+'">⬇️</button><button class="btn2 alt" data-top="'+i+'">🔝</button><button class="btn2 alt" data-del="'+i+'">🗑️</button></div>').join('')+'</div>';
  const list=document.getElementById('edList');let drag=null;
  list.querySelectorAll('.edrow').forEach(el=>{
    el.addEventListener('dragstart',e=>{drag=+el.dataset.i;e.dataTransfer.effectAllowed='move';try{e.dataTransfer.setData('text/plain',String(drag));}catch(_){}});
    el.addEventListener('dragover',e=>{e.preventDefault();});
    el.addEventListener('drop',e=>{e.preventDefault();if(drag==null)return;const to=+el.dataset.i;if(to===drag)return;const [m]=ED.splice(drag,1);ED.splice(to,0,m);drag=null;edDraw();});
  });
  list.querySelectorAll('input[data-n]').forEach(inp=>inp.onchange=()=>{ED[+inp.dataset.n].name=inp.value;});
  const mv=(a,b)=>{if(b<0||b>=ED.length)return;const [m]=ED.splice(a,1);ED.splice(b,0,m);edDraw();};
  list.querySelectorAll('[data-up]').forEach(b=>b.onclick=()=>mv(+b.dataset.up,+b.dataset.up-1));
  list.querySelectorAll('[data-dn]').forEach(b=>b.onclick=()=>mv(+b.dataset.dn,+b.dataset.dn+1));
  list.querySelectorAll('[data-top]').forEach(b=>b.onclick=()=>mv(+b.dataset.top,0));
  list.querySelectorAll('[data-del]').forEach(b=>b.onclick=()=>{ED.splice(+b.dataset.del,1);edDraw();});
  document.getElementById('edPrev').onclick=()=>{EDPG=Math.max(0,EDPG-1);edDraw();};
  document.getElementById('edNext').onclick=()=>{EDPG=Math.min(pages-1,EDPG+1);edDraw();};
  document.getElementById('edApply').onclick=()=>{
    labBackup();LABR.rows=ED.map(r=>r);ED=null;
    if(LABR.refreshRowsOnly)LABR.refreshRowsOnly();else if(LABR.refresh)LABR.refresh();
    document.getElementById('edBox').innerHTML='<div class="labw" style="color:var(--ok)">✅ التعديلات اتطبقت ('+egNum(LABR.rows.length)+' قناة). حوّل الملف أو نزّله من الأزرار فوق، ولو غلطت فيه زرار «تراجع عن آخر تعديل».</div>';
  };
}
document.getElementById('edOpen').onclick=()=>{
  if(typeof LABR==='undefined'||!LABR||!LABR.rows){document.getElementById('edBox').innerHTML='<div class="labw">افحص ملف قنوات فوق الأول.</div>';return;}
  ED=LABR.rows.map(r=>Object.assign({},r));EDPG=0;edDraw();
};
document.getElementById('edQ').oninput=()=>{EDPG=0;edDraw();};
'''
a2='/* ---- #24 visibility map ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

#!/usr/bin/env python3
"""Patch index.html: lab file tools —
#10 in-file search, #7 integrity fingerprint, #9 compatibility check,
#11 printable/PDF report for the uploaded file."""
site = '/home/sandbox/nilesat/site/index.html'
src = open(site, encoding='utf-8').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'match count %d for: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

# keep the raw buffer + size on LABR for fingerprinting (both parse paths pass buf/size)
rep("""  let parsed;
  try{parsed=await labParseFile(name,buf);}catch(e){parsed={kind:'unknown',name,buf};}
  const size=buf.byteLength;""",
"""  let parsed;
  try{parsed=await labParseFile(name,buf);}catch(e){parsed={kind:'unknown',name,buf};}
  const size=buf.byteLength;
  try{LAB_BUF=buf.slice(0);}catch(e){LAB_BUF=null;}""")

rep("""let LABR=null;""",
"""let LABR=null,LAB_BUF=null;""")

# search input + extras bar HTML helper (insert before labShowGeneric)
rep("""function labShowGeneric(parsed,size,kind){""",
"""function labExtrasHtml(){
  return '<div class="bar" style="margin-top:14px;flex-wrap:wrap"><input id="labQ" type="text" placeholder="🔍 دوّر جوه الملف بالاسم أو التردد…" style="flex:1;min-width:200px;background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800">'+
  '<select id="labDev" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800"><option value="">📱 توافق الملف مع جهازك؟</option><option value="mini">ريسيفر ميني (ستارسات/وان ستار/تايجر/ماجيك)</option><option value="sunplus">ريسيفر Sunplus (ملفه BIN)</option><option value="e2">Enigma2 (Vu+/دريم بوكس/أوكتاجون)</option><option value="tiger">تايجر/إيكولينك القديمة (.abs)</option></select>'+
  '<button class="btn2" id="labSha">🔐 بصمة الملف</button><button class="btn2" id="labPdf">🖨️ تقرير PDF</button></div>'+
  '<div id="labXout"></div>';
}
function labWireExtras(){
  const q=document.getElementById('labQ');
  if(q)q.oninput=()=>{
    const qq=q.value.trim().toLowerCase();
    document.querySelectorAll('#labOut table.labt tr').forEach((tr,i)=>{
      if(i===0)return;
      tr.style.display=!qq||tr.textContent.toLowerCase().includes(qq)?'':'none';
    });
    const tot=document.querySelectorAll('#labOut table.labt tr').length-1;
    const hid=[...document.querySelectorAll('#labOut table.labt tr')].slice(1).filter(t=>t.style.display==='none').length;
    const xo=document.getElementById('labXout');
    if(qq)xo.innerHTML='<div class="mini" style="margin-top:6px">🔍 ظاهر '+egNum(tot-hid)+' من '+egNum(tot)+' سطر في الجدول (الجدول بيعرض أول ٣٠ قناة بس — البحث بيفلتر الظاهر).</div>';
    else xo.innerHTML='';
  };
  const dv=document.getElementById('labDev');
  if(dv)dv.onchange=()=>{
    if(!dv.value)return;
    const kind=LABR&&LABR.kind;
    const need={mini:'sdx',sunplus:'bin',e2:'e2',tiger:'abs'}[dv.value];
    const xo=document.getElementById('labXout');
    if(dv.value==='tiger'){xo.innerHTML='<div class="labw" style="margin-top:8px">❌ تايجر/إيكولينك القديمة بتاخد صيغة .abs — الملف ده مش هينفع معاها، ولسه منطلعوش. استخدم الجدول المطبوع PDF.</div>';return;}
    if(kind===need){xo.innerHTML='<div class="labw" style="margin-top:8px">✅ الملف ده بالظبط الصيغة اللي جهازك بياخدها — نزّله زي ما هو أو عدّل ونزّل.</div>';return;}
    const convBtn={sdx:'',bin:'labToBin',e2:'labToE2'}[need];
    xo.innerHTML='<div class="labw" style="margin-top:8px">⚠️ الملف ده مش بصيغة جهازك — لكن تقدر تحوّله بضغطة من زرار التحويل فوق ('+(need==='bin'?'حوّله لـ BIN':need==='e2'?'حوّله لـ Enigma2':'حوّله لـ sdx')+') وبعدين يشتغل على جهازك.</div>';
  };
  const sh=document.getElementById('labSha');
  if(sh)sh.onclick=async()=>{
    const xo=document.getElementById('labXout');
    if(!LAB_BUF){xo.innerHTML='<div class="labw" style="margin-top:8px">الملف الأصلي مش محفوظ — ارفعه تاني لو عايز البصمة.</div>';return;}
    xo.innerHTML='<div class="mini" style="margin-top:6px">بنحسب البصمة…</div>';
    try{
      const hb=await crypto.subtle.digest('SHA-256',LAB_BUF);
      const sha=[...new Uint8Array(hb)].map(b=>b.toString(16).padStart(2,'0')).join('');
      // CRC32
      let crcTable=window.__crcT;if(!crcTable){crcTable=[];for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;crcTable[n]=c>>>0;}window.__crcT=crcTable;}
      const u=new Uint8Array(LAB_BUF);let crc=0xFFFFFFFF;
      for(let i=0;i<u.length;i++)crc=crcTable[(crc^u[i])&0xFF]^(crc>>>8);
      crc=(crc^0xFFFFFFFF)>>>0;
      xo.innerHTML='<div class="labw" style="margin-top:8px">🔐 بصمة الملف (للتأكد إن نسختك سليمة زي الأصل):<br><b dir="ltr" style="font-size:12px">SHA-256: '+sha+'</b><br><b dir="ltr">CRC32: '+crc.toString(16).padStart(8,'0').toUpperCase()+'</b> · الحجم: '+fmtSize(LAB_BUF.byteLength)+'<br><span class="mini">لو عندك نسختين من نفس الملف والبصمة مختلفة يبقى واحدة فيهم اتعدلت أو بوظت في النقل.</span></div>';
    }catch(e){xo.innerHTML='<div class="labw" style="margin-top:8px">معرفناش نحسب البصمة في المتصفح ده.</div>';}
  };
  const pf=document.getElementById('labPdf');
  if(pf)pf.onclick=()=>{
    if(!LABR||!LABR.rows)return;
    const rows=LABR.rows;
    const w=window.open('','_blank');
    if(!w)return;
    const d=new Date();
    w.document.write('<!doctype html><html dir="rtl" lang="ar"><head><meta charset="utf-8"><title>تقرير '+escH(LABR.name)+' — سات برو</title><style>body{font-family:Tahoma,Arial,sans-serif;padding:20px;color:#111}h1{font-size:20px}table{width:100%;border-collapse:collapse;font-size:12px;margin-top:12px}th,td{border:1px solid #999;padding:4px 6px;text-align:right}th{background:#eee}.mini{color:#555;font-size:11px;margin-top:14px}</style></head><body>'+
    '<h1>🛰️ تقرير ملف القنوات — سات برو</h1><div>الملف: <b>'+escH(LABR.name)+'</b> · عدد القنوات: '+rows.length+' · التاريخ: '+d.toLocaleDateString('ar-EG')+'</div>'+
    '<table><tr><th>#</th><th>القناة</th><th>التردد</th><th>الاستقطاب</th><th>الترميز</th></tr>'+
    rows.map((r,i)=>'<tr><td>'+(i+1)+'</td><td>'+escH(r.name)+'</td><td>'+(r.f||'—')+'</td><td>'+(r.p==='V'?'رأسي':r.p==='H'?'أفقي':'—')+'</td><td>'+(r.sr||'—')+'</td></tr>').join('')+
    '</table><div class="mini">اتعمل بواسطة sat-pro.pages.dev — Designed &amp; Programmed by Ahmed Samy</div></body></html>');
    w.document.close();
    setTimeout(()=>{try{w.print();}catch(e){}},400);
  };
}
function labShowGeneric(parsed,size,kind){""")

# insert extras bar into labShowGeneric
rep("""  h+='<div class="bar" style="margin-top:14px"><button class="btn2" id="labToBin">🔄 حوّله لـ BIN (Sunplus)</button><button class="btn2" id="labToSdx">🔄 حوّله لـ sdx</button><button class="btn2" id="labToE2">🔄 حوّله لـ Enigma2 (zip)</button><button class="btn2" id="labSort">🗂️ رتّب بالتصنيفات (قرآن أولًا)</button><button class="btn2 alt" id="labGoCmp">⚖️ قارنه بملف تاني</button></div>';
  out.innerHTML=h;
  labWireClean();
  document.getElementById('labToBin').onclick=labToBin;
  document.getElementById('labToSdx').onclick=labToSdx;
  document.getElementById('labToE2').onclick=labToE2;
  document.getElementById('labSort').onclick=labSortCats;
  labWireCmp();
}""",
"""  h+='<div class="bar" style="margin-top:14px"><button class="btn2" id="labToBin">🔄 حوّله لـ BIN (Sunplus)</button><button class="btn2" id="labToSdx">🔄 حوّله لـ sdx</button><button class="btn2" id="labToE2">🔄 حوّله لـ Enigma2 (zip)</button><button class="btn2" id="labSort">🗂️ رتّب بالتصنيفات (قرآن أولًا)</button><button class="btn2 alt" id="labGoCmp">⚖️ قارنه بملف تاني</button></div>';
  h+=labExtrasHtml();
  out.innerHTML=h;
  labWireClean();
  document.getElementById('labToBin').onclick=labToBin;
  document.getElementById('labToSdx').onclick=labToSdx;
  document.getElementById('labToE2').onclick=labToE2;
  document.getElementById('labSort').onclick=labSortCats;
  labWireCmp();
  labWireExtras();
}""")

# insert extras bar into labShowSdx
rep("""  h+='<div class="bar" style="margin-top:14px">'+(dupNames.length?'<button class="btn2" id="labDedup">🧹 نزّل نسخة من غير مكرر</button>':'')+'<button class="btn2" id="labToBin">🔄 حوّله لـ BIN (Sunplus)</button><button class="btn2" id="labToE2">🔄 حوّله لـ Enigma2 (zip)</button><button class="btn2" id="labSort">🗂️ رتّب بالتصنيفات (قرآن أولًا)</button><button class="btn2 alt" id="labGoCmp">⚖️ قارنه بملف تاني</button></div>';
  out.innerHTML=h;
  labWireClean();
  const dd=document.getElementById('labDedup'); if(dd)dd.onclick=labDedupe;
  document.getElementById('labToBin').onclick=labToBin;
  document.getElementById('labToE2').onclick=labToE2;
  document.getElementById('labSort').onclick=labSortCats;
  labWireCmp();
}""",
"""  h+='<div class="bar" style="margin-top:14px">'+(dupNames.length?'<button class="btn2" id="labDedup">🧹 نزّل نسخة من غير مكرر</button>':'')+'<button class="btn2" id="labToBin">🔄 حوّله لـ BIN (Sunplus)</button><button class="btn2" id="labToE2">🔄 حوّله لـ Enigma2 (zip)</button><button class="btn2" id="labSort">🗂️ رتّب بالتصنيفات (قرآن أولًا)</button><button class="btn2 alt" id="labGoCmp">⚖️ قارنه بملف تاني</button></div>';
  h+=labExtrasHtml();
  out.innerHTML=h;
  labWireClean();
  const dd=document.getElementById('labDedup'); if(dd)dd.onclick=labDedupe;
  document.getElementById('labToBin').onclick=labToBin;
  document.getElementById('labToE2').onclick=labToE2;
  document.getElementById('labSort').onclick=labSortCats;
  labWireCmp();
  labWireExtras();
}""")

open(site, 'w', encoding='utf-8').write(src)
print('patched OK, size', len(src))

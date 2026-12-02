#!/usr/bin/env python3
"""Patch index.html: merge two files (#4), bulk rename (#5), deep clean (#2)."""
site = '/home/sandbox/nilesat/site/index.html'
src = open(site, encoding='utf-8').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'match count %d for: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

# extend extras bar with edit tools
rep("""  '<button class="btn2" id="labSha">🔐 بصمة الملف</button><button class="btn2" id="labPdf">🖨️ تقرير PDF</button></div>'+
  '<div id="labXout"></div>';""",
"""  '<button class="btn2" id="labSha">🔐 بصمة الملف</button><button class="btn2" id="labPdf">🖨️ تقرير PDF</button></div>'+
  '<div class="bar" style="margin-top:10px;flex-wrap:wrap"><button class="btn2" id="labMerge">➕ ادمج ملف تاني معاه</button><input type="file" id="labMergeFile" style="display:none">'+
  '<button class="btn2" id="labRen">✏️ إعادة تسمية جماعية</button>'+
  '<button class="btn2" id="labDeep">🧽 تنظيف شامل (مكرر + ميت + ناقص)</button>'+
  '<button class="btn2 alt" id="labUndo" style="display:none">↩️ تراجع عن آخر تعديل</button></div>'+
  '<div id="labXout"></div>';""")

# wire the new buttons at the end of labWireExtras (before its closing brace)
rep("""  const pf=document.getElementById('labPdf');
  if(pf)pf.onclick=()=>{""",
"""  // ---- merge / rename / deep-clean (#4 #5 #2) ----
  const mg=document.getElementById('labMerge');
  if(mg)mg.onclick=()=>document.getElementById('labMergeFile').click();
  const mgf=document.getElementById('labMergeFile');
  if(mgf)mgf.onchange=async e=>{
    const f=e.target.files[0];e.target.value='';if(!f)return;
    const xo=document.getElementById('labXout');
    xo.innerHTML='<div class="mini" style="margin-top:6px">بنفحص الملف التاني…</div>';
    try{
      const buf=await f.arrayBuffer();
      const parsed=await labParseFile(f.name,buf);
      const rows2=labRowsFromParsed(parsed);
      if(!rows2.length){xo.innerHTML='<div class="labw" style="margin-top:8px">⚠️ معرفناش نطلّع قنوات من الملف ده — بيدعم sdx وEnigma2 وBIN بتاع Sunplus.</div>';return;}
      labBackup();
      const have=new Set(LABR.rows.map(r=>normAr(r.name)+'|'+(r.f||'')));
      const add=rows2.filter(r=>!have.has(normAr(r.name)+'|'+(r.f||'')));
      LABR.rows=LABR.rows.concat(add);
      LABR.refreshRowsOnly();
      xo.innerHTML='<div class="labw" style="margin-top:8px">✅ اتدمج: ضفنا <b>'+egNum(add.length)+'</b> قناة جديدة من <b>'+escH(f.name)+'</b> (اتجاهلنا '+egNum(rows2.length-add.length)+' موجودين أصلًا). المجموع دلوقتي '+egNum(LABR.rows.length)+' — نزّل النتيجة من أزرار التحويل فوق، أو تراجع من الزرار الرمادي.</div>';
      spTrack('lab:merge');
    }catch(err){xo.innerHTML='<div class="labw" style="margin-top:8px">⚠️ الملف ده مش متدعم للدمج.</div>';}
  };
  const rn=document.getElementById('labRen');
  if(rn)rn.onclick=()=>{
    const xo=document.getElementById('labXout');
    xo.innerHTML='<div class="labw" style="margin-top:8px"><b>✏️ إعادة تسمية جماعية</b> — قاعدة واحدة في المرة:<br>'+
    '<div class="cmp-sel" style="margin-top:8px"><select id="labRenMode" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:9px;font:inherit;font-weight:800">'+
    '<option value="pre">ضيف كلمة قبل الأسماء</option><option value="post">ضيف كلمة بعد الأسماء</option><option value="rep">بدّل كلمة بكلمة</option><option value="num">رقّم القنوات (١. ٢. ٣...)</option><option value="clean">شيل الرموز والمسافات الزيادة</option></select>'+
    '<input id="labRenA" type="text" placeholder="الكلمة (مثال: HD أو قناة)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:9px;font:inherit;font-weight:800">'+
    '<input id="labRenB" type="text" placeholder="الكلمة البديلة (لو بتبدّل)" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:9px;font:inherit;font-weight:800;display:none"></div>'+
    '<button class="btn2" id="labRenGo">طبّق على كل القنوات</button> <span class="mini" id="labRenMsg"></span></div>';
    const mode=document.getElementById('labRenMode');
    mode.onchange=()=>{document.getElementById('labRenB').style.display=mode.value==='rep'?'':'none';};
    document.getElementById('labRenGo').onclick=()=>{
      const a=document.getElementById('labRenA').value.trim(),b=document.getElementById('labRenB').value.trim();
      let n=0;
      labBackup();
      LABR.rows.forEach((r,i)=>{
        const nm=r.name||'';let nn=nm;
        if(mode.value==='pre'&&a)nn=a+' '+nm;
        else if(mode.value==='post'&&a)nn=nm+' '+a;
        else if(mode.value==='rep'&&a&&nm.includes(a))nn=nm.split(a).join(b);
        else if(mode.value==='num')nn=(i+1)+'. '+nm.replace(/^\\d+[.\\-\\s]+/,'');
        else if(mode.value==='clean')nn=nm.replace(/[_*|#]+/g,' ').replace(/\\s+/g,' ').trim();
        if(nn!==nm){r.name=nn;n++;}
      });
      LABR.refreshRowsOnly();
      document.getElementById('labRenMsg').textContent='✅ اتعدلت '+n+' قناة — نزّل النتيجة من أزرار التحويل فوق.';
      spTrack('lab:rename');
    };
  };
  const dp=document.getElementById('labDeep');
  if(dp)dp.onclick=async()=>{
    const xo=document.getElementById('labXout');
    xo.innerHTML='<div class="mini" style="margin-top:6px">بننضّف…</div>';
    labBackup();
    const before=LABR.rows.length;
    // 1) remove missing freq
    let rows=LABR.rows.filter(r=>r.f&&r.sr);
    const noFreq=before-rows.length;
    // 2) dedupe by normalized name+freq
    const seen=new Set();const dups=[];
    rows=rows.filter(r=>{const k=normAr(r.name)+'|'+(r.f||'');if(seen.has(k)){dups.push(r);return false;}seen.add(k);return true;});
    // 3) dead channels (not in current sat DB) when db available
    let dead=0;
    try{
      const db=await labDbNames('');
      if(db){const keep=rows.filter(r=>{const k=normAr(r.name);return !k||db.set.has(k);});dead=rows.length-keep.length;rows=keep;}
    }catch(e){}
    LABR.rows=rows;
    LABR.refreshRowsOnly();
    xo.innerHTML='<div class="labw" style="margin-top:8px">🧽 التنظيف الشامل خلص — اتشال: <b>'+egNum(dups.length)+'</b> مكرر · <b>'+egNum(noFreq)+'</b> ناقص تردد · <b>'+egNum(dead)+'</b> قناة ميتة (مش موجودة في قاعدة سات برو الحديثة). فضل <b>'+egNum(rows.length)+'</b> من '+egNum(before)+'. نزّل النتيجة من أزرار التحويل، أو تراجع.</div>';
    spTrack('lab:deepclean');
  };
  const ud=document.getElementById('labUndo');
  if(ud)ud.onclick=()=>{
    if(LABR._bak){LABR.rows=LABR._bak;LABR._bak=null;LABR.refreshRowsOnly();ud.style.display='none';
      document.getElementById('labXout').innerHTML='<div class="mini" style="margin-top:6px">↩️ رجعنا القنوات زي ما كانت.</div>';}
  };
  const pf=document.getElementById('labPdf');
  if(pf)pf.onclick=()=>{""")

# helper functions (insert before labShowGeneric)
rep("""function labShowGeneric(parsed,size,kind){""",
"""function labBackup(){if(LABR&&!LABR._bak){LABR._bak=LABR.rows.slice();const ud=document.getElementById('labUndo');if(ud)ud.style.display='';}}
function labRowsFromParsed(parsed){
  if(!parsed)return[];
  if(parsed.kind==='e2'&&parsed.e2)return parsed.e2.rows;
  if(parsed.kind==='bin'&&parsed.bin)return parsed.bin.rows;
  if(parsed.kind==='sdx'&&parsed.txt)return labRows(parseSdx(parsed.txt));
  return[];
}
function labShowGeneric(parsed,size,kind){""")

# refreshRowsOnly: re-render just stats+table without full re-init (both show fns rebuild fully, which is fine)
rep("""function labBackup(){""",
"""function labRefreshRows(){
  // re-render count line + table in place, keep buttons wired
  const out=document.getElementById('labOut');
  const c=out.querySelector('.labc');
  const rows=LABR.rows;
  if(c){
    const cells=c.querySelectorAll('div b');
    if(cells[0])cells[0].textContent=egNum(rows.length);
    if(cells[1])cells[1].textContent=egNum(rows.filter(r=>r.stype!==2).length);
    if(cells[2])cells[2].textContent=egNum(rows.filter(r=>r.stype===2).length);
  }
  const tbl=out.querySelector('table.labt');
  if(tbl){
    const tmp=document.createElement('div');tmp.innerHTML=labRowsTable(rows);
    const h4=tbl.previousElementSibling;if(h4&&h4.tagName==='H4')h4.textContent=tmp.querySelector('h4').textContent;
    tbl.replaceWith(tmp.querySelector('table.labt'));
  }
}
function labBackup(){""")

# attach refreshRowsOnly to LABR in both show functions
rep("""  LABR={name:parsed.name,kind,rows,slug};
  LABR.refresh=()=>labShowGeneric(parsed,size,kind);""",
"""  LABR={name:parsed.name,kind,rows,slug};
  LABR.refresh=()=>labShowGeneric(parsed,size,kind);
  LABR.refreshRowsOnly=labRefreshRows;""")

rep("""  LABR={name,p,rows,dupNames,kind:'sdx',slug:(db&&db.slug)||slugGuess(sat)||'7w'};
  LABR.refresh=()=>labShowSdx(name,p,size);""",
"""  LABR={name,p,rows,dupNames,kind:'sdx',slug:(db&&db.slug)||slugGuess(sat)||'7w'};
  LABR.refresh=()=>labShowSdx(name,p,size);
  LABR.refreshRowsOnly=labRefreshRows;""")

open(site, 'w', encoding='utf-8').write(src)
print('patched OK, size', len(src))

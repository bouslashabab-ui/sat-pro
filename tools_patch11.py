import re,datetime
s=open('index.html').read()
anchor='  <div class="panel" id="labCmpPanel" style="display:none">'
assert anchor in s
panel='''  <div class="panel">
    <h3 style="margin-bottom:8px">🔁 المحول الجماعي (١٩)</h3>
    <p class="mini" style="margin-bottom:10px">اختار كذا ملف قنوات مرة واحدة (sdx / Enigma2 zip / BIN) واختار الصيغة المطلوبة، وهيحوّلهم كلهم وينزّلهم واحد ورا التاني.</p>
    <div class="bar"><select id="bcFmt" style="background:var(--card);border:1.5px solid var(--line);color:var(--txt);border-radius:12px;padding:11px;font:inherit;font-weight:800"><option value="bin">BIN (Sunplus)</option><option value="sdx">sdx (ميني)</option><option value="e2">Enigma2 (zip)</option></select>
    <button class="btn2" id="bcPick">📂 اختار الملفات</button><input type="file" id="bcFile" multiple style="display:none"></div>
    <div id="bcOut"></div>
  </div>
'''
s=s.replace(anchor,panel+anchor,1)
js='''/* ---- #19 batch converter ---- */
document.getElementById('bcPick').onclick=()=>document.getElementById('bcFile').click();
document.getElementById('bcFile').onchange=async e=>{
  const files=[...e.target.files],fmt=document.getElementById('bcFmt').value,out=document.getElementById('bcOut');
  if(!files.length)return;
  out.innerHTML='<div class="labw">بيحوّل '+egNum(files.length)+' ملف…</div>';
  const log=[];let ok=0;
  for(const f of files){
    try{
      const parsed=await labParseFile(f.name,await f.arrayBuffer());
      let rows=null;
      if(parsed.kind==='sdx')rows=labRows(parseSdx(parsed.txt));
      else if(parsed.kind==='e2')rows=parsed.e2.rows;
      else if(parsed.kind==='bin')rows=parsed.bin.rows;
      if(!rows||!rows.length){log.push('⛔ '+escH(f.name)+': صيغة مش مدعومة أو فاضي');continue;}
      const base=f.name.replace(/\\.\\w+$/,'');
      if(fmt==='bin')saveBlobFile(base+'.bin',buildDb15(rows,'7w'));
      else if(fmt==='e2')saveBlobFile(base+'_enigma2.zip',buildE2Zip(rows.map(r=>({name:r.name,f:r.f,p:r.p,sr:r.sr,sid:r.sid||0})),'7w'));
      else{const tpl=await (await fetch('data/sdx_template.json?v='+APPV)).json();
        saveBlob(base+'.sdx',buildSdx(rows.filter(r=>r.stype!==2).map(r=>({ar:r.name,en:r.name,f:r.f,p:r.p,sr:r.sr,sid:r.sid||0,apid:r.apid,vpid:r.vpid,cat:'أخرى'})),'7w',tpl),'application/octet-stream');}
      ok++;log.push('✅ '+escH(f.name)+': '+egNum(rows.length)+' قناة');
      await new Promise(r=>setTimeout(r,600));
    }catch(err){log.push('⛔ '+escH(f.name)+': فشل ('+escH(String(err.message||err).slice(0,60))+')');}
  }
  out.innerHTML='<div class="labw"><b>اتحوّل '+egNum(ok)+' من '+egNum(files.length)+'</b><br>'+log.join('<br>')+'</div><div class="mini">الملفات اتنزلت واحد ورا التاني. لو المتصفح سأل «السماح بتنزيلات متعددة» وافق.</div>';
};
'''
a2='/* ---- #17 distribution charts ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

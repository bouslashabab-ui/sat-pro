import re,datetime
s=open('index.html').read()
anchor='  <div class="panel" id="labCmpPanel" style="display:none">'
assert anchor in s
panel='''  <div class="panel">
    <h3 style="margin-bottom:8px">🧬 فحص الفيرموير + تحديد الشيبسيت + مقارنة إصدارين (١٢ / ١٣ / ١٤)</h3>
    <p class="mini" style="margin-bottom:10px">اختار ملف فيرموير (dump أو تحديث .bin/.GX) هيطلعلك نوع الشيبسيت وإصدار اللودر وتاريخ البناء والبصمة. واختار ملف تاني عشان يقارنهم ويقولك فين الاختلاف. الفحص كله على جهازك ومفيش حاجة بتترفع.</p>
    <div class="bar"><button class="btn2" id="fwPickA">📂 الفيرموير الأول</button><input type="file" id="fwFileA" style="display:none">
    <button class="btn2 alt" id="fwPickB">📂 الفيرموير التاني (للمقارنة)</button><input type="file" id="fwFileB" style="display:none"></div>
    <div id="fwOut"></div>
  </div>
'''
s=s.replace(anchor,panel+anchor,1)
lib=open('/tmp/fwlib.js').read()
js=lib+'''
async function fwSha(u8){const h=await crypto.subtle.digest('SHA-256',u8);return [...new Uint8Array(h)].map(x=>x.toString(16).padStart(2,'0')).join('');}
function fwParts(u8){
  const M=0x10000;if(u8.length<M+5||u8[M]!==0xaa||u8[M+1]!==0xbc||u8[M+2]!==0xde||u8[M+3]!==0xfa)return null;
  const be=o=>u8[o]*0x1000000+(u8[o+1]<<16)+(u8[o+2]<<8)+u8[o+3];const p=[];
  for(let k=0;k<u8[M+4]&&k<16;k++){const o=M+5+k*24;let n='';for(let i=0;i<8;i++){const c=u8[o+i];if(c<32||c>126)break;n+=String.fromCharCode(c);}p.push({name:n,addr:be(o+16),size:be(o+8)});}
  return p;
}
let FW_A=null,FW_B=null;
async function fwRender(){
  const out=document.getElementById('fwOut');if(!FW_A){out.innerHTML='';return;}
  const m=fwMeta(FW_A.u8);
  const L=(k,v)=>v?'<div class="labw">'+k+': <b dir="ltr">'+escH(v)+'</b></div>':'';
  let h='<div class="labw">📄 <b>'+escH(FW_A.name)+'</b> · '+fmtSize(m.size)+'</div>'+
   '<div class="labw">🔧 الشيبسيت: <b>'+(m.chips.length?m.chips.map(escH).join('، '):'مش معروف من الملف ده')+'</b></div>'+
   L('اللودر',m.loader)+L('نواة لينكس',m.linux)+L('تاريخ البناء',m.build)+L('رقم الإصدار',m.ver)+L('الموديل',m.model)+
   '<div class="labw">🔐 SHA-256: <span dir="ltr" style="font-size:11px;word-break:break-all">'+await fwSha(FW_A.u8)+'</span></div>';
  if(FW_B){
    const d=fwDiff(FW_A.u8,FW_B.u8),parts=fwParts(FW_A.u8);
    const where=r=>{if(!parts)return '';const q=parts.find(p=>r.start>=p.addr&&r.start<p.addr+p.size);return q?' ('+escH(q.name)+')':'';};
    const mb=fwMeta(FW_B.u8);
    h+='<h4 style="margin-top:12px">⚖️ مقارنة مع <b>'+escH(FW_B.name)+'</b></h4>'+
     (d.diffBlocks===0&&d.sizeA===d.sizeB?'<div class="labw" style="color:var(--ok)">✅ الملفين متطابقين بايت ببايت.</div>':
      '<div class="labw">الاختلاف في <b>'+egNum(d.diffBlocks)+'</b> من '+egNum(d.blocks)+' بلوك (٤ كيلو).'+(d.sizeA!==d.sizeB?'<br>⚠️ الحجم مختلف: '+fmtSize(d.sizeA)+' مقابل '+fmtSize(d.sizeB):'')+'</div>'+
      '<div class="labw">'+d.ranges.slice(0,15).map(r=>'<span dir="ltr">0x'+r.start.toString(16).toUpperCase()+' → 0x'+r.end.toString(16).toUpperCase()+'</span>'+where(r)).join('<br>')+(d.ranges.length>15?'<br>… و'+egNum(d.ranges.length-15)+' نطاق تاني':'')+'</div>')+
     ((m.loader||mb.loader)&&m.loader!==mb.loader?'<div class="labw">اللودر: '+escH(m.loader||'—')+' ← '+escH(mb.loader||'—')+'</div>':'')+
     ((m.build||mb.build)&&m.build!==mb.build?'<div class="labw">تاريخ البناء: '+escH(m.build||'—')+' ← '+escH(mb.build||'—')+'</div>':'');
  }
  out.innerHTML=h;
}
['A','B'].forEach(k=>{
  document.getElementById('fwPick'+k).onclick=()=>document.getElementById('fwFile'+k).click();
  document.getElementById('fwFile'+k).onchange=async e=>{const f=e.target.files[0];if(!f)return;const v={name:f.name,u8:new Uint8Array(await f.arrayBuffer())};if(k==='A')FW_A=v;else FW_B=v;fwRender();};
});
'''
a2='/* ---- #21 precise angles table + #41 install cost ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

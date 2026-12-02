#!/usr/bin/env python3
"""Patch index.html: encoding fix (#6) + ready category templates (#16)."""
site = '/home/sandbox/nilesat/site/index.html'
src = open(site, encoding='utf-8').read()

def rep(old, new):
    global src
    assert src.count(old) == 1, 'match count %d for: %r' % (src.count(old), old[:80])
    src = src.replace(old, new)

# add the two buttons next to the arabize button in BOTH bars
old_bar = """<button class="btn2" id="labArz">🕌 عرّب الأسماء</button><button class="btn2" id="labNoTest">🧪 احذف قنوات التجربة</button><button class="btn2" id="labNoAdult">🔞 احذف قنوات الكبار</button>"""
new_bar = """<button class="btn2" id="labArz">🕌 عرّب الأسماء</button><button class="btn2" id="labFix">🔧 صلّح الأسماء المكسورة</button><button class="btn2" id="labTpl">🎁 قوالب جاهزة</button><button class="btn2" id="labNoTest">🧪 احذف قنوات التجربة</button><button class="btn2" id="labNoAdult">🔞 احذف قنوات الكبار</button>"""
assert src.count(old_bar) == 2
src = src.replace(old_bar, new_bar)

# wire the new buttons inside labWireClean (runs in both show functions)
rep("""function labWireClean(){
  const a=document.getElementById('labArz');if(a)a.onclick=labArabize;""",
"""function labWireClean(){
  const a=document.getElementById('labArz');if(a)a.onclick=labArabize;
  const fx=document.getElementById('labFix');if(fx)fx.onclick=labFixMojibake;
  const tp=document.getElementById('labTpl');if(tp)tp.onclick=labTemplates;""")

# new feature functions before labWireClean
rep("""function labWireClean(){""",
"""// #6 mojibake repair: names saved with wrong encoding (UTF-8/cp1256 mixups)
function labFixMojibake(){
  if(!LABR||!LABR.rows)return;
  const looksBroken=s=>/[ÃÄÅÆÇÈÉÊËÌÍÎÏÐÑÒÓÔÕÖØÙÚÛÜÝÞÞ]/.test(s)&&/[Ã-ÿ]{3,}/.test(s);
  const repair=s=>{
    try{
      const bytes=Uint8Array.from([...s].map(c=>c.charCodeAt(0)&255));
      for(const enc of ['windows-1256','utf-8']){
        const t=new TextDecoder(enc,{fatal:false}).decode(bytes);
        if(/[\\u0600-\\u06FF]{2,}/.test(t)&&!looksBroken(t))return t;
      }
    }catch(e){}
    return null;
  };
  let n=0;
  labBackup();
  LABR.rows.forEach(r=>{
    if(r.name&&looksBroken(r.name)){const t=repair(r.name);if(t&&t!==r.name){r.name=t;n++;}}
  });
  if(n){LABR.refreshRowsOnly();labNote('🔧 اتصلحت أسماء <b>'+egNum(n)+'</b> قناة كانت مكسورة الترميز (كانت باينة رموز غريبة بدل العربي).');}
  else labNote('✅ مفيش أسماء مكسورة الترميز في الملف ده — كل الأسماء سليمة.');
  spTrack('lab:fixenc');
}
// #16 ready templates: filter the file to a ready-made category bundle
async function labTemplates(){
  if(!LABR||!LABR.rows)return;
  const slug=LABR.slug||'7w';
  let chans;
  try{chans=(await (await fetch('data/sat_'+slug+'.json')).json()).channels;}catch(e){chans=null;}
  const bySid=new Map(),byName=new Map();
  if(chans)chans.forEach(c=>{const cat=c.cat||'أخرى';const k1=normAr(c.ar);if(k1)byName.set(k1,cat);const k2=normAr(c.en);if(k2)byName.set(k2,cat);if(c.sid)bySid.set(c.sid,cat);});
  const catOf=r=>bySid.get(r.sid)||byName.get(normAr(r.name))||'أخرى';
  const TPLS=[['قرآن ودين بس',['قرآن ودين']],['أطفال بس',['أطفال']],['رياضة بس',['رياضة']],['أخبار بس',['أخبار']],['أغاني بس',['أغاني وموسيقى']],['مسلسلات وأفلام بس',['مسلسلات','دراما وأفلام عربي','أفلام عربي','أفلام أجنبي','أفلام']],['محليات وتوك شو بس',['محليات وتوك شو']]];
  const out=document.getElementById('labXout');
  out.innerHTML='<div class="labw" style="margin-top:8px"><b>🎁 قوالب جاهزة</b> — خلّي في الملف نوع واحد بس من القنوات:<br><div class="bar" style="margin-top:8px;flex-wrap:wrap">'+
    TPLS.map((t,i)=>'<button class="btn2" data-tpl="'+i+'">'+t[0]+'</button>').join('')+'</div><span class="mini" id="labTplMsg"></span></div>';
  out.querySelectorAll('[data-tpl]').forEach(b=>b.onclick=()=>{
    const t=TPLS[+b.dataset.tpl];
    labBackup();
    const before=LABR.rows.length;
    LABR.rows=LABR.rows.filter(r=>r.stype===2||t[1].includes(catOf(r)));
    LABR.refreshRowsOnly();
    document.getElementById('labTplMsg').textContent='✅ فضّل '+LABR.rows.length+' قناة من '+before+' في قالب «'+t[0]+'» — نزّل من أزرار التحويل أو تراجع.';
    spTrack('lab:tpl');
  });
}
function labWireClean(){""")

open(site, 'w', encoding='utf-8').write(src)
print('patched OK, size', len(src))

import re,datetime
s=open('index.html').read()
anchor='<div class="panel">\n    <h3>☀️ تقويم انقطاع الشمس (٣٦)</h3>'
assert anchor in s
panel='''<div class="panel">
    <h3>🗺️ خريطة الرؤية للقمر (٢٤)</h3>
    <p class="mini">خريطة ملونة بتوري ارتفاع القمر المختار فوق الأفق في كل مكان بالمنطقة (من المغرب لإيران). الأخضر = ارتفاع كويس والأحمر = القمر واطي أو مش باين. دي خريطة <b>رؤية هندسية</b> مش خريطة قوة الإشارة (قوة البث بتختلف حسب القمر).</p>
    <div class="row"><label>القمر</label><select id="mpSat"></select></div>
    <button class="btn2" id="mpGo">ارسم الخريطة</button>
    <canvas id="mpCv" width="640" height="400" style="width:100%;max-width:640px;border-radius:12px;margin-top:10px;display:none;background:#0a1020"></canvas>
    <div id="mpLeg" class="mini"></div>
  </div>

  '''
s=s.replace(anchor,panel+anchor,1)
js='''/* ---- #24 visibility map ---- */
(function(){const e=document.getElementById('mpSat');TSATS.forEach((t,i)=>{const o=document.createElement('option');o.value=i;o.textContent=t[0];e.appendChild(o);});})();
document.getElementById('mpGo').onclick=()=>{
  const slon=TSATS[+document.getElementById('mpSat').value][1];
  const cv=document.getElementById('mpCv'),ctx=cv.getContext('2d');cv.style.display='block';
  const W=cv.width,H=cv.height,LON0=-10,LON1=70,LAT0=10,LAT1=45,rad=Math.PI/180;
  const img=ctx.createImageData(W,H);
  for(let y=0;y<H;y++)for(let x=0;x<W;x++){
    const lon=LON0+(x/W)*(LON1-LON0),lat=LAT1-(y/H)*(LAT1-LAT0);
    const c=Math.cos((slon-lon)*rad)*Math.cos(lat*rad);
    let r,g,b;
    if(c<0.15127){r=40;g=10;b=10;}
    else{const el=Math.atan((c-0.15127)/Math.sqrt(1-c*c))/rad;
      if(el<10){r=200;g=40;b=40;}else if(el<20){r=230;g=140;b=40;}else if(el<30){r=230;g=210;b=60;}else{r=60;g=190;b=100;}}
    const k=(y*W+x)*4;img.data[k]=r;img.data[k+1]=g;img.data[k+2]=b;img.data[k+3]=255;
  }
  ctx.putImageData(img,0,0);
  const X=lon=>(lon-LON0)/(LON1-LON0)*W,Y=lat=>(LAT1-lat)/(LAT1-LAT0)*H;
  ctx.strokeStyle='rgba(255,255,255,.18)';ctx.fillStyle='#fff';ctx.font='12px sans-serif';
  for(let lo=0;lo<=60;lo+=10){ctx.beginPath();ctx.moveTo(X(lo),0);ctx.lineTo(X(lo),H);ctx.stroke();ctx.fillText(lo+'E',X(lo)+2,H-4);}
  for(let la=15;la<=40;la+=5){ctx.beginPath();ctx.moveTo(0,Y(la));ctx.lineTo(W,Y(la));ctx.stroke();ctx.fillText(la+'N',2,Y(la)-2);}
  const pts=[['Cairo',31.24,30.04],['Riyadh',46.68,24.71],['Casablanca',-7.6,33.57],['Baghdad',44.4,33.3],['Khartoum',32.5,15.6]];
  ctx.fillStyle='#000';ctx.strokeStyle='#fff';
  pts.forEach(p=>{ctx.beginPath();ctx.arc(X(p[1]),Y(p[2]),4,0,7);ctx.fill();ctx.stroke();ctx.fillStyle='#fff';ctx.fillText(p[0],X(p[1])+6,Y(p[2])+4);ctx.fillStyle='#000';});
  document.getElementById('mpLeg').innerHTML='🟢 فوق ٣٠° ممتاز · 🟡 ٢٠-٣٠° كويس · 🟠 ١٠-٢٠° صعب (أي عائق يقطع) · 🔴 تحت ١٠° أو مش باين';
};
'''
a2='/* ---- #21 precise angles table + #41 install cost ---- */'
assert a2 in s
s=s.replace(a2,js+a2,1)
s=re.sub(r"const APPV='\d+';","const APPV='"+datetime.datetime.now().strftime('%Y%m%d%H%M')+"';",s)
open('index.html','w').write(s)
open('/tmp/main.js','w').write('\n'.join(re.findall(r'<script>(.*?)</script>',s,re.S)))

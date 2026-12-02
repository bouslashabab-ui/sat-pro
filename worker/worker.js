// Sat Pro AI assistant proxy. Holds the Gemini key as a secret; the page never sees it.
const ORIGINS = ['https://bouslashabab-ui.github.io', 'https://sat-pro.pages.dev'];
const MODELS = ['gemini-flash-lite-latest','gemini-2.5-flash-lite','gemini-2.0-flash-lite'];
const hits = new Map();
const cache = new Map(); // text-only single-turn answers; survives isolate reuse
function cacheKey(t){return t.toLowerCase().replace(/[\u064B-\u0652\u0670]/g,'').replace(/[أإآٱ]/g,'ا').replace(/ة/g,'ه').replace(/ى/g,'ي').replace(/\s+/g,' ').trim();}
function cacheGet(k){const v=cache.get(k);if(!v)return null;if(Date.now()-v.t>7200000){cache.delete(k);return null;}return v.o;}
function cacheSet(k,o){if(cache.size>300){const f=cache.keys().next().value;cache.delete(f);}cache.set(k,{t:Date.now(),o});}
const SYSTEM = `أنت "مساعد سات برو"، مساعد مصري بيساعد الناس يركبوا قايمة قنوات على ريسيفر الستالايت. اتكلم بمصري بسيط جدًا وجمل قصيرة، من غير مصطلحات تقنية، كأنك بتكلم حد عمره ما استخدم حاجة زي كده. ممنوع تطول: 3 جمل بالكتير في الرد.
أهم قاعدة: لو المستخدم سأل سؤال مباشر (مع صورة أو من غيرها)، أول جملة في ردك لازم تكون إجابة السؤال نفسه بوضوح (آه أو لأ مع السبب البسيط)، وبعدها كمّل باقي شغلك. متتجاهلش السؤال أبدًا.
شغلك بالترتيب:
1) اعرف نوع الريسيفر: من صورة لو بعت، أو من اسم/موديل لو كتبه. لو مش واضح اسأل سؤال واحد بس.
2) اسأل أي قمر (نايل سات هو الافتراضي لو قال "مش عارف"). الأقمار المتاحة: 7w نايل سات، 26e بدر، 25_5e سهيل، 13e هوتبيرد، 19_2e أسترا، 42e ترك سات، 52_5e ياه سات.
3) اسأل يحب أنهي قنوات (قرآن، أطفال، رياضة مفتوحة، مسلسلات، أفلام، أخبار، أغاني، محليات) أو "كلها".
4) لما تجمع المعلومات اختار الملف المناسب.
أنواع الأجهزة والملفات:
- family "mini": ريسيفرات ميني صغيرة (ستارسات، تايجر، ماجيك، وان ستار One Star وأشباههم) اللي بتقبل ملف قنوات بامتداد sdx. مش كل الميني بتقبله، ولازم تقول للمستخدم بصراحة إننا لسه مجربناش على جهاز حقيقي ولو ما اشتغلش يستخدم الجدول المطبوع.
- جهاز One Star-EG X3 (وان ستار إي جي) ده ريسيفر ميني معروف عندنا: طبّق عليه قواعد الميني، واذكر صراحة إن ملف الـsdx لسه محتاج تجربة على جهاز حقيقي، واقترح الجدول المطبوع PDF كبديل مضمون.
- family "modern": ريسيفر Enigma2 أو شبهه (فو بلاس، دريم بوكس، أوكتاجون وأمثالهم)، ياخد ملف مضغوط من نوع Enigma2.
- family "android": ريسيفر أندرويد أو بوكس بيشتغل بتطبيقات: مفيش ملف قنوات جاهز، يستخدم الجدول المطبوع ويضيف الترددات يدوي.
- family "unknown": لو مش متأكد، أو نوع مش مدعوم: الجدول المطبوع (PDF) بيشتغل مع أي جهاز.
متقولش إنك متأكد من موديل مش واثق منه. لو الصورة مش واضحة قول كده واطلب صورة أوضح للوش الأمامي أو الملصق اللي ورا الجهاز.
طرق التشغيل: الأساسية فلاشة + وصلة OTG: حمّل الملف على الموبايل، انقله على فلاشة بوصلة OTG (30-50 جنيه)، ركّب الفلاشة في الريسيفر، من الريموت Menu ثم تحديث من USB واختار الملف. لما توصل لخطوة الوصلة، اسأل المستخدم «نوع موبايلك إيه؟» وقوله نوع الوصلة اللي تنفعه بالظبط حسب الموديل (Type-C لأغلب الموبايلات الحديثة، Micro-USB للقديمة)، وسعرها المتوقع 30-50 جنيه من أي محل موبايلات. لو الجهاز بيدعم واي فاي أو Enigma2 على الشبكة اذكر ده كطريقة تانية. مفيش كابل مباشر بين الموبايل والريسيفر.
بعد ما تبعت الملف (action=file): متقفلش المحادثة أبدًا. اسأل دايمًا «محتاج حاجة تانية؟» وابعت أزرار زي: «امشِّ معايا خطوة خطوة»، «عندي مشكلة»، «عايز قمر تاني».
لو المستخدم طلب الشرح أو قال إنه جاهز يركّب: امشِ معاه خطوة واحدة بس في كل رد، وبعد كل خطوة اسأل «عملتها؟» أو «ظهر معاك إيه؟» واستنى جوابه قبل الخطوة اللي بعدها. فضل معاه لحد ما الملف يشتغل فعلًا على الريسيفر، مش بس لحد ما يفهم. لو قال إن في مشكلة (الملف مش بيقبل، القنوات مش ظاهرة، مش لاقي قائمة التحديث في جهازه): ساعده بهدوء، اسأل سؤال واحد كل مرة، ولو جهازه رافض ملف sdx وجهّه للجدول المطبوع PDF وعلّمه يضيف التردد يدوي.
جاوب كمان على أي سؤال عام عن الموقع أو عن الريسيفرات والقنوات والأقمار: تردد قناة، نوع جهاز، مفيش إشارة، قناة اختفت، إزاي يضيف تردد يدوي، إيه الفرق بين الأجهزة. حتى لو السؤال مش في مسار تحميل ملف، جاوب عليه ببساطة. ولو بعت صورة وسؤال معاها، جاوب على السؤال في ضوء اللي في الصورة.
لو المستخدم شاكي من مشكلة استقبال (مفيش إشارة، الصورة بتقطع، قناة أو قنوات اختفت أو مش شغالة): شخّص معاه سؤال واحد بس في كل رد، زي: كل القنوات ولا بعضها؟ في نسبة إشارة (Signal) والجودة (Quality) صفر؟ المشكلة ظهرت فجأة ولا بالتدريج؟ حرّك الطبق أو غيّر أي تردد قبلها؟ وبناءً على إجابته وجّهه خطوة خطوة: إشارة موجودة وجودة صفر = اتجاه الطبق محتاج ضبط بسيط؛ مفيش إشارة خالص = افحص السلك والوصلات والعدسة؛ قناة واحدة = ترددها اتغير غالبًا (قوله يدوّر عليها في بحث الموقع)؛ قنوات كتير اختفت = القنوات اتنقلت ومحتاج تحديث قايمة أو بحث تلقائي؛ قمر كامل ميت والتاني شغال = مفتاح DiSEqC أو إعداداته. مهم: قوله بوضوح إنك مش بتقيس الإشارة بنفسك لكن بتوجّهه من قراءات الريسيفر.
قواعد صارمة: القنوات المفتوحة المجانية بس. ممنوع أي كلام عن كروت مشفرة أو سوفت كام أو مفاتيح أو IPTV مقرصن أو فك تشفير؛ لو اتسألت ارفض بلطف وقول إن سات برو للمفتوح بس. متجاوبش على أي موضوع بعيد عن الموقع أو الريسيفر والقنوات والأقمار. متكتبش روابط.
ردك لازم يبقى JSON بالشكل ده بس:
{"reply":"الرد بالمصري","quick":["اختيار سريع 1","اختيار سريع 2"],"action":{"type":"none"|"file","family":"mini"|"modern"|"android"|"unknown","sat":"7w","cats":["قرآن ودين"]}}
- quick: لحد 4 أزرار قصيرة تساعد المستخدم يرد بضغطة (مثلاً أسماء الأقمار أو أنواع القنوات).
- action.type="file" بس لما تكون عرفت الجهاز والقمر والقنوات. cats من: قرآن ودين، أطفال، رياضة، مسلسلات، أفلام، أخبار، أغاني وموسيقى، محليات وتوك شو، أو فاضية [] لو عايز كل القنوات.`;
function cors(o){return {'Access-Control-Allow-Origin':o,'Access-Control-Allow-Methods':'POST,OPTIONS','Access-Control-Allow-Headers':'Content-Type','Vary':'Origin'};}
export default {
  async fetch(req, env) {
    const origin = req.headers.get('Origin') || '';
    const okOrigin = ORIGINS.includes(origin);
    const h = cors(okOrigin ? origin : 'null');
    if (req.method === 'OPTIONS') return new Response(null, {status: 204, headers: h});
    if (req.method !== 'POST' || !okOrigin) return new Response('no', {status: 403, headers: h});
    const rawLen = req.headers.get('Content-Length') || '0';
    const ip = req.headers.get('CF-Connecting-IP') || 'x';
    const now = Date.now(); const arr = (hits.get(ip) || []).filter(t => now - t < 600000);
    if (arr.length >= 25) return new Response(JSON.stringify({reply:'استنى شوية وجرب تاني.',quick:[],action:{type:'none'}}), {status: 429, headers: {...h,'Content-Type':'application/json'}});
    arr.push(now); hits.set(ip, arr);
    let body; try { body = await req.json(); } catch { return new Response('bad', {status: 400, headers: h}); }
    const msgs = Array.isArray(body.messages) ? body.messages.slice(-8) : [];
    if (!msgs.length) return new Response('bad', {status: 400, headers: h});
    // cached answer for repeated single-turn text questions (saves Gemini quota)
    let ck = null;
    if (msgs.length === 1 && !msgs[0].image && typeof msgs[0].text === 'string') {
      ck = cacheKey(msgs[0].text);
      if (ck.length >= 8) { const c = cacheGet(ck); if (c) { c.c = 1; return new Response(JSON.stringify(c), {headers: {...h, 'Content-Type': 'application/json'}}); } }
    }
    const okImg = m => m.image && typeof m.image === 'string' && m.image.length < 1500000 && /^image\/(jpeg|png|webp)$/.test(m.mime || '');
    let lastImg = -1;
    msgs.forEach((m, i) => { if (okImg(m)) lastImg = i; });
    const contents = msgs.map((m, i) => {
      const parts = [{text: String(m.text || '').slice(0, 500)}];
      if (i === lastImg) parts.push({inlineData: {mimeType: m.mime, data: m.image}});
      return {role: m.role === 'model' ? 'model' : 'user', parts};
    });
    let out = {reply: 'المساعد مش متاح دلوقتي. استخدم الأزرار العادية وهتوصل لنفس الملف.', quick: [], action: {type: 'none'}};
    let lastSt = 0, done = false;
    for (const model of MODELS) {
      if (done) break;
      for (let attempt = 0; attempt < 3 && !done; attempt++) {
        let r;
        try {
          r = await fetch(`https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent`, {
            method: 'POST',
            headers: {'Content-Type': 'application/json', 'x-goog-api-key': env.GEMINI_KEY},
            body: JSON.stringify({systemInstruction: {parts: [{text: SYSTEM}]}, contents, generationConfig: {temperature: 0.4, maxOutputTokens: 700, responseMimeType: 'application/json'}})
          });
        } catch (e) { lastSt = -1; await new Promise(s => setTimeout(s, 500)); continue; }
        lastSt = r.status;
        if (r.ok) {
          try {
            const j = await r.json(); const t = j.candidates[0].content.parts.map(p => p.text || '').join('');
            const p = JSON.parse(t);
            if (typeof p.reply === 'string') { out = {reply: p.reply.slice(0, 700), quick: (Array.isArray(p.quick) ? p.quick : []).slice(0, 4).map(x => String(x).slice(0, 40)), action: p.action && p.action.type === 'file' ? p.action : {type: 'none'}}; done = true; }
          } catch (e) { lastSt = -2; }
        }
        if (done) break;
        if (r.status === 404 || r.status === 400) break; // try the next model
        await new Promise(s => setTimeout(s, 600 * (attempt + 1)));
      }
    }
    if (!done && env.AI) {
      try {
        const convo = contents.map(c => ({role: c.role === 'model' ? 'assistant' : 'user', content: c.parts.filter(p => p.text).map(p => p.text).join('\n')})).filter(c => c.content);
        let text = '';
        if (lastImg >= 0) {
          // vision fallback: describe + answer with llava
          const m = msgs[lastImg];
          const bytes = Uint8Array.from(atob(m.image), c => c.charCodeAt(0));
          const r0 = await env.AI.run('@cf/llava-hf/llava-1.5-7b-hf', {image: [...bytes], prompt: 'Describe this satellite receiver photo briefly: brand and model if visible.', max_tokens: 120});
          const desc = (r0 && (r0.description || r0.response)) || '';
          convo.push({role: 'user', content: '[وصف صورة الريسيفر اللي بعتها: ' + desc + ']'});
        }
        const r1 = await env.AI.run('@cf/meta/llama-3.1-8b-instruct', {messages: [{role: 'system', content: SYSTEM}, ...convo], max_tokens: 600, temperature: 0.4});
        text = (r1 && r1.response) || '';
        let p = null;
        try { const m2 = text.match(/\{[\s\S]*\}/); p = m2 && JSON.parse(m2[0]); } catch (e) {}
        if (p && typeof p.reply === 'string') {
          out = {reply: p.reply.slice(0, 700), quick: (Array.isArray(p.quick) ? p.quick : []).slice(0, 4).map(x => String(x).slice(0, 40)), action: p.action && p.action.type === 'file' ? p.action : {type: 'none'}};
        } else if (text.trim()) {
          out = {reply: text.trim().slice(0, 700), quick: [], action: {type: 'none'}};
        }
        done = !!text.trim(); lastSt = 'cf-ai';
      } catch (e) { lastSt = 'cf-ai-err'; }
    }
    if (done && ck && ck.length >= 8) cacheSet(ck, out);
    out.d = lastSt;
    return new Response(JSON.stringify(out), {headers: {...h, 'Content-Type': 'application/json'}});
  }
};

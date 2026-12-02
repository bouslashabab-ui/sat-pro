import json, re, unicodedata, datetime

def norm(s):
    if not s: return ''
    s = unicodedata.normalize('NFKD', s.lower())
    s = re.sub(r'[^a-z0-9\u0600-\u06ff]+', '', s)
    for w in ['tv','hd','channel','tvhd']:
        if s.endswith(w) and len(s) > len(w)+2: s = s[:-len(w)]
    return s

CATMAP_MAS = [
    (['قنوات اسلامية','القنوات الصوفية'], 'قرآن ودين'),
    (['قنوات مسيحية'], 'قنوات مسيحية'),
    (['قنوات الأطفال'], 'أطفال'),
    (['القنوات المصرية','قنوات متنوعة'], 'محليات وتوك شو'),
    (['قنوات المسلسلات'], 'مسلسلات'),
    (['قنوات أفلام عربية'], 'أفلام عربي'),
    (['قنوات أفلام أجنبية'], 'أفلام أجنبي'),
    (['القنوات الرياضية'], 'رياضة'),
    (['القنوات الاخبارية'], 'أخبار'),
    (['قنوات موسيقى'], 'أغاني وموسيقى'),
    (['القنوات الوئائقية'], 'وثائقيات'),
    (['قنوات تعليمية','القنوات الثقافية'], 'تعليمية وثقافية'),
    (['قنوات الطبخ'], 'طبخ'),
    (['قنوات الازياء و الموضة'], 'أزياء'),
    (['إقتصاد'], 'اقتصاد'),
    (['قنوات تجريبية'], 'تجريبية'),
    (['قنوات محجوزة ولا تعمل'], 'محجوزة'),
    (['OSN'], 'OSN (مشفرة)'),
    (['BEIN SPORTS'], 'beIN (مشفرة)'),
]
COUNTRIES = {'العراق','اليمن','الجزائر','ليبيا','فلسطين','سوريا','السعودية','الامارات','السودان','ايران','الكويت','المغرب','أفريقيا','لبنان','قطر','الأردن','تونس','فرنسا','سلطنة عمان','الصين','تركيا','البحرين','اليابان','كوريا','قنوات كردية','قنوات الشيعة','قنوات الاحتلال','القنوات الأحمدية'}
def mapcat_mas(c):
    if not c or c == '—': return 'إذاعات'
    for keys, out in CATMAP_MAS:
        if c in keys: return out
    if c in COUNTRIES: return 'قنوات عربية وعالمية'
    return 'أخرى'

GENRE_MAP = {
    'دين':'قرآن ودين','للاطفال':'أطفال','أفلام':'أفلام','مسلسلات':'مسلسلات',
    'رياضة':'رياضة','أخبار':'أخبار','موسيقى':'أغاني وموسيقى','وثائقية':'وثائقيات',
    'ثقافة':'تعليمية وثقافية','طبخ':'طبخ','إقتصاد':'اقتصاد','تسوق':'تسوق',
    'اعلانات إشهارية':'إعلانات','صحة':'صحة','عام':'عام ومتنوع','متنوع':'عام ومتنوع',
    'Entertainment':'عام ومتنوع','جهوية':'عام ومتنوع',
}

over = json.load(open('tools/overrides.json'))          # 7W name -> [ar, cat]
over2 = json.load(open('tools/overrides_sats.json'))    # "POS|name" -> [ar, cat]

mas = json.load(open('tools/raw/masrawy.json'))

SATS = [
    ('7W','نايل سات','7° غربًا','7w'),
    ('26E','بدر / عرب سات','26° شرقًا','26e'),
    ('25_5E','سهيل سات','25.5° شرقًا','25_5e'),
    ('13E','هوتبيرد','13° شرقًا','13e'),
    ('19_2E','أسترا','19.2° شرقًا','19_2e'),
    ('42E','ترك سات','42° شرقًا','42e'),
    ('52_5E','ياه سات','52.5° شرقًا','52_5e'),
]
today = datetime.date.today().isoformat()

# ---- 7W: masrawy join (3 passes) ----
kos7 = json.load(open('tools/raw/kos_7W.json'))
from collections import defaultdict
midx = defaultdict(list)
for m in mas: midx[(m['freq'], m['pol'])].append(m)
used = set(); out7 = []
for c in kos7:
    best = None
    cands = list(midx.get((c['freq'], c['pol']), []))
    if not cands:
        for (f,p), lst in midx.items():
            if p == c['pol'] and abs(f - c['freq']) <= 3: cands += lst
    cn = norm(c['name'])
    for m in cands:
        mn = norm(m['en'])
        if mn and (mn == cn or mn in cn or cn in mn): best = m; break
    if best: used.add(id(best))
    out7.append(dict(ar=best['ar'] if best else None, name=c['name'],
        en=best['en'] if best else None, cat=mapcat_mas(best['cat']) if best else None,
        typ=best['typ'] if best else 'tv', freq=c['freq'], pol=c['pol'], sr=c['sr'],
        fec=c['fec'], std=c['std'], mod=c['mod'], nid=c['nid'], tsid=c['tsid'], sid=c['sid'],
        vpid=c['vpid'], apid=c['apid'], free=bool(c['enc'] and 'مجانا' in c['enc']),
        enc=c['enc'], matched=bool(best), genre=c['genre'], pays=c['pays']))
# pass 2: same-ish name within ±60 MHz
mas_by_norm = defaultdict(list)
for m in mas:
    n = norm(m['en'])
    if n: mas_by_norm[n].append(m)
for o in out7:
    if o['matched']: continue
    cn = norm(o['name'])
    for cand_name, lst in mas_by_norm.items():
        if cn and (cn == cand_name or (len(cn) > 5 and cn in cand_name) or (len(cand_name) > 5 and cand_name in cn)):
            for m in lst:
                if id(m) not in used and abs(m['freq'] - o['freq']) <= 60:
                    o.update(ar=m['ar'], en=m['en'], cat=mapcat_mas(m['cat']), typ=m['typ'], matched=True); used.add(id(m)); break
            if o['matched']: break
# pass 3: exact global
for o in out7:
    if o['matched']: continue
    for m in mas_by_norm.get(norm(o['name']), []):
        if id(m) not in used:
            o.update(ar=m['ar'], en=m['en'], cat=mapcat_mas(m['cat']), typ=m['typ'], matched=True); used.add(id(m)); break
# manual overrides (7W)
for o in out7:
    if not o['matched'] and o['name'] in over:
        o['ar'], o['cat'] = over[o['name']]; o['matched'] = True
for o in out7:
    if not o['cat']: o['cat'] = GENRE_MAP.get(o['genre'], 'عام ومتنوع')
# masrawy-only (radios, stale)
for m in mas:
    if id(m) in used: continue
    out7.append(dict(ar=m['ar'], name=m['en'], en=m['en'], cat=mapcat_mas(m['cat']), typ=m['typ'],
        freq=m['freq'], pol=m['pol'], sr=m['sr'], fec=None, std=None, nid=None, tsid=None,
        sid=None, vpid=None, apid=None, free=('مشفرة' not in mapcat_mas(m['cat'])), enc=None,
        matched=False, masrawy_only=True))

def emit(chs):
    seen = set(); final = []
    for o in chs:
        key = (o.get('ar') or o.get('name'), o['freq'], o['pol'], o.get('typ','tv'))
        if key in seen: continue
        seen.add(key)
        final.append(dict(ar=o.get('ar') or o.get('en') or o['name'], en=o.get('en') or o['name'],
            cat=o['cat'], typ=o.get('typ','tv'), f=o['freq'], p=o['pol'], sr=o['sr'],
            fec=o.get('fec'), std=o.get('std'), mod=o.get('mod'), nid=o.get('nid'), tsid=o.get('tsid'),
            sid=o.get('sid'), vpid=o.get('vpid'), apid=o.get('apid'), free=o.get('free', True)))
    return final

import os
os.makedirs('data', exist_ok=True)
index = []
d7 = emit(out7)
json.dump({'sat':'7w','channels':d7,'updated':today}, open('data/sat_7w.json','w'), ensure_ascii=False, separators=(',',':'))
index.append(dict(slug='7w', name='نايل سات', pos='7° غربًا', n=len(d7), tv=sum(1 for c in d7 if c['typ']=='tv'), sdx=True, default=True))
print('7W final:', len(d7))

for pos, name_ar, pos_ar, slug in SATS[1:]:
    kos = json.load(open(f'tools/raw/kos_{pos}.json'))
    chs = []
    for c in kos:
        nm = c['name']
        key = f"{pos}|{nm}"
        ar, cat = (over2.get(key) or [None, None])
        if not cat: cat = GENRE_MAP.get(c['genre'], 'عام ومتنوع')
        chs.append(dict(ar=ar or nm, en=nm, cat=cat, typ='tv', freq=c['freq'], pol=c['pol'],
            sr=c['sr'], fec=c['fec'], std=c['std'], mod=c['mod'], nid=c['nid'], tsid=c['tsid'], sid=c['sid'],
            vpid=c['vpid'], apid=c['apid'], free=bool(c['enc'] and 'مجانا' in c['enc'])))
    fin = emit(chs)
    json.dump({'sat':slug,'channels':fin,'updated':today}, open(f'data/sat_{slug}.json','w'), ensure_ascii=False, separators=(',',':'))
    index.append(dict(slug=slug, name=name_ar, pos=pos_ar, n=len(fin), tv=len(fin), default=False))
    print(pos, 'final:', len(fin))

json.dump({'sats':index,'updated':today}, open('data/index.json','w'), ensure_ascii=False, indent=1)
print('index written')

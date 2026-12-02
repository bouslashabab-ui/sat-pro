import json, os, zipfile, io

SAT_POS = {'7w':-70,'26e':260,'25_5e':255,'13e':130,'19_2e':192,'42e':420,'52_5e':525}
SAT_XML_NAME = {'7w':'Nilesat 7.0W','26e':'Badr 26.0E','25_5e':'Eshail 25.5E','13e':'Hotbird 13.0E','19_2e':'Astra 19.2E','42e':'Turksat 42.0E','52_5e':'Yahsat 52.5E'}
CAT_ORDER = ['قرآن ودين','أطفال','محليات وتوك شو','مسلسلات','أفلام عربي','دراما وأفلام عربي','أفلام أجنبي','أفلام','رياضة','أخبار','أغاني وموسيقى','وثائقيات','قنوات مسيحية','تعليمية وثقافية','طبخ','أزياء','اقتصاد','صحة','عام ومتنوع','قنوات عربية وعالمية','إذاعات','تسوق','إعلانات','تجريبية','OSN (مشفرة)','beIN (مشفرة)','محجوزة','أخرى']
FEC = {'1/2':1,'2/3':2,'3/4':3,'5/6':4,'7/8':5,'8/9':6,'3/5':7,'4/5':8,'9/10':9,'5/11':10,'7/9':11}
POL = {'H':0,'V':1,'L':2,'R':3}
MOD = {'QPSK':1,'8PSK':2,'16APSK':3,'32APSK':4}
os.makedirs('dl', exist_ok=True)

def gen_e2(slug, channels):
    pos = SAT_POS[slug]
    pos_lamedb = pos if pos > 0 else 3600 + pos   # west -> 3600-x
    ns = pos_lamedb << 16
    tps = {}
    svcs = []
    snum = 0
    for c in channels:
        if not c.get('sid') or not c.get('tsid'): continue
        onid = c.get('nid') or 1
        key = (c['tsid'], onid)
        if key not in tps:
            tps[key] = dict(f=c['f'], p=c['p'], sr=c['sr'] or 27500,
                            fec=FEC.get(c.get('fec'), 0), sys=0 if c.get('std')=='DVB-S' else 1,
                            mod=MOD.get(c.get('mod'), 1))
        stype = 2 if c.get('typ') == 'radio' else 1
        snum += 1
        svcs.append(dict(sid=c['sid'], tsid=c['tsid'], onid=onid, stype=stype,
                         snum=snum, name=c['ar'], cat=c['cat'], free=c.get('free', True)))
    lines = ['eDVB services /4/', 'transponders']
    for (tsid, onid), t in sorted(tps.items()):
        lines.append(f"{ns:08x}:{tsid:04x}:{onid:04x}")
        lines.append(f"\ts {t['f']*1000}:{t['sr']}:{POL.get(t['p'],0)}:{t['fec']}:{pos_lamedb}:2:0:{t['sys']}:{t['mod']}:0:0")
        lines.append('/')
    lines.append('end')
    lines.append('services')
    for s in svcs:
        lines.append(f"{s['sid']:04x}:{ns:08x}:{s['tsid']:04x}:{s['onid']:04x}:{s['stype']}:{s['snum']}")
        lines.append(s['name'])
    lines.append('end')
    lamedb = '\n'.join(lines) + '\n'

    # satellites.xml
    sx = ['<?xml version="1.0" encoding="UTF-8"?>', '<satellites>']
    sx.append(f'\t<sat name="{SAT_XML_NAME[slug]}" flags="1" position="{pos}">')
    for (tsid, onid), t in sorted(tps.items()):
        sx.append(f'\t\t<transponder frequency="{t["f"]*1000}" symbol_rate="{t["sr"]*1000}" polarization="{POL.get(t["p"],0)}" fec_inner="{t["fec"]}" system="{t["sys"]}" modulation="{t["mod"]}"/>')
    sx.append('\t</sat>')
    sx.append('</satellites>')
    satxml = '\n'.join(sx) + '\n'

    def svc_ref(s):
        return f"1:0:{s['stype']}:{s['sid']:X}:{s['tsid']:X}:{s['onid']:X}:{ns:X}:0:0:0:"

    cats = {}
    for s in svcs:
        if not s['free']: continue
        cats.setdefault(s['cat'], []).append(s)
    bq_tv = ['#NAME سات برو']
    files = {}
    i = 0
    for cat in CAT_ORDER:
        if cat not in cats: continue
        tv = [s for s in cats[cat] if s['stype'] == 1]
        radio = [s for s in cats[cat] if s['stype'] == 2]
        for lst, kind in ((tv, 'tv'), (radio, 'radio')):
            if not lst: continue
            i += 1
            fname = f'userbouquet.satpro_{i:02d}.{kind}'
            bq_tv.append(f'#SERVICE 1:7:1:0:0:0:0:0:0:0:FROM BOUQUET "{fname}" ORDER BY bouquet')
            b = [f'#NAME {cat}']
            b.append('#SERVICE 1:64:0:0:0:0:0:0:0:0::')
            b.append(f'#DESCRIPTION —— {cat} ——')
            for s in lst:
                b.append(svc_ref(s))
                b.append(f'#DESCRIPTION {s["name"]}')
            files[fname] = '\n'.join(b) + '\n'
    files['bouquets.tv'] = '\n'.join(bq_tv) + '\n'
    files['lamedb'] = lamedb
    files['satellites.xml'] = satxml
    path = f'dl/sat_pro_enigma2_{slug}.zip'
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for fn, content in files.items():
            z.writestr(fn, content)
    return len(svcs), path

for slug in SAT_POS:
    d = json.load(open(f'data/sat_{slug}.json'))
    n, path = gen_e2(slug, d['channels'])
    print(slug, 'e2 services:', n, '->', path, os.path.getsize(path))

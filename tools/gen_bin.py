import json, os, unicodedata, struct

SAT = {'7w':('Nilesat 7W',70,True),'26e':('Badr 26E',260,False),'25_5e':('Eshail 25.5E',255,False),
       '13e':('Hotbird 13E',130,False),'19_2e':('Astra 19.2E',192,False),'42e':('Turksat 42E',420,False),'52_5e':('Yahsat 52.5E',525,False)}

def enc_field(s, width):
    s = unicodedata.normalize('NFKC', s or '')
    out = bytearray()
    arabic = False
    for ch in s:
        cp = ord(ch)
        if cp < 0x80: out.append(cp)
        elif 0x0621 <= cp <= 0x063A: out.append(0xC1 + cp - 0x0621); arabic = True
        elif 0x0640 <= cp <= 0x0652: out.append(0xE0 + cp - 0x0640); arabic = True
        elif cp == 0x060C: out.append(0xAC); arabic = True
        elif cp == 0x061B: out.append(0xBB); arabic = True
        elif cp == 0x061F: out.append(0xBF); arabic = True
        elif 0x0660 <= cp <= 0x0669: out.append(48 + cp - 0x0660)
        else: out.append(0x3F)
    body = (b'\x02' + bytes(out)) if arabic else bytes(out)
    body = body[:width-1]
    return body + b'\x00' * (width - len(body))

def gen_bin(slug, channels):
    name, pos, west = SAT[slug]
    sats, tps, tvs, radios = [], [], [], []
    tpmap = {}
    flag0 = (0x10 if west else 0) | 0x0e
    sats.append(bytes([flag0,0,0,0]) + enc_field(name,20) + struct.pack('<IHHI', pos, 9750, 10600, 0))
    def rec(c, kind):
        key = (c['f'], c['p'], c.get('sr') or 27500)
        if key not in tpmap:
            tpmap[key] = len(tps)
            tps.append(enc_field(f"{c['f']} {c['p']}",16) + struct.pack('<HHHH', c['f'], key[2], 0, len(tps)) + bytes([1 if c['p']=='H' else 0]) + bytes(11))
        ch = bytearray(92)
        ch[0] = 0; ch[1] = kind
        ch[2:44] = enc_field(c['ar'] or c['en'], 42)
        struct.pack_into('<HHHH', ch, 44, tpmap[key], (c.get('sid') or len(tvs)+len(radios)+1) & 0xffff, (c.get('tsid') or 1) & 0xffff, (c.get('nid') or 1) & 0xffff)
        ch[52] = 0
        ch[53] = 0 if c.get('free', True) else 0x10
        hd = 'HD' in (c.get('en') or '').upper() or '4K' in (c.get('en') or '').upper()
        struct.pack_into('<H', ch, 54, 1 if hd else 0)
        vp = c.get('vpid') or 0x1FFF
        struct.pack_into('<H', ch, 56, vp & 0x1FFF)
        struct.pack_into('<I', ch, 60, 27 if hd else 2)
        struct.pack_into('<H', ch, 64, (c.get('apid') or 0x1FFF) & 0x1FFF)
        struct.pack_into('<I', ch, 68, 3)
        struct.pack_into('<H', ch, 72, 0x1FFF)
        struct.pack_into('<H', ch, 80, vp & 0x1FFF)
        struct.pack_into('<H', ch, 82, 0x1FFF)
        return ch
    for c in channels:
        if c.get('typ') == 'radio': radios.append(rec(c, 2))
        else: tvs.append(rec(c, 1))
    hdr = b'db15' + struct.pack('<IIIII', 0, len(tps), len(tvs), len(radios), len(sats))
    return hdr + b''.join(sats) + b''.join(tps) + b''.join(bytes(c) for c in tvs) + b''.join(bytes(c) for c in radios)

for slug in SAT:
    d = json.load(open(f'data/sat_{slug}.json'))
    data = gen_bin(slug, d['channels'])
    path = f'dl/sat_pro_{slug}.bin'
    open(path,'wb').write(data)
    print(slug, len(d['channels']), '->', path, len(data))

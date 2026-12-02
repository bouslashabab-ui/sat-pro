import re, json, html as htmllib, sys

POS_FILES = {
    '7W': 'tools/raw/freqs_7W.html', '26E': 'tools/raw/freqs_26E.html', '25.5E': 'tools/raw/freqs_25.5E.html',
    '13E': 'tools/raw/freqs_13E.html', '19.2E': 'tools/raw/freqs_19.2E.html', '42E': 'tools/raw/freqs_42E.html',
    '52.5E': 'tools/raw/freqs_52.5E.html',
}
for pos, path in POS_FILES.items():
    k = open(path, encoding='utf-8', errors='replace').read()
    cur = None
    channels = []
    for mm in re.finditer(r'(<tr data-frequency-id="\d+" class="frequency-row">.*?</tr>)|(<tr data-channel-id="\d+">.*?</tr>)|(<table class="frq kos-stream-summary">.*?</table>)', k, re.S):
        s = mm.group(0)
        if 'frequency-row' in s:
            f = re.search(r'<td class="n?bld">([\d.]+)\s*([HVLR])</td>', s)
            if not f: cur=None; continue
            std = re.search(r'kos-standard-(\w+)">(DVB-S2?X?)<', s)
            mod = re.search(r'</span></td><td>(QPSK|8PSK|16APSK|32APSK)</td>', s)
            srm = re.findall(r'<a class="bld">([^<]*)</a>', s)
            cur = dict(freq=int(float(f.group(1))), pol=f.group(2),
                       std=std.group(2) if std else None,
                       mod=mod.group(1) if mod else None,
                       sr=int(srm[-2]) if len(srm) >= 2 and srm[-2].isdigit() else None,
                       fec=srm[-1] if srm else None, nid=None, tsid=None)
        elif 'kos-stream-summary' in s and cur:
            m = re.search(r'NID (\d+) - TSID (\d+)', s)
            if m: cur['nid'] = int(m.group(1)); cur['tsid'] = int(m.group(2))
        elif 'data-channel-id' in s and cur:
            cid = re.search(r'data-channel-id="(\d+)"', s).group(1)
            nm = re.search(r'<td class="ch">(.*?)</td>', s, re.S)
            name = None
            if nm:
                name = re.sub(r'<[^>]+>', ' ', nm.group(1))
                name = htmllib.unescape(re.sub(r'\s+', ' ', name)).strip()
            sid = re.search(r'<td class="s">(\d+)</td>', s)
            vp = re.search(r'class="w3-hide-small vpid">(?:<span class="[^"]*">)?(\d+)', s)
            ap = re.search(r'<td class="audio ?">(\d+)', s)
            enc = re.search(r'encryption-label">([^<]+)<', s)
            genre = re.search(r'class="w3-hide-small genre">([^<]*)<', s)
            pays = re.search(r'class="w3-hide-small pays">([^<]*)<', s)
            channels.append(dict(cid=int(cid), name=name, freq=cur['freq'], pol=cur['pol'],
                sr=cur['sr'], fec=cur['fec'], std=cur['std'], mod=cur['mod'], nid=cur['nid'], tsid=cur['tsid'],
                sid=int(sid.group(1)) if sid else None,
                vpid=int(vp.group(1)) if vp else None,
                apid=int(ap.group(1)) if ap else None,
                enc=enc.group(1).strip() if enc else None,
                genre=genre.group(1).strip() if genre else None,
                pays=pays.group(1).strip() if pays else None))
    json.dump(channels, open(f'tools/raw/kos_{pos.replace(".","_")}.json','w'), ensure_ascii=False, indent=1)
    free = sum(1 for c in channels if c['enc'] and 'مجانا' in c['enc'])
    print(pos, len(channels), 'free:', free)

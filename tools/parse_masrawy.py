import re, json, html as htmllib
h = open('tools/raw/masrawy.html', encoding='utf-8', errors='replace').read()
rows = re.findall(r'<tr>\s*<td class="num">(\d+)</td>(.*?)</tr>', h, re.S)
mas = []
for num, cell in rows:
    m = re.search(r'<b>(.*?)</b>', cell, re.S)
    ar = htmllib.unescape(re.sub(r'<[^>]+>', '', m.group(1))).strip() if m else None
    m = re.search(r'<td class="en">(.*?)</td>', cell, re.S)
    en = htmllib.unescape(m.group(1)).strip() if m else None
    tds = re.findall(r'<td[^>]*>(.*?)</td>', cell, re.S)
    tds = [re.sub(r'<[^>]+>', '', t).strip() for t in tds]
    cat = tds[2] if len(tds) > 2 else None
    typ = 'radio' if 'راديو' in (tds[3] if len(tds)>3 else '') else 'tv'
    nums = [t for t in tds if re.fullmatch(r'[\dHV]+', t)]
    if len(nums) >= 3 and ar:
        mas.append(dict(ar=ar, en=en, cat=cat, typ=typ, freq=int(nums[-3]), pol=nums[-2], sr=int(nums[-1])))
json.dump(mas, open('tools/raw/masrawy.json','w'), ensure_ascii=False, indent=1)
print('masrawy:', len(mas))

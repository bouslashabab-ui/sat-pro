import urllib.request, os, time
HDR = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
def get(url, path):
    req = urllib.request.Request(url, headers=HDR)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    open(path, 'wb').write(data)
    print(path, len(data))
    time.sleep(2)
os.makedirs('tools/raw', exist_ok=True)
for pos in ['7W','26E','25.5E','13E','19.2E','42E','52.5E']:
    get(f'https://ar.kingofsat.tv/freqs.php?pos={pos}&standard=All&ordre=freq', f'tools/raw/freqs_{pos}.html')
get('https://masrawysat.com/chs/nilesat.php', 'tools/raw/masrawy.html')

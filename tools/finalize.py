#!/usr/bin/env python3
"""Post-build: Arabic names for non-Nilesat sats, free-flag safety, sdx flags, daily change log."""
import json, os, re, sys, glob, datetime
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=os.path.join(ROOT,'data'); PREV=sys.argv[1] if len(sys.argv)>1 else None
def key(c): return f"{c.get('sid')}|{c['en']}"
def norm(n):
    n=n.lower(); hd=bool(re.search(r'\b(hd|uhd)\b',n)); n=re.sub(r'\b(hd|uhd|sd)\b','',n); n=re.sub(r'\s+',' ',n).strip(); return n,hd
names=json.load(open(os.path.join(ROOT,'tools','names_ar.json'),encoding='utf-8'))
def fix(slug):
    f=os.path.join(P,f'sat_{slug}.json'); d=json.load(open(f,encoding='utf-8'))
    for c in d['channels']:
        # safety: pay-TV brands are never shown as free even if the index flags a stray unencrypted service
        if re.search(r'bein|\bosn\b|box office|showtime|shahid vip',c['en'] or '',re.I): c['free']=False
        if slug!='7w':
            n,hd=norm(c['en'] or '')
            v=names.get(n)
            if v:
                c['ar']=v[0]+(' HD' if hd else ''); c['cat']=v[1]
    json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    return d
idx=json.load(open(os.path.join(P,'index.json'),encoding='utf-8'))
today=datetime.date.today().isoformat(); changes={}
for s in idx['sats']:
    d=fix(s['slug'])
    s['sdx']=os.path.exists(os.path.join(ROOT,'dl',f"sat_pro_{s['slug']}.sdx"))
    if PREV and os.path.exists(f"{PREV}/sat_{s['slug']}.json"):
        old=json.load(open(f"{PREV}/sat_{s['slug']}.json",encoding='utf-8'))['channels']
        o={key(c):c for c in old if c.get('free')}; n={key(c):c for c in d['channels'] if c.get('free')}
        add=[n[k]['ar'] for k in n if k not in o]; rem=[o[k]['ar'] for k in o if k not in n]
        mov=[n[k]['ar'] for k in n if k in o and (o[k]['f'],o[k]['p'])!=(n[k]['f'],n[k]['p'])]
        # a channel that moved shows as moved, not as removed + added
        if add or rem or mov: changes[s['slug']]=dict(added=add[:40],removed=rem[:40],moved=mov[:40],n_added=len(add),n_removed=len(rem),n_moved=len(mov))
json.dump(idx,open(os.path.join(P,'index.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
cf=os.path.join(P,'changes.json')
log=json.load(open(cf,encoding='utf-8')) if os.path.exists(cf) else {'days':[]}
log['days']=[x for x in log['days'] if x['date']!=today]
if PREV: log['days'].insert(0,dict(date=today,sats=changes))
log['days']=log['days'][:30]
json.dump(log,open(cf,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('finalized; changes:',{k:(v['n_added'],v['n_removed'],v['n_moved']) for k,v in changes.items()})

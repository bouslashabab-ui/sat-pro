#!/usr/bin/env python3
"""Generate CDX-family .sdx (MStar-style full database) per satellite. FTA only.
Layout verified against a real sample .sdx (field order, packed uiStatus, ServiceID, name byte length)."""
import json, re, sys, os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER=['قرآن ودين','أطفال','محليات وتوك شو','مسلسلات','دراما وأفلام عربي','أفلام عربي','أفلام أجنبي','أفلام','رياضة','أخبار','أغاني وموسيقى','قنوات عربية وعالمية']
SKIP={'محجوزة','تجريبية'}
ANG={'7w':(70,1,'Nilesat 7W'),'26e':(260,0,'Badr 26E'),'25_5e':(255,0,'Eshail 25.5E'),'13e':(130,0,'Hot Bird 13E'),'19_2e':(192,0,'Astra 19.2E'),'42e':(420,0,'Turksat 42E'),'52_5e':(525,0,'Yahsat 52.5E')}
def j(o): return json.dumps(o,ensure_ascii=False,separators=(',',':')).replace('\u007f','\\u007f')
def s32(x):
    x&=0xffffffff
    return x-(1<<32) if x>=1<<31 else x
def rank(c):
    cat=c['cat']
    return ORDER.index(cat) if cat in ORDER else len(ORDER)+1
def trunc(name,n=27):
    b=name.encode('utf-8')
    if len(b)<=n: return name
    return b[:n].decode('utf-8','ignore')
def build(slug,tpl):
    d=json.load(open(f'{ROOT}/data/sat_{slug}.json',encoding='utf-8'))
    chs=[c for c in d['channels'] if c.get('free') and c['cat'] not in SKIP and c.get('f') and c.get('sr') and c.get('p') in('H','V') and c.get('sid')]
    chs=sorted(chs,key=lambda c:(rank(c),))  # stable: keeps source order within category
    tps={};tplist=[]
    for c in chs:
        k=(c['f'],c['p'],c['sr'])
        if k not in tps: tps[k]=len(tplist);tplist.append(k)
    ang,dire,sname=ANG[slug]
    sat={"SatName":sname,"LowLnbFreq":9750,"HighLnbFreq":10600,"SatAngle":ang,"iSatMotoPosition":64,"TunerMask":0,"UnicableFreq":1210,"DLNBMask":0,"DLNBUserBand":0,"DLNBType":0,"UnicableCH":0,
      "uiSet":{"uiBit":{"22Hz":2,"V12":0,"DiSEqC":0,"DiSEqC11":0,"IsUnicable":1,"UnicableType":0,"FTAOnly":0,"Motor":0,"SatDir":dire,"LNBPower":0,"SelectedTP":0,"NetWorkSearch":0,"Hide":0},
               "uiStatus":s32(1|2<<1|dire<<18)},"sSaveCurSatPlayTVIndex":0,"sSaveCurSatPlayRadioIndex":0}
    out=[{"satellite_object_0":sat}]
    for i,(f,p,sr) in enumerate(tplist):
        out.append({f"transponder_object_{i}":{"usStartCode":43690,"usNetworkLen":0,"Freq":f,"SR":sr,"stFlag":{"POL":0 if p=='H' else 1,"FEC":0,"IQ":0,"SatIndex":0,"NetNameNo":0,"TPIndex":i}}})
    tv=[c for c in chs if c['typ']=='tv'];rad=[c for c in chs if c['typ']!='tv']
    def prog(c,radio):
        hi=tps[(c['f'],c['p'],c['sr'])];lo=c['sid']
        name=trunc(c['ar'] or c['en'])
        hd=bool(re.search(r'\bHD\b|UHD|4K',c['en'] or '',re.I))
        codec=2 if hd else 1
        bits={"Lock":0,"TV":1 if radio else 0,"Skip":0,"CA":0,"VideoCodec":codec,"HD":2 if hd else 0,"Hide":0,"NetNameSelected":0}
        st=s32(bits['TV']<<1|codec<<19|bits['HD']<<22)
        apid=c.get('apid') or 0
        aud=[{"PID":apid,"Mode":0,"Lang":18,"Codec":1}] if apid else []
        vp=8191 if radio else (c.get('vpid') or 8191)
        return {"uiStartCode":21845,"ucNameLen":len(name.encode()),"ucAudioPID":len(aud),"ucSubPID":0,"VideoPID":vp,"PCRPID":vp if not radio else 8191,"PMTPID":0,"TTXPID":8191,
          "stProgNo":{"ServiceID":"%04d%05d%05d"%(0,hi,lo),"unShort":{"sLo16":lo,"sHi16":hi}},"uiSet":{"uiBit":bits,"uiStatus":st},"TSID":0,"ONID":0,"SDTServiceType":0,"t2mi_pg":0,"t2mi_plp_id":0,"t2mi_payload_pid":0,"FavBit":0,
          "ServiceName":name,"AudioSelected":0,"AudioArray":aud,"SubtSelected":0,"SubtArray":[]}
    parts=[]
    parts+= [j(o) for o in out]
    parts.append(''.join(','+j({f"program_tv_object_{i}":prog(c,False)}) for i,c in enumerate(tv)))
    parts.append(''.join(j({f"program_radio_object_{i}":prog(c,True)}) for i,c in enumerate(rad)))
    # tail objects copied from template
    tail=[]
    tail.append(j({"box_object":tpl['box_object']}))
    first=tv[0] if tv else None
    w=tpl['watching_prog_object']
    if first:
        hi=tps[(first['f'],first['p'],first['sr'])];lo=first['sid']
        w=json.loads(json.dumps(w));w['stProgNo']={"uiWord32":hi<<16|lo,"unShort":{"sLo16":lo,"sHi16":hi}}
    tail.append(j({"watching_prog_object":w}))
    for i in range(26): tail.append(j({f"fav_list_object_{i}":tpl['fav_list_object']}))
    tail.append(j({"fav_list_info_in_box_object":tpl['fav_list_info_in_box_object']}))
    hdr=dict(tpl['database_header_object']);hdr.update(sSatellite=1,sTransponder=len(tplist),sTVNumber=len(tv),sRadioNumber=len(rad))
    glob=j({"global_variable_object":tpl['global_variable_object']})
    body=''.join(parts[:len(out)])+parts[-2]+parts[-1]+''.join(tail)
    n=0
    for _ in range(6):
        hdr['uiOriginalSize']=hdr['uiFileLength']=n
        full=body+j({"database_header_object":hdr})+glob
        if len(full)==n:break
        n=len(full)
    return full,len(tv),len(rad),len(tplist)
def load_tpl():
    s=open(f'{ROOT}/tools/sdx_template.json',encoding='utf-8').read();return json.loads(s)
if __name__=='__main__':
    tpl=load_tpl()
    for slug in ANG:
        full,a,b,t=build(slug,tpl)
        open(f'{ROOT}/dl/sat_pro_{slug}.sdx','w',encoding='utf-8',newline='').write(full)
        print(slug,a,b,t,len(full))

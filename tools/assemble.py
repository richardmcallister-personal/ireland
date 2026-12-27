"""gathered.json + anchors.json -> site/data/events.json, people.json. Prints a check report."""
import json, re, sys
G=json.load(open('tools/data/gathered.json'))
P=json.load(open('tools/data/pages.json'))['pages']
anch=json.load(open('tools/data/anchors.json'))
info,ent,ext,links,canon=G['info'],G['ent'],G['ext'],G['links'],G['canon']
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
def wdate(v):
    t,prec=v; m=re.match(r'\+(\d{4})-(\d\d)-(\d\d)',t)
    if not m or prec<9: return None
    y,mo,d=m.groups()
    return y if prec==9 else y+'-'+mo if prec==10 else y+'-'+mo+'-'+d
MON=['January','February','March','April','May','June','July','August','September','October','November','December']
MR='('+'|'.join(MON)+')'
def tdate(s):
    best=None
    for m in re.finditer(r'(\d{1,2})(?:\s*[–-]\s*\d{1,2})?(?:st|nd|rd|th)?\s+'+MR+r'(?:\s*[–-]\s*\d{1,2}\s+'+MR+r')?,?\s+(19\d\d)',s):
        best=(m.start(),'%s-%02d-%02d'%(m.group(4),MON.index(m.group(2))+1,int(m.group(1)))); break
    for m in re.finditer(MR+r'\s+(\d{1,2})(?:\s*[–-]\s*\d{1,2})?,\s+(19\d\d)',s):
        c=(m.start(),'%s-%02d-%02d'%(m.group(3),MON.index(m.group(1))+1,int(m.group(2))))
        if not best or c[0]<best[0]: best=c
        break
    if not best:
        m=re.search(MR+r'\s+(19\d\d)',s)
        if m: best=(m.start(),'%s-%02d'%(m.group(2),MON.index(m.group(1))+1))
    return best[1] if best else None
def inr(d): return d and '1912'<=d[:4]<='1923'
ROLE=[('Signatories of the Proclamation','Proclamation signatory'),('Executed participants in the Easter Rising','Executed 1916'),('Easter Rising','Easter Rising'),
 ('Anti-Treaty','Civil War: anti-Treaty'),('Pro-Treaty','Civil War: pro-Treaty'),('National Army','Civil War: pro-Treaty'),('Irish Civil War','Civil War'),
 ('1st Dáil','First Dáil'),('2nd Dáil','Second Dáil'),('3rd Dáil','Third Dáil'),('4th Dáil','Fourth Dáil'),
 ('Cumann na mBan','Cumann na mBan'),('Irish Citizen Army','Irish Citizen Army'),('Irish Republican Brotherhood','IRB'),('Ulster Volunteer','Ulster Volunteers'),('Irish Volunteers','Irish Volunteers'),
 ('British military personnel','Crown forces'),('British Army','Crown forces'),('Royal Irish Constabulary','Crown forces'),('Black and Tans','Crown forces'),('Auxiliary Division','Crown forces'),
 ('Irish Republican Army (1919','IRA 1919–1922'),('War of Independence','War of Independence'),('World War I','Great War'),('Fusiliers','Great War'),('Rangers','Great War'),('Royal Irish Regiment','Great War'),
 ('Home rule','Home Rule'),('Irish Parliamentary Party','Home Rule'),('suffrag','Suffrage'),('lock-out','Lockout'),('Transport and General','Labour'),('Troubles in Ulster','Ulster 1920–1922'),('Northern Ireland','Northern Ireland')]
def roles(t):
    out=[]
    for c in cats.get(t,[]):
        for k,r in ROLE:
            if k in c:
                if r not in out: out.append(r)
                break
    return out
import os
DIB=json.load(open('tools/data/dib.json')) if os.path.exists('tools/data/dib.json') else {}
CO=json.load(open('tools/data/coords.json')) if os.path.exists('tools/data/coords.json') else {}
YR=json.load(open('tools/data/years.json')) if os.path.exists('tools/data/years.json') else {}
people={}; title2pid={}
for t in G['people']:
    o=info[t]; e=ent.get(o['q'],{})
    b=wdate(e['P569'][0]) if e.get('P569') else None
    d=wdate(e['P570'][0]) if e.get('P570') else None
    if not b or b[:4]>'1908' or b[:4]<'1820': continue
    if d and d[:4]<'1912': continue
    r=roles(t)
    if not r: continue
    p={'id':o['q'],'n':re.sub(r'\s*\([^)]*\)$','',t),'w':t,'b':b}
    if d: p['dd']=d
    if o.get('desc'):
        ds_=re.sub(r'\s*\(\d{4}\s*[–-]\s*\d{0,4}\)\s*$','',o['desc'])
        if ds_: p['desc']=ds_[0].upper()+ds_[1:]
    if e.get('P6829'):
        p['dibid']=e['P6829'][0]
        u=DIB.get(p['dibid'])
        if u: p['dib']=u.split('/biography/')[1]
    if e.get('P18'): p['img']=e['P18'][0]
    p['r']=r; people[o['q']]=p; title2pid[t]=o['q']
    if o.get('from'): title2pid[o['from']]=o['q']
EVW=r'ambush|battle|attack|massacre|killing|shooting|raid|strike|election|burning|mutiny|riot|incident|assassination|execution|siege|pogrom|gun-running|escape|lock-out|boycott|sinking|treaty|truce|operation|reprisal|sack of|hunger strike|bombing|rising|rebellion|convention|conference|ceasefire|soviet|murders|disaster|explosion|fire|funeral|crisis|offensive|landing|fighting|act 19|bill|agreement|conflict|kidnapping|pact|declaration|message to|proclamation|expulsion|mass shooting|covenant|plot|arms|capture|occupation|evacuation|speech|constitution'
SKIP=r'manifesto|season|championship|\bfinal\b|football|hurling|\bcup\b|rugby|GAA|film|novel|\bsong\b|\bplay\b|album|television|documentary|memorial|monument|museum|statue|medal|\bbook\b|painting|centenary|commemorat|^\d{4} in |ship$|class |regiment|battalion|brigade|division|company|newspaper|magazine|anthem|flag'
STRICT=r'ambush|killing|murders|mutiny|strike|rescue|offensive|incident|elections?$|massacre|raid|attack|battle|burning|shooting|riot'
def kind(s):
    s=s.lower()
    if re.search(r'election',s): return 'election'
    if re.search(r'lock-out|strike(?! force)|soviet|union',s) and 'hunger' not in s: return 'labour'
    if re.search(r'sinking|torpedo|lusitania|rms leinster|somme|gallipoli|world war|u-boat',s): return 'war'
    if re.search(r'bloody sunday|ambush|battle|attack|massacre|killing|shooting|raid|burning|mutiny|assassination|execution|siege|operation|reprisal|sack|bombing|gun-running|rising|murder|offensive|fighting|pogrom|riot|capture|kidnap',s): return 'military'
    if re.search(r'act |act$|bill|treaty|convention|conference|dáil|government|ministry|cabinet|declaration|constitution|pact|truce|agreement|covenant|crisis|proclamation|plot|oath|parliament',s): return 'politics'
    return 'society'
events=[]; report=[]
for t in G['others']:
    o=info[t]; e=ent.get(o.get('q') or '',{}); x=ext.get(t,''); desc=o.get('desc','')
    blob=t+' '+desc
    if re.search(SKIP,blob,re.I): continue
    d=end=None; ds=None
    for pid in ('P585','P580'):
        if e.get(pid):
            d=wdate(e[pid][0]); ds='wd'
            if d: break
    if e.get('P582'): end=wdate(e['P582'][0])
    if not d or len(d)<10:
        if re.search(EVW,blob,re.I):
            td=tdate(x)
            if td and (not d or td[:len(d)]==d): d=td; ds='text' if ds!='wd' or len(td)>4 else ds
            elif td and d and inr(td) and not inr(d): pass
    if not inr(d): continue
    if len(d)==4: continue                      # year-only dates are too vague for a timeline row
    if len(d)==10 and not ('01'<=d[8:]<='31'): continue
    if ds=='text' and not re.search(STRICT,blob,re.I): continue
    if end and len(end)>=7 and len(d)>=7 and (int(end[:4])*12+int(end[5:7]))-(int(d[:4])*12+int(d[5:7]))>2: continue   # whole periods live in chapters.json
    ev={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'d':d,'t':t,'w':t,'k':kind(blob),'ds':ds}
    if o.get('q'): ev['q']=o['q']
    if end and end!=d and inr(end): ev['end']=end
    if desc: ev['desc']=desc[0].upper()+desc[1:]
    if 'lat' in o: ev['lat']=round(o['lat'],4); ev['lon']=round(o['lon'],4)
    elif e.get('P625'): ev['lat']=round(e['P625'][0][0],4); ev['lon']=round(e['P625'][0][1],4)
    elif CO.get(t): ev['lat']=round(CO[t][0],4); ev['lon']=round(CO[t][1],4)
    ps=[]
    for l in links.get(t,[]):
        pid=title2pid.get(l)
        if pid and pid not in ps: ps.append(pid)
    if ps: ev['p']=ps[:60]
    events.append(ev)
byw={}
for ev in events: byw.setdefault(ev['w'],ev)
for i,a in enumerate(anch):
    w=canon.get(a['w'],a['w']); auto=byw.get(w)
    c=CO.get(a.get('pl') or '')
    if a.get('pl') and not c: report.append('no coords for '+a['pl'])
    if a['w'] not in canon and a['w'] not in CO: report.append('anchor article not found: '+a['w'])
    if auto and auto['d'][:7]==a['d'][:7] and not auto.get('a'):
        if auto['d']!=a['d'] and len(auto['d'])==10: report.append('date differs: %s anchor %s vs %s %s'%(a['w'],a['d'],auto['ds'],auto['d']))
        auto.update(t=a['t'],d=a['d'],k=a['k'],a=1,ds='hand'); auto.pop('desc',None)
        if c and 'lat' not in auto: auto.update(lat=round(c[0],4),lon=round(c[1],4),pl=a['pl'])
        continue
    ev={'id':'a%s-%d'%(a['d'].replace('-',''),i),'d':a['d'],'t':a['t'],'w':w,'k':a['k'],'a':1,'ds':'hand'}
    q=info.get(w,{}).get('q')
    if q: ev['q']=q
    if w in title2pid: ev['p']=[title2pid[w]]
    if c: ev.update(lat=round(c[0],4),lon=round(c[1],4),pl=a['pl'])
    events.append(ev)

# ---- entries from Wikipedia's "<year> in Ireland" pages ----
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r'<ref[^>]*/>','',s); s=re.sub(r'<ref[^>]*>.*?</ref>','',s,flags=re.S)
    s=re.sub(r'\{\{(HMS|RMS|SS|HMT|MV|HMY|USS|SMS)\|([^|}]*)[^}]*\}\}',r'\1 \2',s)
    s=re.sub(r'\{\{(?:lang|langx)\|[a-z-]+\|([^|}]*)[^}]*\}\}',r'\1',s)
    for _ in range(3): s=re.sub(r'\{\{[^{}]*\}\}','',s)
    lk=[]
    def L(m):
        a=m.group(1).split('#')[0].strip(); b=m.group(2) or m.group(1)
        if a and not re.match(r'(File|Image|Category):',a): lk.append(a[0].upper()+a[1:])
        return b
    s=re.sub(r'\[\[([^\]|]*)(?:\|([^\]]*))?\]\]',L,s)
    s=re.sub(r"'{2,}",'',s); s=re.sub(r'<[^>]+>','',s); s=re.sub(r'\[https?://\S+\s*([^\]]*)\]',r'\1',s)
    return re.sub(r'\s+',' ',s).strip(), lk
yev=[]; ylinks=set(json.load(open('tools/data/yearlinks.json')) if os.path.exists('tools/data/yearlinks.json') else []); have={(e['d'],e['w']) for e in events}; adates={a['d'] for a in anch}
for yt,txt in YR.items():
    y=yt[:4]; m=re.search(r'==\s*Events\s*==(.*?)(?=\n==[^=])',txt,re.S)
    if not m: report.append('no Events section: '+yt); continue
    cur=None; n=0
    for line in m.group(1).split('\n'):
        mm=re.match(r'^(\*+)\s*(.*)$',line)
        if not mm: continue
        depth=len(mm.group(1)); body=mm.group(2)
        d=None
        dm=re.match(r"^\[*(\d{1,2})(?:\s*[–-]\s*\d{1,2})?\s+"+MR+r"\]*(?:\s*[–-]\s*\[*\d{1,2}\s+"+MR+r"\]*)?\s*(?:[–—:-]|&ndash;)\s*(.*)$",body) if depth==1 else None
        if dm: d='%s-%02d-%02d'%(y,MON.index(dm.group(2))+1,int(dm.group(1))); body=dm.group(4); cur=d
        elif depth==1:
            dm=re.match(r"^\[*"+MR+r"\]*\s*(?:[–—:-]|&ndash;)\s*(.*)$",body)
            if dm: d='%s-%02d'%(y,MON.index(dm.group(1))+1); body=dm.group(2); cur=d
            else: cur=None; continue
        else: d=cur
        if not d: continue
        t,lk=clean(body)
        if len(t)<25: continue
        if re.search(SKIP.replace(r'|^\d{4} in ','').replace('|ship$','').replace('|class ','').replace('|regiment|battalion|brigade|division|company',''),t,re.I) and not re.search(EVW,t,re.I): continue
        if d in adates: continue
        lk=[canon.get(x,x) for x in lk]; ylinks.update(lk); t=t[0].upper()+t[1:]
        if any((d,x) in have for x in lk): continue
        if len(t)>320: t=t[:t.rfind(' ',0,315)].rstrip(',;:')+'…'
        ev={'id':'y%s-%d'%(d.replace('-',''),n),'d':d,'t':t,'k':kind(t),'ds':'year','src':yt}; n+=1
        w=[x for x in lk if x in info and not info[x].get('dis') and x not in title2pid and not re.match(r'^(\d|January|February|March|April|May|June|July|August|September|October|November|December)',x)]
        allw=[x for x in lk if not re.match(r'^(\d{1,2} )?(January|February|March|April|May|June|July|August|September|October|November|December)',x)]
        if w: ev['w']=w[0]
        elif allw and allw[0] not in title2pid: ev['w']=allw[0]
        if ev.get('w') and info.get(ev['w'],{}).get('q'): ev['q']=info[ev['w']]['q']
        for x in lk:
            o=info.get(x,{}); c=[o['lat'],o['lon']] if 'lat' in o else CO.get(x)
            if c and 51.3<=c[0]<=55.5 and -10.7<=c[1]<=-5.3:
                ev['lat']=round(c[0],4); ev['lon']=round(c[1],4); ev['pl']=x; break
        ps=[]
        for x in lk:
            pid=title2pid.get(x)
            if pid and pid not in ps: ps.append(pid)
        if ps:
            ev['p']=ps
            if not ev.get('w'): ev['w']=people[ps[0]]['w']
        yev.append(ev)
events+=yev
json.dump(sorted(ylinks),open('tools/data/yearlinks.json','w'))
events.sort(key=lambda e:(e['d']+'-00-00')[:10])
cnt={}
for ev in events:
    for p in ev.get('p',[]): cnt[p]=cnt.get(p,0)+1
pl=sorted(people.values(), key=lambda p:(-cnt.get(p['id'],0), p['n']))
for e in events: e['t'] = __import__('html').unescape(e['t'])
json.dump(events, open('site/data/events.json','w'), ensure_ascii=False, separators=(',',':'))
json.dump(pl, open('site/data/people.json','w'), ensure_ascii=False, separators=(',',':'))
from collections import Counter
print('events',len(events),'anchors',sum(1 for e in events if e.get('a')),'mapped',sum(1 for e in events if 'lat' in e),'date source',Counter(e['ds'] for e in events))
print('by year',sorted(Counter(e['d'][:4] for e in events).items()))
print('people',len(pl),'dib',sum(1 for p in pl if 'dib' in p),'img',sum(1 for p in pl if 'img' in p))
print('\n'.join(report))

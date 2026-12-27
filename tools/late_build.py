"""Ascendancy and Union (1691–1845) and Famine to Home Rule (1845–1912): tools/data/<era>/* -> site/data/<era>/{events,people,sites}.json.
Usage: python3 tools/late_build.py ascendancy|famine. Hand lists are in tools/late_cfg.py."""
import json, re, os, sys
sys.path.insert(0,'tools')
ERA=sys.argv[1]
import late_cfg
G=late_cfg.CFG[ERA]
D='tools/data/%s/'%ERA
I=json.load(open(D+'info.json')); info=I['p']; red=I['r']
P=json.load(open(D+'pages.json'))['pages']; ent=json.load(open(D+'ent.json')); CEN=json.load(open(D+'centuries.json'))
canon={t:t for t in info}; canon.update({a:b for a,b in red.items() if b in info})
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
PER=G['PER']; LO,HI=G['EV']
def _hi(p): v=p.split('–')[1]; return 2100 if v=='today' else int(v)
def cen_of_year(y):
    st=[int(p.split('–')[0]) for p in PER]+[_hi(PER[-1])+1]
    for i,p in enumerate(PER):
        if st[i]<=y<st[i+1]: return p
    return None
ORD={}
PER_LO=int(PER[0].split('–')[0]); PER_HI=_hi(PER[-1])
def wd(v):
    t,prec=v; m=re.match(r'([+-])(\d{4})',t)
    if not m or m.group(1)=='-': return None,prec
    return int(m.group(2)),prec
DIB=json.load(open(D+'dib.json')) if os.path.exists(D+'dib.json') else {}
ROLE=G['ROLE']
people={}; t2p={}
for t,o in info.items():
    e=ent.get(o.get('q') or '',{})
    if 'Q5' not in e.get('P31',[]): continue
    if G.get('THIN') and cats.get(t) and all(c in G['THIN'] for c in cats[t]) and t not in G['TOP']: continue
    if re.search(r'^(King|Queen|Monarch) of |British monarch|King of Great Britain|Queen of Great Britain|Prince of Wales',o.get('desc') or ''): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''
    b=bp=d=dp=None
    if e.get('P569'): b,bp=wd(e['P569'][0])
    if e.get('P570'): d,dp=wd(e['P570'][0])
    if (d and (d<G['D'][0] or d>G['D'][1])) or (b and (b>G['B'][1] or b<G['B'][0])): continue
    cen=None
    if d and dp>=8:
        y=d-5
        if G.get('PEAK') and b and bp>=8: y=min(y,b+G['PEAK'])
        cen=cen_of_year(min(max(y,PER_LO),PER_HI))
    elif b and bp>=8: cen=cen_of_year(min(max(b+30,PER_LO),PER_HI))
    if not cen:
        for c in cats.get(t,[]):
            m=re.match(r'(\d+)th-century',c)
            if m and int(m.group(1)) in ORD and not (b or d): cen=ORD[int(m.group(1))]; break
    if not cen:
        re.search(r'\b(?:died|d\.|fl\.)\s*(?:c\.|circa|about|around)?\s*(\d{3,4})\b',desc+' '+x[:300])
        if m:
            v=int(m.group(1)); cen=cen_of_year(v) if LO<=v<=HI else None
    if not cen: continue
    if d and dp>=9 and d<PER_LO: continue
    if not cen: continue
    if d and dp>=9 and b and bp>=9: life='%d–%d'%(b,d)
    elif d and dp>=9: life='d. %d'%d
    elif b and bp>=9: life='b. %d'%b
    else: life=''
    r=[]; blob=' '.join(cats.get(t,[]))+' '+desc
    for k,name in ROLE:
        if re.search(k,blob,re.I) and name not in r: r.append(name)
    p={'id':o['q'],'n':re.sub(r'\s*\([^)]*\)$','',t),'w':t,'c':cen,'life':life}
    if desc: p['desc']=re.sub(r'\s*\([^)]*\d[^)]*\)?\s*$','',desc) or desc; p['desc']=p['desc'][0].upper()+p['desc'][1:]
    if r: p['r']=r
    if e.get('P6829'):
        p['dibid']=e['P6829'][0]; u=DIB.get(p['dibid'])
        if u: p['dib']=u.split('/biography/')[1]
    if o.get('img') and not re.search(r'(?i)\.svg$|map|flag|coat of arms|arms of',o['img']): p['img']=o['img']
    people[o['q']]=p; t2p[t]=o['q']
for a,b in red.items():
    if b in t2p: t2p[a]=t2p[b]
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r'<ref[^>]*/>','',s); s=re.sub(r'<ref[^>]*>.*?</ref>','',s,flags=re.S)
    s=re.sub(r'\{\{(?:lang|langx)\|[a-z-]+\|([^|}]*)[^}]*\}\}',r'\1',s)
    s=re.sub(r'\{\{circa\|?([^}]*)\}\}',r'c. \1',s)
    if G.get('SUBHEADS'):
        s=re.sub(r'<ref[^>]*>.*$','',s); s=re.sub(r'\{\{(?:cite|Cite|citation)[^}]*\}\}?','',s); s=re.sub(r'\{\{[^{}]*\}\}','',s); s=s.split('{{')[0]
    for _ in range(3): s=re.sub(r'\{\{[^{}]*\}\}','',s)
    lk=[]
    def L(m):
        a=m.group(1).split('#')[0].strip(); b=m.group(2) or m.group(1)
        if a and not re.match(r'(File|Image|Category):',a): lk.append(a[0].upper()+a[1:])
        return b
    s=re.sub(r'\[\[([^\]|]*)(?:\|([^\]]*))?\]\]',L,s)
    s=re.sub(r"'{2,}",'',s); s=re.sub(r'<[^>]+>','',s); s=re.sub(r'\[https?://\S+\s*([^\]]*)\]',r'\1',s); s=s.replace('&mdash;','—').replace('&ndash;','–').replace('&nbsp;',' ')
    return re.sub(r'\s+',' ',s).strip(), lk
MON='January|February|March|April|May|June|July|August|September|October|November|December'
events=[]; seen=set(); seen40=set()
for page in sorted(CEN):
    ym=re.match(r'^(\d{4}) in (?:Ireland|Northern Ireland)$',page); NI=page.endswith('Northern Ireland')
    y=int(ym.group(1)) if ym else None; yl=None; n=0; inev=not ym; pend=''
    for line in CEN[page].split('\n'):
        if ym:
            h=re.match(r'^(==+)\s*([^=]+?)\s*==+',line)
            if h:
                if len(h.group(1))==2 or not G.get('SUBHEADS'): inev=h.group(2).strip().lower()=='events'
                pend=''; continue
        else:
            m=re.match(r'^;\s*(?:c\.\s*)?(\d{3,4})(.*)$',line.strip())
            if m: y=int(m.group(1)); yl=re.sub(r"'{2,}|\[|\]",'',line.strip()[1:]).strip(); n=0; continue
            if re.match(r'^==\s*(See also|References|Notes|Further reading|External links)',line): y=None
        m=re.match(r'^(\*+)\s*(.*)$',line)
        if not m or not inev or y is None or y<LO or y>HI: continue
        t,lk=clean(m.group(2))
        if G.get('SUBHEADS'):
            if len(m.group(1))==1: pend=''
            if re.match(r'^(\d{1,2}\s+(?:'+MON+r')|(?:'+MON+r')\s+\d{1,2})$',t): pend=t; continue
        dm=re.match(r'^(\d{1,2}\s+(?:'+MON+r')|(?:'+MON+r')\s+\d{1,2})\s*[-–—:,]\s*(.*)$',t); d=''
        if dm: d=dm.group(1); t=dm.group(2)
        elif G.get('SUBHEADS') and len(m.group(1))>1 and pend: d=pend
        if len(t)<12: continue
        t=t[0].upper()+t[1:]
        if len(t)>300:
            cut=t.rfind('. ',0,300); t=t[:cut+1] if cut>80 else t[:t.rfind(' ',0,295)]+'…'
        if (y,t[:60]) in seen: continue
        seen.add((y,t[:60]))
        if NI and (y,t[:40].lower()) in seen40: continue
        seen40.add((y,t[:40].lower()))
        ev={'id':'e%d-%d-%d'%(y,n,len(events)),'y':y,'t':t,'c':cen_of_year(y)}; n+=1
        if yl and yl!=str(y) and not ym: ev['yl']=yl
        if d: ev['d']=d
        if G.get('REGIONS'): ev['rg']='ni' if NI else 'ie'
        if G.get('REGIONS'): ev['src']=page
        ps=[]
        for l in lk:
            pid=t2p.get(l) or t2p.get(canon.get(l,l))
            if pid and pid not in ps: ps.append(pid)
        if ps: ev['p']=ps
        if G.get('CAP'): ev['_lk']=[canon.get(l,l) for l in lk]
        events.append(ev)
if G.get('CAP'):
    # recent year pages run to hundreds of entries; keep those that link to the era's people or records first, then by page order
    known=set(t2p)|set(canon.get(x,x) for x in G['TYPES'].get('__all__',[]))
    kt=set().union(*G['TYPES'].values()); kt|={red[x] for x in kt if x in red}
    grp={}
    for i,ev in enumerate(events): grp.setdefault((ev['y'],ev.get('rg')),[]).append((i,ev))
    keep=set()
    for k,lst in grp.items():
        if len(lst)<=G['CAP']: keep|={i for i,_ in lst}; continue
        pr=G.get('PRIO')
        sc=sorted(lst,key=lambda x:(-(len(x[1].get('p',[]))*2+sum(1 for l in x[1].get('_lk',[]) if l in kt)+(100 if pr and re.search(pr,x[1]['t']) else 0)),x[0]))
        keep|={i for i,_ in sc[:G['CAP']]}
    events=[ev for i,ev in enumerate(events) if i in keep]
for ev in events: ev.pop('_lk',None)
events.sort(key=lambda e:e['y'])
cnt={}
for e in events:
    for p in e.get('p',[]): cnt[p]=cnt.get(p,0)+1
TOP=G['TOP']
rank={t2p[t]:i for i,t in enumerate(TOP) if t in t2p}
PL=sorted(people.values(), key=lambda p:(rank.get(p['id'],99),-cnt.get(p['id'],0),p['n']))
TYPES=G['TYPES']; CFORCE=G['CFORCE']; DROPS=G['DROPS']; CATTYPE=G['CATTYPE']
# hand lists name articles as typed; follow Wikipedia redirects to the canonical title
TYPES={k:set(v)|{red[x] for x in v if x in red} for k,v in TYPES.items()}
CFORCE=dict(CFORCE); CFORCE.update({red[x]:y for x,y in G['CFORCE'].items() if x in red})
DROPS=set(DROPS)|{red[x] for x in DROPS if x in red}
TOP=G['TOP']
def year(t,o,e):
    if t in CFORCE: return CFORCE[t]
    for pid in ('P585','P571','P580'):
        if e.get(pid):
            y,pr=wd(e[pid][0])
            if y and pr>=9: return y
    s=(o.get('desc') or '')+' '+(o.get('x') or '')
    m=re.search(r'\((\d{4})\)$',t) or re.search(r'\b(?:founded|established|built|fought|took place|signed|passed|dating|dates?|written|made|created|compiled|erected|constructed|completed|begun|opened|launched|published|enacted|in)\b[^.]{0,60}?\b(1[6-9]\d\d)\b',s)
    if m: return int(m.group(1))
    return None
HAND=set(json.load(open(D+'extra_titles.json')))
sites=[]; dropped=[]
for t,o in info.items():
    if o.get('dis') or t in DROPS: continue
    e=ent.get(o.get('q') or '',{})
    if 'Q5' in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''; head=t+' '+desc; cs=cats.get(t,[])
    hand=t in HAND or red.get(t) in HAND or any(red.get(h)==t for h in HAND)
    lat,lon=o.get('lat'),o.get('lon'); inirl=lat is not None and 51.3<=lat<=55.5 and -10.7<=lon<=-5.3
    irish=inirl or bool(re.search(r'Ireland|Irish|County [A-Z]|Ulster|Munster|Leinster|Connacht',head))
    y=year(t,o,e)
    if y and not (G['SITE'][0]<=y<=G['SITE'][1]): y=None if not hand else y
    cen=cen_of_year(min(max(y,PER_LO),PER_HI)) if y else None; ty=None
    for name,ts in TYPES.items():
        if t in ts: ty=name; break
    if ty is None:
        if re.match(r'^(First |Second )?(Battle|Siege|Sack|Massacre|Burning) of |massacre$',t) or any(c.startswith('Battles') for c in cs):
            if (irish or hand) and cen: ty='battle'
            else: dropped.append(t); continue
        else:
            for c,name in CATTYPE.items():
                if c in cs and inirl and cen: ty=name; break
            if ty is None: continue
    if hand and not cen: dropped.append('nodate:'+t)
    if not (irish or hand or any(c in('Battles involving Ireland','Sieges involving Ireland') for c in cs)): continue
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    co=m.group(1) if m else ''
    if co=='Council': co=''   # "County Council"
    if co=='Derry': co='Londonderry'
    if t=='Derry' or 'Derry' in t: co='Londonderry'
    if ty in G['NOPLACE']: co=''
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\((Ireland|ship)\)$','',t),'w':t,'ty':ty}
    if cen: s['p']=cen; s['pk']='Period'
    if y: s['y']=y
    if co: s['co']=co
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None and inirl and ty not in G['NOPLACE']: s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag|coat of arms',o['img']): s['img']=o['img']
    sites.append(s)
seen=set(); out=[]
for s in sorted(sites,key=lambda s:s['n']):
    if s['id'] in seen: continue
    seen.add(s['id']); out.append(s)
os.makedirs('site/data/%s'%ERA,exist_ok=True)
W=lambda n,v: json.dump(v,open('site/data/%s/%s.json'%(ERA,n),'w'),ensure_ascii=False,separators=(',',':'))
W('events',events); W('people',PL); W('sites',out)
from collections import Counter
print('events',len(events),sorted(Counter(e['c'] for e in events).items()),'with people',sum(1 for e in events if e.get('p')))
print('people',len(PL),sorted(Counter(p['c'] for p in PL).items()),Counter(r for p in PL for r in p.get('r',[])).most_common(),'img',sum(1 for p in PL if 'img' in p),'dibid',sum(1 for p in PL if 'dibid' in p),'dib',sum(1 for p in PL if 'dib' in p))
print('sites',len(out),'mapped',sum(1 for s in out if 'lat' in s),Counter(s['ty'] for s in out).most_common(),Counter(s.get('p') for s in out).most_common())
print('top people',[p['w'] for p in PL[:18]]); print('TOP missing',[t for t in TOP if t not in t2p])
print('sites:',[s['w']+('*' if 'p' not in s else '') for s in out])
print('dropped',sorted(dropped)[:80])

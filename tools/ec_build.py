"""Early Christian era: tools/data/early-christian/* -> site/data/early-christian/{events,people,sites}.json. Prints a report."""
import json, re, os
D='tools/data/early-christian/'
I=json.load(open(D+'info.json')); info=I['p']; red=I['r']
P=json.load(open(D+'pages.json'))['pages']; ent=json.load(open(D+'ent.json')); CEN=json.load(open(D+'centuries.json'))
canon={t:t for t in info}; canon.update({a:b for a,b in red.items() if b in info})
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
ORD={5:'5th century',6:'6th century',7:'7th century',8:'8th century'}
def cen_of_year(y): return ORD.get(y//100+1) if 400<=y<=799 else None
def wd(v):
    t,prec=v; m=re.match(r'([+-])(\d{4})',t)
    if not m or m.group(1)=='-': return None,prec
    return int(m.group(2)),prec
# ---------- people ----------
ROLE=[('saint','Saints'),('abbot','Abbots'),('abbess','Abbesses'),('bishop','Bishops'),('monarch','Kings'),('king','Kings'),('High Kings','Kings'),('queen','Queens'),('writer','Writers and scholars'),('poet','Writers and scholars'),('historian','Writers and scholars'),('scholar','Writers and scholars'),('women','Women'),('missionar','Missionaries'),('monk','Monks and nuns'),('nun','Monks and nuns'),('hermit','Monks and nuns')]
people={}; t2p={}
for t,o in info.items():
    e=ent.get(o.get('q') or '',{})
    if 'Q5' not in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''
    b=bp=d=dp=None
    if e.get('P569'): b,bp=wd(e['P569'][0])
    if e.get('P570'): d,dp=wd(e['P570'][0])
    cen=None
    if d and dp>=8: cen=cen_of_year(d-5) if d<=830 else None
    elif b and bp>=8: cen=cen_of_year(min(b+30,799)) if b>=380 else None
    if (d and (d>830 or d<400)) or (b and b>795): continue
    if not cen:
        for c in cats.get(t,[]):
            m=re.match(r'(\d)th-century',c)
            if m and int(m.group(1)) in ORD: cen=ORD[int(m.group(1))]; break
    if not cen:
        m=re.search(r'\b([5-8])th[- ]century',desc) or re.search(r'\b(?:died|d\.|fl\.)\s*(?:c\.|circa|about|around)?\s*(\d{3})\b',desc+' '+x[:300])
        if m:
            v=int(m.group(1)); cen=ORD.get(v) if v<10 else cen_of_year(v)
    if not cen: continue
    if d and dp>=9 and b and bp>=9: life='c. %d–%d'%(b,d)
    elif d and dp>=9: life='d. c. %d'%d
    elif b and bp>=9: life='b. c. %d'%b
    else: life=''
    r=[]
    blob=' '.join(cats.get(t,[]))+' '+desc
    for k,name in ROLE:
        if re.search(k,blob,re.I) and name not in r: r.append(name)
    if re.match(r'^(Saint|St\.?) ',t) and 'Saints' not in r: r.insert(0,'Saints')
    p={'id':o['q'],'n':re.sub(r'\s*\([^)]*\)$','',t),'w':t,'c':cen,'life':life}
    if desc: p['desc']=re.sub(r'\s*\([^)]*\d[^)]*\)?\s*$','',desc) or desc; p['desc']=p['desc'][0].upper()+p['desc'][1:]
    if r: p['r']=r
    if o.get('img') and not re.search(r'(?i)\.svg$|map|flag|coat of arms|arms of',o['img']): p['img']=o['img']
    people[o['q']]=p; t2p[t]=o['q']
for a,b in red.items():
    if b in t2p: t2p[a]=t2p[b]
# ---------- events from the century pages ----------
def clean(s):
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r'<ref[^>]*/>','',s); s=re.sub(r'<ref[^>]*>.*?</ref>','',s,flags=re.S)
    s=re.sub(r'\{\{(?:lang|langx)\|[a-z-]+\|([^|}]*)[^}]*\}\}',r'\1',s)
    s=re.sub(r'\{\{circa\|?([^}]*)\}\}',r'c. \1',s)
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
events=[]
for page in sorted(CEN):
    y=None; yl=None; n=0
    for line in CEN[page].split('\n'):
        m=re.match(r'^;\s*(?:c\.\s*)?(\d{3})(.*)$',line.strip())
        if m: y=int(m.group(1)); yl=re.sub(r"'{2,}|\[|\]",'',line.strip()[1:]).strip(); n=0; continue
        if re.match(r'^==\s*(See also|References|Notes|Further reading|External links)',line): y=None
        m=re.match(r'^\*+\s*(.*)$',line)
        if not m or y is None or y<400 or y>795: continue
        t,lk=clean(m.group(1))
        dm=re.match(r'^(\d{1,2}\s+(?:'+MON+r'))\s*[-–—:]\s*(.*)$',t); d=''
        if dm: d=dm.group(1); t=dm.group(2)
        if len(t)<12: continue
        t=t[0].upper()+t[1:]
        if len(t)>300:
            cut=t.rfind('. ',0,300); t=t[:cut+1] if cut>80 else t[:t.rfind(' ',0,295)]+'…'
        ev={'id':'e%d-%d'%(y,n),'y':y,'t':t,'c':cen_of_year(y)}; n+=1
        if yl and yl!=str(y): ev['yl']=yl
        if d: ev['d']=d
        ps=[]
        for l in lk:
            pid=t2p.get(l) or t2p.get(canon.get(l,l))
            if pid and pid not in ps: ps.append(pid)
        if ps: ev['p']=ps
        events.append(ev)
events.sort(key=lambda e:e['y'])
cnt={}
for e in events:
    for p in e.get('p',[]): cnt[p]=cnt.get(p,0)+1
TOP=['Saint Patrick','Brigid of Kildare','Columba','Columbanus','Brendan the Navigator','Kevin of Glendalough','Adomnán','Ciarán of Clonmacnoise','Finnian of Clonard','Comgall','Aidan of Lindisfarne','Saint Gall','Palladius (bishop of Ireland)']
rank={t2p[t]:i for i,t in enumerate(TOP) if t in t2p}
PL=sorted(people.values(), key=lambda p:(rank.get(p['id'],99),-cnt.get(p['id'],0),p['n']))
# ---------- places and treasures ----------
ABROAD={'Iona Abbey':'Scotland','Lindisfarne':'England','Bobbio Abbey':'Italy','Luxeuil Abbey':'France','Abbey of Saint Gall':'Switzerland','Dunadd':'Scotland'}
FORT={'Loch Gabhar','Lagore crannog','Lagore','Deer Park Farms','Garranes','Garryduff','Grianan of Aileach','Dunseverick','Dunadd'}
METAL={'Tara Brooch','Ardagh Hoard','Derrynaflan Chalice','Moylough Belt-Shrine','Athlone Crucifixion Plaque','Domnach Airgid','Ballinderry Brooch','Tully Lough Cross'}
MS_OK={'Book of Kells','Book of Armagh','Stowe Missal','Faddan More Psalter','Book of Dimma','Book of Mulling'}
CFORCE={'Antiphonary of Bangor':'7th century','Stowe Missal':'8th century','Derrynaflan Chalice':'8th century','Tully Lough Cross':'8th century','Gallarus Oratory':None,'Book of Armagh':None,'Book of Kells':'8th century','Tara Brooch':'8th century','Ardagh Hoard':'8th century','Book of Durrow':'7th century','Cathach of St. Columba':'6th century','Clonmacnoise':'6th century','Glendalough':'6th century','Skellig Michael':'6th century','Iona Abbey':'6th century','Bangor Abbey':'6th century','Clonard Abbey':'6th century','Durrow Abbey':'6th century','Lindisfarne':'7th century','Bobbio Abbey':'7th century','Luxeuil Abbey':'6th century','Abbey of Saint Gall':'7th century'}
MS_ALLOW={'Book of Armagh','Book of Dimma','Book of Durrow','Book of Kells','Book of Mulling','Cathach of St. Columba','Faddan More Psalter','Springmount Bog Tablets','Irish Gospels of St. Gall','Antiphonary of Bangor','Stowe Missal','Codex Usserianus Primus','Garland of Howth'}
DROPS={'Insular art','Clane Friary','Beaubec Abbey','Holywood Priory','Inchicronan Priory','Monasteranenagh Abbey','Kilcrea Friary','Inch Abbey','Kells and Connor','Jonesborough, County Armagh','Killean, County Armagh','Clonfert','Durrow, County Offaly','Emly Cathedral','Kilmacduagh','Kildare Cathedral','Saul, County Down','Kilcullen','Slane Friary','Kells, County Meath','Abbey of Kells','Cahercommaun','Staigue stone fort','Leacanabuaile','Cahergall','Dún Conor','Ogham','Inis Mór','Tuam','Trim, County Meath','Castledermot','St Patrick\'s Cathedral, Armagh (Church of Ireland)'}
def century(t,o,e):
    if t in CFORCE: return CFORCE[t]
    for c in cats.get(t,[]):
        m=re.match(r'Christian monasteries established in the (\d)th century',c)
        if m: return ORD.get(int(m.group(1)))
    if e.get('P571'):
        y,pr=wd(e['P571'][0])
        if y and pr>=7 and cen_of_year(y): return cen_of_year(y)
    s=(o.get('desc') or '')+' '+(o.get('x') or '')
    m=re.search(r'\b([5-8])th[- ]century',s) or re.search(r'\b(fifth|sixth|seventh|eighth)[- ]century',s,re.I)
    if m:
        v=m.group(1).lower(); return ORD.get({'fifth':5,'sixth':6,'seventh':7,'eighth':8}.get(v) or int(v))
    m=re.search(r'\b(?:founded|established|built|dating|dates?|written|made|created|compiled)[^.]{0,60}?\b([4-7]\d\d)\b',s)
    if m and cen_of_year(int(m.group(1))): return cen_of_year(int(m.group(1)))
    return None
sites=[]; dropped=[]
for t,o in info.items():
    if o.get('dis') or t in DROPS: continue
    e=ent.get(o.get('q') or '',{})
    if 'Q5' in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''; head=t+' '+desc; cs=cats.get(t,[]); hand='hand list' in cs
    lat,lon=o.get('lat'),o.get('lon'); inirl=lat is not None and 51.3<=lat<=55.5 and -10.7<=lon<=-5.3
    cen=century(t,o,e); ty=None; pl=None
    if t in ABROAD: ty='Irish foundation abroad' if t!='Dunadd' else 'fort or crannog'; pl=ABROAD[t]
    elif t in FORT: ty='fort or crannog'
    elif t in METAL: ty='metalwork'
    elif t=='Rock of Cashel': ty='royal site'
    elif any('manuscripts' in c for c in cs) or re.search(r'\b(Book of|Psalter|Missal|Antiphonary|Codex|Gospels?|Tablets)\b',t):
        if t in MS_ALLOW: ty='manuscript'
        else: dropped.append(t); continue
    elif any(c=='Ogham inscriptions' for c in cs) or re.search(r'ogham',head,re.I):
        if inirl or re.search(r'Ireland|County',desc): ty='ogham stone'
        else: dropped.append(t); continue
    elif any(c.startswith('Christian monasteries established') for c in cs):
        if inirl: ty='monastery'
        else: dropped.append(t); continue
    elif hand or any('monasteries in Northern Ireland' in c for c in cs):
        if not inirl: dropped.append(t); continue
        if re.search(r'monaster|abbey|priory|monastic',head,re.I): ty='monastery'
        elif re.search(r'cathedral|church|oratory|chapel',head,re.I): ty='church'
        elif re.search(r'island|skellig',head,re.I): ty='island monastery'
        elif re.search(r'town|village|city|suburb|parish|townland',desc,re.I): ty='church site (now a town)'
        elif re.search(r'pilgrim|mountain|well|lake|hill',head,re.I): ty='place of pilgrimage'
        else: ty='church site'
        if not hand and not cen: dropped.append(t); continue
    else: continue
    if any(c=='Cumdachs' for c in cs) and not cen: continue
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    co=m.group(1) if m else ''
    if co=='Derry': co='Londonderry'
    if ty in('manuscript','metalwork') or pl: co=''
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\([^)]*\)$','',t),'w':t,'ty':ty}
    if cen: s['p']=cen
    if ty in('manuscript','metalwork'): s['pk']='Made'
    elif cen: s['pk']='Founded'
    if co: s['co']=co
    if pl: s['pl']=pl
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None and ty not in('manuscript','metalwork'): s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag|coat of arms',o['img']): s['img']=o['img']
    sites.append(s)
seen=set(); out=[]
for s in sorted(sites,key=lambda s:s['n']):
    if s['id'] in seen: continue
    seen.add(s['id']); out.append(s)
os.makedirs('site/data/early-christian',exist_ok=True)
W=lambda n,v: json.dump(v,open('site/data/early-christian/%s.json'%n,'w'),ensure_ascii=False,separators=(',',':'))
W('events',events); W('people',PL); W('sites',out)
from collections import Counter
print('events',len(events),Counter(e['c'] for e in events),'with people',sum(1 for e in events if e.get('p')))
print('people',len(PL),Counter(p['c'] for p in PL),Counter(r for p in PL for r in p.get('r',[])).most_common(),'img',sum(1 for p in PL if 'img' in p))
print('sites',len(out),'mapped',sum(1 for s in out if 'lat' in s),Counter(s['ty'] for s in out).most_common(),Counter(s.get('p') for s in out).most_common())
print('top people',[p['n'] for p in PL[:16]])
print('sites:',[s['n']+('*' if 'p' not in s else '') for s in out])
print('dropped',sorted(dropped)[:120])

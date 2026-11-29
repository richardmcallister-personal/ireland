"""Viking age era (795–1169): tools/data/viking-age/* -> site/data/viking-age/{events,people,sites}.json. Prints a report."""
import json, re, os
D='tools/data/viking-age/'
I=json.load(open(D+'info.json')); info=I['p']; red=I['r']
P=json.load(open(D+'pages.json'))['pages']; ent=json.load(open(D+'ent.json')); CEN=json.load(open(D+'centuries.json'))
canon={t:t for t in info}; canon.update({a:b for a,b in red.items() if b in info})
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
ORD={9:'9th century',10:'10th century',11:'11th century',12:'12th century'}
def cen_of_year(y):
    if 795<=y<=899: return ORD[9]
    if 900<=y<=1169: return ORD[y//100+1]
    return None
def wd(v):
    t,prec=v; m=re.match(r'([+-])(\d{4})',t)
    if not m or m.group(1)=='-': return None,prec
    return int(m.group(2)),prec
DIB=json.load(open(D+'dib.json')) if os.path.exists(D+'dib.json') else {}
ROLE=[('Monarchs of Dublin','Norse and Norse-Gaels'),('Uí Ímair','Norse and Norse-Gaels'),('Norse','Norse and Norse-Gaels'),('Viking','Norse and Norse-Gaels'),('saint','Saints'),('abbot','Abbots'),('abbess','Abbesses'),('bishop','Bishops'),('monarch','Kings'),('king','Kings'),('High Kings','Kings'),('queen','Queens'),('writer','Writers and scholars'),('poet','Writers and scholars'),('historian','Writers and scholars'),('scholar','Writers and scholars'),('philosopher','Writers and scholars'),('women','Women'),('monk','Monks and nuns'),('nun','Monks and nuns')]
people={}; t2p={}
for t,o in info.items():
    e=ent.get(o.get('q') or '',{})
    if 'Q5' not in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''
    b=bp=d=dp=None
    if e.get('P569'): b,bp=wd(e['P569'][0])
    if e.get('P570'): d,dp=wd(e['P570'][0])
    if (d and (d<795 or d>1215)) or (b and (b>1150 or b<700)): continue
    cen=None
    if d and dp>=8: cen=cen_of_year(min(max(d-5,795),1169))
    elif b and bp>=8: cen=cen_of_year(min(max(b+30,795),1169))
    if not cen:
        for c in cats.get(t,[]):
            m=re.match(r'(\d+)th-century',c)
            if m and int(m.group(1)) in ORD: cen=ORD[int(m.group(1))]; break
    if not cen:
        m=re.search(r'\b(9|10|11|12)th[- ]century',desc) or re.search(r'\b(?:died|d\.|fl\.)\s*(?:c\.|circa|about|around)?\s*(\d{3,4})\b',desc+' '+x[:300])
        if m:
            v=int(m.group(1)); cen=ORD.get(v) if v<20 else cen_of_year(v)
    if not cen: continue
    if d and dp>=9 and b and bp>=9: life='c. %d–%d'%(b,d)
    elif d and dp>=9: life='d. %d'%d
    elif b and bp>=9: life='b. c. %d'%b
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
events=[]; seen=set()
for page in sorted(CEN):
    ym=re.match(r'^(\d{4}) in Ireland$',page)
    y=int(ym.group(1)) if ym else None; yl=None; n=0; inev=not ym
    for line in CEN[page].split('\n'):
        if ym:
            h=re.match(r'^==+\s*([^=]+?)\s*==+',line)
            if h: inev=h.group(1).strip().lower()=='events'; continue
        else:
            m=re.match(r'^;\s*(?:c\.\s*)?(\d{3,4})(.*)$',line.strip())
            if m: y=int(m.group(1)); yl=re.sub(r"'{2,}|\[|\]",'',line.strip()[1:]).strip(); n=0; continue
            if re.match(r'^==\s*(See also|References|Notes|Further reading|External links)',line): y=None
        m=re.match(r'^\*+\s*(.*)$',line)
        if not m or not inev or y is None or y<795 or y>1169: continue
        t,lk=clean(m.group(1))
        dm=re.match(r'^(\d{1,2}\s+(?:'+MON+r')|(?:'+MON+r')\s+\d{1,2})\s*[-–—:,]\s*(.*)$',t); d=''
        if dm: d=dm.group(1); t=dm.group(2)
        if len(t)<12: continue
        t=t[0].upper()+t[1:]
        if len(t)>300:
            cut=t.rfind('. ',0,300); t=t[:cut+1] if cut>80 else t[:t.rfind(' ',0,295)]+'…'
        if (y,t[:60]) in seen: continue
        seen.add((y,t[:60]))
        ev={'id':'e%d-%d-%d'%(y,n,len(events)),'y':y,'t':t,'c':cen_of_year(y)}; n+=1
        if yl and yl!=str(y) and not ym: ev['yl']=yl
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
TOP=['Brian Boru','Máel Sechnaill mac Domnaill','Sigtrygg Silkbeard','Gormflaith ingen Murchada','Olaf Cuaran','Johannes Scotus Eriugena','Saint Malachy','Diarmait Mac Murchada','Ruaidrí Ua Conchobair','Toirdelbach Ua Conchobair','Muirchertach Ua Briain','Turgesius','Ímar','Cormac mac Cuilennáin','Lorcán Ua Tuathail']
rank={t2p[t]:i for i,t in enumerate(TOP) if t in t2p}
PL=sorted(people.values(), key=lambda p:(rank.get(p['id'],99),-cnt.get(p['id'],0),p['n']))
TOWN={'Dublin','Waterford','Wexford','Limerick','Cork (city)'}
VSITE={'Woodstown','Linn Duachaill','Dunrally Fort','Islandbridge','Kilmainham','Wood Quay',"Reginald's Tower","King's Island, Limerick",'Beginish Island','Kilmainham and Islandbridge','Dublinia'}
RAID={'Rathlin Island','Lambay Island','Inishmurray','Inishbofin, County Galway'}
ROYAL={'Kincora','Béal Ború','Rock of Cashel','Hill of Tara','Grianan of Aileach'}
CENTRE={'Armagh','Clonmacnoise','Glendalough','Kells, County Meath','Monasterboice','Killaloe, County Clare','Lismore, County Waterford','Ferns, County Wexford','Derry','Abbey of Kells'}
MS={'Book of Armagh','Book of Leinster','Lebor na hUidre','Lebor Gabála Érenn','Cogad Gáedel re Gallaib','Félire Óengusso','Saltair na Rann','Sanas Cormaic','Rawlinson B 502','Southampton Psalter','Annals of Inisfallen','Táin Bó Cúailnge','Book of Rights'}
METAL={'Cross of Cong',"Shrine of St. Patrick's Bell",'Lismore Crozier','Clonmacnoise Crozier','Kells Crozier','River Laune Crozier',"St. Mel's Crozier",'Soiscél Molaisse','Shrine of Miosach','Breac Maodhóg',"Saint Manchan's Shrine",'Corp Naomh','Bell Shrine of St. Cuileáin','Clonmacnoise Crucifixion Plaque','Tynan Crucifixion Plaque','Lismore Crucifixion Plaque','Roscrea Brooch','Kilmainham Brooch','Ballinderry Sword','Clonard chess piece','Prosperous Crozier',"St. Columba's Crozier",'Cathach of St. Columba shrine','Bell Shrine of Conall Cael','Hiberno-Norse coinage'}
SYNOD={'Synod of Ráth Breasail','Synod of Kells'}
CHURCH={"Cormac's Chapel",'Christ Church Cathedral, Dublin',"St. Michan's Church, Dublin","St. Columb's House",'Clonfert Cathedral','Ardfert Cathedral','Tuam Cathedral',"St. Mary's Cathedral, Tuam",'Killeshin','Kilmalkedar'}
CFORCE={'Battle of Clontarf':11,'Battle of Tara (980)':10,'Battle of Glenmama':10,'Battle of Sulcoit':10,'Battle of Confey':10,'Battle of Islandbridge':10,'Mellifont Abbey':12,"Cormac's Chapel":12,'Cross of Cong':12,'Book of Leinster':12,'Book of Armagh':9,'Kells, County Meath':9,'Abbey of Kells':9,'Linn Duachaill':9,'Woodstown':9,'Dublin':9,'Christ Church Cathedral, Dublin':11,'Synod of Ráth Breasail':12,'Synod of Kells':12,'Rathlin Island':9,'Lambay Island':9,'Inishmurray':9,'Inishbofin, County Galway':9,'Waterford':10,'Limerick':10,"Shrine of St. Patrick's Bell":12,'Lismore Crozier':12,'Clonmacnoise Crozier':11,'Kincora':11,'Bective Abbey':12,'Baltinglass Abbey':12,'Boyle Abbey':12,'Monasteranenagh Abbey':12,'Inislounaght Abbey':12}
DROPS={'Martello towers in the Greater Dublin Area','Finavarra Tower','Waterloo Round Tower','Book of Dimma','Holy Cross Abbey',"St Catherine's Church, Dublin (Church of Ireland)","St. Peter's Church of Ireland, Drogheda","St. John's Church, Ballymore Eustace",'Clonfert','Killamery','Killeshin','Tuam','Kells, County Meath','Annagassan','Dublinia','Cuerdale Hoard','Book of Kells','Book of Deer','Garland of Howth','Stowe Missal','Jerpoint Abbey'}
def century(t,o,e):
    if t in CFORCE: return ORD.get(CFORCE[t])
    for pid in ('P585','P571'):
        if e.get(pid):
            y,pr=wd(e[pid][0])
            if y and pr>=7:
                return cen_of_year(y) if 795<=y<=1169 else 'out'
    for c in cats.get(t,[]):
        m=re.match(r'Christian monasteries established in the (\d+)th century',c)
        if m and int(m.group(1)) in (9,10,11): return ORD[int(m.group(1))]
    s=(o.get('desc') or '')+' '+(o.get('x') or '')
    m=re.search(r'\((\d{3,4})\)$',t) or re.search(r'\b(?:founded|established|built|fought|took place|dating|dates?|written|made|created|compiled|erected)[^.]{0,70}?\b(\d{3,4})\b',s)
    if m:
        y=int(m.group(1))
        if 700<y<1700: return cen_of_year(y) if 795<=y<=1169 else 'out'
    m=re.search(r'\b(9|10|11|12)th[- ]century',s) or re.search(r'\b(ninth|tenth|eleventh|twelfth)[- ]century',s,re.I)
    if m:
        v=m.group(1).lower(); return ORD.get({'ninth':9,'tenth':10,'eleventh':11,'twelfth':12}.get(v) or int(v))
    return None
sites=[]; dropped=[]
for t,o in info.items():
    if o.get('dis') or t in DROPS: continue
    e=ent.get(o.get('q') or '',{})
    if 'Q5' in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''; head=t+' '+desc; cs=cats.get(t,[])
    lat,lon=o.get('lat'),o.get('lon'); inirl=lat is not None and 51.3<=lat<=55.5 and -10.7<=lon<=-5.3
    irish=inirl or bool(re.search(r'Ireland|Irish|County [A-Z]|Dublin',desc))
    cen=century(t,o,e); ty=None
    if t in TOWN: ty='Norse town'
    elif t in VSITE: ty='Viking site'
    elif t in RAID: ty='raided in 795'
    elif t in ROYAL: ty='royal site'
    elif t in MS: ty='manuscript or text'
    elif t in METAL or any(c in('Insular croziers','Cumdachs') for c in cs):
        if t in METAL or (cen and cen!='out'): ty='metalwork'
        else: continue
    elif t in SYNOD: ty='synod'
    elif t in CHURCH: ty='church'
    elif t in CENTRE: ty='monastery'
    elif re.match(r'^(Battle|Siege|Sack|Burning) of ',t) or any('Battles involving' in c for c in cs):
        if irish and cen and cen!='out': ty='battle'
        else: dropped.append(t); continue
    elif any('High crosses' in c for c in cs) or re.search(r'high cross',head,re.I):
        if irish: ty='high cross'
        else: continue
    elif re.search(r'round tower',head,re.I) or any(c=='Round towers' for c in cs):
        if inirl: ty='round tower'
        else: continue
    elif any(c.startswith('Christian monasteries established') or 'Cistercian' in c for c in cs) or re.search(r'Abbey$',t):
        if inirl and cen and cen!='out': ty='monastery'
        else: dropped.append(t); continue
    elif any(c in('Romanesque architecture in Ireland','12th-century churches in Ireland') for c in cs):
        if inirl and cen!='out': ty='church'
        else: continue
    else: continue
    if cen=='out': cen=None
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    co=m.group(1) if m else ''
    if co=='Derry': co='Londonderry'
    if t in('Dublin','Wood Quay','Christ Church Cathedral, Dublin',"St. Michan's Church, Dublin",'Kilmainham','Islandbridge','Battle of Clontarf'): co='Dublin'
    if ty in('manuscript or text','metalwork','synod'): co=''
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\((city|\d+|Ireland)\)$','',t),'w':t,'ty':ty}
    if cen: s['p']=cen; s['pk']={'battle':'Fought','manuscript or text':'Made','metalwork':'Made','synod':'Held','Norse town':'Founded','monastery':'Founded','church':'Built'}.get(ty,'Century')
    if co: s['co']=co
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None and ty not in('manuscript or text','metalwork') and inirl: s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag|coat of arms',o['img']): s['img']=o['img']
    sites.append(s)
seen=set(); out=[]
for s in sorted(sites,key=lambda s:s['n']):
    if s['id'] in seen: continue
    seen.add(s['id']); out.append(s)
os.makedirs('site/data/viking-age',exist_ok=True)
W=lambda n,v: json.dump(v,open('site/data/viking-age/%s.json'%n,'w'),ensure_ascii=False,separators=(',',':'))
W('events',events); W('people',PL); W('sites',out)
from collections import Counter
print('events',len(events),sorted(Counter(e['c'] for e in events).items()),'with people',sum(1 for e in events if e.get('p')))
print('people',len(PL),sorted(Counter(p['c'] for p in PL).items()),Counter(r for p in PL for r in p.get('r',[])).most_common(),'img',sum(1 for p in PL if 'img' in p),'dibid',sum(1 for p in PL if 'dibid' in p),'dib',sum(1 for p in PL if 'dib' in p))
print('sites',len(out),'mapped',sum(1 for s in out if 'lat' in s),Counter(s['ty'] for s in out).most_common(),Counter(s.get('p') for s in out).most_common())
print('top people',[p['n'] for p in PL[:16]])
print('sites:',[s['n']+('*' if 'p' not in s else '') for s in out])
print('dropped',sorted(dropped)[:80])

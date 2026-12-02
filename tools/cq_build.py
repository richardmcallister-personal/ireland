"""Conquest and plantation era (1534–1691): tools/data/conquest/* -> site/data/conquest/{events,people,sites}.json."""
import json, re, os
D='tools/data/conquest/'
I=json.load(open(D+'info.json')); info=I['p']; red=I['r']
P=json.load(open(D+'pages.json'))['pages']; ent=json.load(open(D+'ent.json')); CEN=json.load(open(D+'centuries.json'))
canon={t:t for t in info}; canon.update({a:b for a,b in red.items() if b in info})
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
ORD={16:'1534–1603',17:'1603–1641'}
PER=['1534–1603','1603–1641','1641–1660','1660–1691']
def cen_of_year(y):
    if 1534<=y<=1602: return PER[0]
    if 1603<=y<=1640: return PER[1]
    if 1641<=y<=1659: return PER[2]
    if 1660<=y<=1691: return PER[3]
    return None
def wd(v):
    t,prec=v; m=re.match(r'([+-])(\d{4})',t)
    if not m or m.group(1)=='-': return None,prec
    return int(m.group(2)),prec
DIB=json.load(open(D+'dib.json')) if os.path.exists(D+'dib.json') else {}
ROLE=[('Confederate','Confederates'),('Jacobite','Jacobites'),('Wild Geese','Jacobites'),('martyr','Catholic martyrs'),('Earls? of','Earls'),('Lords Lieutenant','Crown governors'),('Lords Deputy','Crown governors'),('Lord Deputy','Crown governors'),('Lord Lieutenant','Crown governors'),('soldier','Soldiers'),('military','Soldiers'),('general','Soldiers'),('officer','Soldiers'),('Archbishop','Bishops'),('saint','Saints'),('abbot','Abbots'),('abbess','Abbesses'),('bishop','Bishops'),('chief','Gaelic lords'),('Gaelic','Gaelic lords'),('Irish-language poet','Writers and scholars'),('queen','Queens'),('writer','Writers and scholars'),('poet','Writers and scholars'),('historian','Writers and scholars'),('scholar','Writers and scholars'),('philosopher','Writers and scholars'),('women','Women'),('monk','Monks and nuns'),('nun','Monks and nuns')]
people={}; t2p={}
for t,o in info.items():
    e=ent.get(o.get('q') or '',{})
    if 'Q5' not in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''
    b=bp=d=dp=None
    if e.get('P569'): b,bp=wd(e['P569'][0])
    if e.get('P570'): d,dp=wd(e['P570'][0])
    if (d and (d<1534 or d>1730)) or (b and (b>1675 or b<1460)): continue
    cen=None
    if d and dp>=8: cen=cen_of_year(min(max(d-5,1534),1691))
    elif b and bp>=8: cen=cen_of_year(min(max(b+30,1534),1691))
    if not cen:
        for c in cats.get(t,[]):
            m=re.match(r'(\d+)th-century',c)
            if m and int(m.group(1)) in ORD and not (b or d): cen=ORD[int(m.group(1))]; break
    if not cen:
        m=re.search(r'\b(16|17)th[- ]century',desc) or re.search(r'\b(?:died|d\.|fl\.)\s*(?:c\.|circa|about|around)?\s*(\d{3,4})\b',desc+' '+x[:300])
        if m:
            v=int(m.group(1)); cen=ORD.get(v) if v<20 else cen_of_year(v)
    if not cen: continue
    if d and dp>=9 and d<1534: continue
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
        if not m or not inev or y is None or y<1534 or y>1691: continue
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
TOP=["Hugh O'Neill, Earl of Tyrone","Grace O'Malley","Hugh Roe O'Donnell",'Red Hugh O\'Donnell',"Owen Roe O'Neill",'Oliver Cromwell','James Butler, 1st Duke of Ormonde','Patrick Sarsfield, 1st Earl of Lucan','Geoffrey Keating','Thomas FitzGerald, 10th Earl of Kildare','Shane O\'Neill','Phelim O\'Neill','Thomas Wentworth, 1st Earl of Strafford','Oliver Plunkett','Richard Talbot, 1st Earl of Tyrconnell','Mícheál Ó Cléirigh','Edmund Spenser','William Petty']
rank={t2p[t]:i for i,t in enumerate(TOP) if t in t2p}
PL=sorted(people.values(), key=lambda p:(rank.get(p['id'],99),-cnt.get(p['id'],0),p['n']))
LAW={'Crown of Ireland Act 1542','Treaty of Mellifont','Act for the Settlement of Ireland 1652','Act of Settlement 1662','Act of Explanation','Treaty of Limerick','Surrender and regrant','Cromwellian Settlement','Plantation of Laois and Offaly','Plantation of Munster','Plantation of Ulster','Dissolution of the monasteries in Ireland'}
BOOK={'Annals of the Four Masters','Foras Feasa ar Éirinn','Down Survey','Civil Survey','Book of Survey and Distribution','1641 Depositions','Strafford Inquisition','A View of the Present State of Ireland','Irish Catechism (1571)','Book of Common Prayer (1608 Irish)','Irish Bible','Trinity College Dublin'}
FORT={'Charles Fort','James Fort, Kinsale','Charlemont Fort','Millmount Fort','Hillsborough Fort','Dún an Óir','Derry City Walls'}
PCAST={'Monea Castle','Tully Castle','Castle Balfour','Castle Caulfield','Enniskillen Castle','Mountjoy Castle','Benburb Castle','Belfast Castle','Rathfarnham Castle','Portumna Castle','Ormond Castle','Myrtle Grove','Rothe House','Royal Hospital Kilmainham','Lismore Castle'}
PTOWN={'Derry','Coleraine','Bandon, County Cork','Youghal','Kinsale','Dungannon','Clonmel','Drogheda','Wexford','Limerick','Galway','Aughrim, County Galway','Oldbridge House','Treaty Stone'}
CFORCE={'Battle of Cavan':1690,'Battle of Glenmalure':1580,'Battle of Clontibret':1595,'Battle of Rathmines':1649,'Battle of Lisnagarvey':1649,'Siege of Carrickfergus':1689,'Siege of Glin Castle':1600,'Siege of Kinsale':1601,'Battle of Kinsale':1601,'Flight of the Earls':1607,'Plantation of Ulster':1609,'Irish Rebellion of 1641':1641,'Siege of Drogheda':1649,'Sack of Wexford':1649,'Battle of the Boyne':1690,'Treaty of Limerick':1691,'Annals of the Four Masters':1632,'Foras Feasa ar Éirinn':1634,'Down Survey':1656,'Civil Survey':1654,'1641 Depositions':1642,'Treaty of Mellifont':1603,'Crown of Ireland Act 1542':1542,'Plantation of Munster':1586,'Plantation of Laois and Offaly':1556,'Act of Settlement 1662':1662,'Act of Explanation':1665,'Act for the Settlement of Ireland 1652':1652,'Trinity College Dublin':1592,'Siege of Derry':1689,'Battle of Aughrim':1691,'Charles Fort':1678,'Royal Hospital Kilmainham':1684,'Rathfarnham Castle':1583,'Portumna Castle':1618,'Monea Castle':1618,'Tully Castle':1613,'Derry City Walls':1613,'Siege of Smerwick':1580,'Dún an Óir':1580,'Siege of Dunboy':1602,'Battle of the Yellow Ford':1598,'Battle of Clontibret':1595,'Battle of the Curlew Pass':1599,'Battle of Benburb':1646,'Battle of Rathmines':1649,'Siege of Clonmel':1650,'Battle of Scarrifholis':1650,'Kildare Rebellion':1534,'Silken Thomas':1534,'Dissolution of the monasteries in Ireland':1537,'A View of the Present State of Ireland':1596,'Irish Catechism (1571)':1571,'Spanish Armada in Ireland':1588,'Battle of Glenmalure':1580,'Battle of Affane':1565,'Battle of Farsetmore':1567,'Battle of Newtownbutler':1689,'Patriot Parliament':1689,'Flight of the Wild Geese':1691,'Confederate Ireland':1642,'Confederation of Kilkenny':1642,'Portadown massacre':1641,"O'Doherty's rebellion":1608,'Cromwellian conquest of Ireland':1649,'Williamite War in Ireland':1689,'Nine Years\' War (Ireland)':1593,'Desmond Rebellions':1569,'Second Desmond Rebellion':1579,'First Desmond Rebellion':1569,'Irish Confederate Wars':1641,'Book of Survey and Distribution':1680,'Strafford Inquisition':1635,'Book of Common Prayer (1608 Irish)':1608,'Irish Bible':1685,'Siege of Limerick (1690)':1690,'Siege of Limerick (1691)':1691,'Siege of Athlone':1691,'Siege of Limerick (1650–1651)':1650,'Siege of Galway':1651,'Battle of Dungan\'s Hill':1647,'Battle of Knocknanuss':1647,'Battle of Liscarroll':1642,'Battle of Julianstown':1641,'Popish Plot':1678,'Battle of Moyry Pass':1600,'Battle of Tyrrell\'s Pass':1597,'Battle of Erne Fords':1593,'Siege of Enniskillen (1594)':1594,'Battle of Carrickfergus (1597)':1597,'Battle of Glentaisie':1565}
WARS={'Kildare Rebellion','Silken Thomas','Desmond Rebellions','First Desmond Rebellion','Second Desmond Rebellion','Nine Years\' War (Ireland)','Irish Rebellion of 1641','Irish Confederate Wars','Confederate Ireland','Confederation of Kilkenny','Cromwellian conquest of Ireland','Williamite War in Ireland','Flight of the Earls','Flight of the Wild Geese','Spanish Armada in Ireland',"O'Doherty's rebellion",'Patriot Parliament','Popish Plot'}
DROPS={'Charles Fort','Battle of Bantry Bay','Kildare Castle','Maynooth Castle','Dún Dealgan','Kylemore','Boyne','Clare Island','Kilkenny','Dublin Castle','Kilkenny Castle','Battle of Knockdoe','Carrickfergus Castle','King John\'s Castle (Limerick)','Athlone Castle','Donegal Castle','Doe Castle','Dunluce Castle','Carrigafoyle Castle','Bunratty Castle','Blarney Castle','Ross Castle','Leamaneh Castle','Rockfleet Castle','Kingdom of Ireland','Plantations of Ireland','Reformation in Ireland','Tullyhogue Fort','Dunboy Castle','Smerwick','Leabhar Gabhála','Ulster plantation bawns','Battle of Ballyshannon','Battle of Mullaghbrack'}
def year(t,o,e):
    if t in CFORCE: return CFORCE[t]
    for pid in ('P585','P571','P580'):
        if e.get(pid):
            y,pr=wd(e[pid][0])
            if y and pr>=9: return y
    s=(o.get('desc') or '')+' '+(o.get('x') or '')
    m=re.search(r'\((\d{4})\)$',t) or re.search(r'\b(?:founded|established|built|fought|took place|signed|passed|dating|dates?|written|made|created|compiled|erected|constructed|completed|begun|in)\b[^.]{0,60}?\b(1[5-6]\d\d)\b',s)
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
    y=year(t,o,e); cen=cen_of_year(y) if y else None; ty=None
    if t in LAW: ty='law, treaty or plantation'
    elif t in BOOK: ty='book, survey or record'
    elif t in WARS: ty='war or rising'
    elif t in FORT: ty='fort or town wall'
    elif t in PCAST: ty='castle or house'
    elif t in PTOWN: ty='town or site'
    elif re.match(r'^(First |Second )?(Battle|Siege|Sack|Massacre|Burning) of |massacre$',t) or any(c in('Battles involving Ireland','Sieges involving Ireland') for c in cs):
        if (irish or hand or t in CFORCE or any(c in('Battles involving Ireland','Sieges involving Ireland') for c in cs)) and cen: ty='siege' if t.startswith('Siege') else ('massacre' if 'assacre' in t or t.startswith('Sack') else 'battle')
        else: dropped.append(t); continue
    elif any(c in('Plantation castles in Northern Ireland','Star forts','Fortifications in Ireland') for c in cs):
        if inirl and cen: ty='fort or town wall' if re.search(r'Fort|fort|wall',head) else 'castle or house'
        else: continue
    else: continue
    if not (irish or hand or any(c in('Battles involving Ireland','Sieges involving Ireland') for c in cs)): continue
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    co=m.group(1) if m else ''
    if co=='Derry': co='Londonderry'
    if t=='Derry' or 'Derry' in t: co='Londonderry'
    if ty in('law, treaty or plantation','book, survey or record','war or rising'): co=''
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\((Ireland|ship)\)$','',t),'w':t,'ty':ty}
    if cen: s['p']=cen; s['pk']='Period'
    if y and 1534<=y<=1691: s['y']=y
    if co: s['co']=co
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None and inirl and ty not in('law, treaty or plantation','book, survey or record','war or rising'): s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag|coat of arms',o['img']): s['img']=o['img']
    sites.append(s)
seen=set(); out=[]
for s in sorted(sites,key=lambda s:s['n']):
    if s['id'] in seen: continue
    seen.add(s['id']); out.append(s)
os.makedirs('site/data/conquest',exist_ok=True)
W=lambda n,v: json.dump(v,open('site/data/conquest/%s.json'%n,'w'),ensure_ascii=False,separators=(',',':'))
W('events',events); W('people',PL); W('sites',out)
from collections import Counter
print('events',len(events),sorted(Counter(e['c'] for e in events).items()),'with people',sum(1 for e in events if e.get('p')))
print('people',len(PL),sorted(Counter(p['c'] for p in PL).items()),Counter(r for p in PL for r in p.get('r',[])).most_common(),'img',sum(1 for p in PL if 'img' in p),'dibid',sum(1 for p in PL if 'dibid' in p),'dib',sum(1 for p in PL if 'dib' in p))
print('sites',len(out),'mapped',sum(1 for s in out if 'lat' in s),Counter(s['ty'] for s in out).most_common(),Counter(s.get('p') for s in out).most_common())
print('top people',[p['w'] for p in PL[:18]])
print('sites:',[s['w']+('*' if 'p' not in s else '') for s in out])
print('dropped',sorted(dropped)[:80])

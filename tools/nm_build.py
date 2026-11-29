"""Normans and Gaelic lordships era (1169–1534): tools/data/normans/* -> site/data/normans/{events,people,sites}.json."""
import json, re, os
D='tools/data/normans/'
I=json.load(open(D+'info.json')); info=I['p']; red=I['r']
P=json.load(open(D+'pages.json'))['pages']; ent=json.load(open(D+'ent.json')); CEN=json.load(open(D+'centuries.json'))
canon={t:t for t in info}; canon.update({a:b for a,b in red.items() if b in info})
cats={}
for t,cs in P.items(): cats.setdefault(canon.get(t,t),[]).extend(cs)
ORD={12:'12th century',13:'13th century',14:'14th century',15:'15th century',16:'16th century'}
def cen_of_year(y):
    if 1169<=y<=1199: return ORD[12]
    if 1200<=y<=1534: return ORD[y//100+1]
    return None
def wd(v):
    t,prec=v; m=re.match(r'([+-])(\d{4})',t)
    if not m or m.group(1)=='-': return None,prec
    return int(m.group(2)),prec
DIB=json.load(open(D+'dib.json')) if os.path.exists(D+'dib.json') else {}
ROLE=[('Norman','Normans and Hiberno-Normans'),('Earls? of','Earls'),('Justiciar','Royal governors'),('Lords Lieutenant','Royal governors'),('Lord Deputy','Royal governors'),('saint','Saints'),('abbot','Abbots'),('abbess','Abbesses'),('bishop','Bishops'),('monarch','Gaelic kings and lords'),('king','Gaelic kings and lords'),('chief','Gaelic kings and lords'),('queen','Queens'),('writer','Writers and scholars'),('poet','Writers and scholars'),('historian','Writers and scholars'),('scholar','Writers and scholars'),('philosopher','Writers and scholars'),('women','Women'),('monk','Monks and nuns'),('nun','Monks and nuns')]
people={}; t2p={}
for t,o in info.items():
    e=ent.get(o.get('q') or '',{})
    if 'Q5' not in e.get('P31',[]): continue
    desc=o.get('desc') or ''; x=o.get('x') or ''
    b=bp=d=dp=None
    if e.get('P569'): b,bp=wd(e['P569'][0])
    if e.get('P570'): d,dp=wd(e['P570'][0])
    if (d and (d<1169 or d>1570)) or (b and (b>1515 or b<1080)): continue
    cen=None
    if d and dp>=8: cen=cen_of_year(min(max(d-5,1169),1534))
    elif b and bp>=8: cen=cen_of_year(min(max(b+30,1169),1534))
    if not cen:
        for c in cats.get(t,[]):
            m=re.match(r'(\d+)th-century',c)
            if m and int(m.group(1)) in ORD: cen=ORD[int(m.group(1))]; break
    if not cen:
        m=re.search(r'\b(12|13|14|15|16)th[- ]century',desc) or re.search(r'\b(?:died|d\.|fl\.)\s*(?:c\.|circa|about|around)?\s*(\d{3,4})\b',desc+' '+x[:300])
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
        if not m or not inev or y is None or y<1169 or y>1534: continue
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
TOP=['Richard de Clare, 2nd Earl of Pembroke','Aoife MacMurrough','Diarmait Mac Murchada','Ruaidrí Ua Conchobair','William Marshal, 1st Earl of Pembroke','Hugh de Lacy, Lord of Meath','John de Courcy','Edward Bruce','Art Mór Mac Murchadha Caomhánach','Gerald FitzGerald, 8th Earl of Kildare','Gerald FitzGerald, 9th Earl of Kildare','Thomas FitzGerald, 10th Earl of Kildare','Alice Kyteler','Gerald of Wales']
rank={t2p[t]:i for i,t in enumerate(TOP) if t in t2p}
PL=sorted(people.values(), key=lambda p:(rank.get(p['id'],99),-cnt.get(p['id'],0),p['n']))
TOWNS={'Athenry','Fethard, County Tipperary','Youghal town walls','Drogheda',"St. Laurence's Gate",'Kilkenny','Kilmallock','Carlingford, County Louth','New Ross','Galway','Waterford','Wexford','Dublin','Kells, County Kilkenny','Clonmines','Rindoon','Newtown Jerpoint'}
LAW={'Laudabiliter','Treaty of Windsor (1175)','Treaty of Windsor','Statutes of Kilkenny',"Poynings' Law (on certification of acts)","Poynings' Law",'Remonstrance of the Irish Chiefs','Magna Carta Hiberniae'}
LAND={'Baginbun Head','Bannow','Bannow Bay'}
MS={'Book of Ballymote','Yellow Book of Lecan','Great Book of Lecan','Leabhar Breac','Book of Lismore','Book of Uí Maine','Book of Fermoy','Red Book of Ossory','Book of Howth','Annals of Connacht','Annals of Loch Cé','Annals of Ulster','Topographia Hibernica','Expugnatio Hibernica','The Song of Dermot and the Earl','Caithréim Thoirdhealbhaigh','Kildare Poems','Liber Flavus Fergusiorum','Waterford Charter Roll','Great Charter Roll of Waterford','Annals of Inisfallen'}
OBJ={"De Burgo-O'Malley Chalice",'Kavanagh Charter Horn','Limerick Mitre and Crozier',"Brian Boru's harp",'Trinity College harp','Shrine of the Cathach','Domhnach Airgid'}
CFORCE={'Trim Castle':12,'Carrickfergus Castle':12,'Dublin Castle':13,"King John's Castle (Limerick)":13,'Kilkenny Castle':12,'Jerpoint Abbey':12,"St Patrick's Cathedral, Dublin":12,'Statutes of Kilkenny':14,"Poynings' Law (on certification of acts)":15,"Poynings' Law":15,'Treaty of Windsor (1175)':12,'Treaty of Windsor':12,'Laudabiliter':None,'Book of Ballymote':14,'Yellow Book of Lecan':14,'Leabhar Breac':15,'Book of Lismore':15,'Bunratty Castle':15,'Blarney Castle':15,'Battle of Knockdoe':16,'Battle of Piltown':15,'Battle of Ballyshannon (1247)':13,'Second Battle of Athenry':14,'Battle of Faughart':14,'Battle of Callann':13,'Battle of Down':13,"Battle of Dysert O'Dea":14,'Remonstrance of the Irish Chiefs':14,'Magna Carta Hiberniae':13,'Baginbun Head':12,'Bannow':12,'Tintern Abbey (County Wexford)':13,'Dunbrody Abbey':12,'Duiske Abbey':13,'Hore Abbey':13,'Corcomroe Abbey':12,'Grey Abbey':12,'Quin Abbey':15,'Muckross Abbey':15,'Ross Errilly Friary':15,'Kells Priory':12,'Athassel Priory':12,'Black Abbey':13,'Ennis Friary':13,'Sligo Abbey':13,"St. Canice's Cathedral":13,'Dunluce Castle':None,'Topographia Hibernica':12,'Expugnatio Hibernica':12}
DROPS={'Anglo-Norman invasion of Ireland','Battle of Moiry Pass','Sack of Athenry','Dublin','Waterford','Wexford','Galway','Kilkenny','Drogheda','Clonmacnoise','Annals of the Four Masters','Book of Leinster','Leabhar na nGenealach',"Book of the O'Conor Don",'Dunvegan Cup','Lough Kinale Book-Shrine','Ardagh Chalice','Mellifont Abbey','Bective Abbey','Boyle Abbey','Monasteranenagh Abbey','Inislounaght Abbey','Baltinglass Abbey','Christ Church Cathedral, Dublin',"Reginald's Tower",'Battle of Móin Mhór'}
def century(t,o,e):
    if t in CFORCE: return ORD.get(CFORCE[t])
    for pid in ('P585','P571'):
        if e.get(pid):
            y,pr=wd(e[pid][0])
            if y and pr>=7: return cen_of_year(y) if 1169<=y<=1534 else 'out'
    for c in cats.get(t,[]):
        m=re.match(r'Christian monasteries established in the (\d+)th century',c)
        if m and int(m.group(1)) in (13,14,15): return ORD[int(m.group(1))]
    s=(o.get('desc') or '')+' '+(o.get('x') or '')
    m=re.search(r'\((\d{4})\)$',t) or re.search(r'\b(?:founded|established|built|fought|took place|dating|dates?|written|made|created|compiled|erected|constructed|completed|begun)[^.]{0,70}?\b(1\d{3})\b',s)
    if m:
        y=int(m.group(1))
        if 1000<y<1900: return cen_of_year(y) if 1169<=y<=1534 else 'out'
    m=re.search(r'\b(13|14|15)th[- ]century',s) or re.search(r'\b(thirteenth|fourteenth|fifteenth)[- ]century',s,re.I)
    if m:
        v=m.group(1).lower(); return ORD.get({'thirteenth':13,'fourteenth':14,'fifteenth':15}.get(v) or int(v))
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
    irish=inirl or bool(re.search(r'Ireland|Irish|County [A-Z]|Dublin',desc))
    cen=century(t,o,e); ty=None
    if t in TOWNS or any('Town walls' in c for c in cs):
        if inirl: ty='walled town'
        else: continue
    elif t in LAW: ty='law or treaty'
    elif t in LAND: ty='landing place'
    elif t in MS: ty='manuscript or text'
    elif t in OBJ: ty='treasure'
    elif re.match(r'^(Second |First )?(Battle|Siege|Sack|Burning) of ',t) or any('Battles involving' in c for c in cs):
        if (irish or hand) and cen and cen!='out': ty='battle'
        else: dropped.append(t); continue
    elif re.search(r'\bCastle\b|Castleroche|Dunamase|Tower house',head):
        if inirl and (hand or (cen and cen!='out')): ty='castle'
        else: continue
    elif re.search(r'Abbey|Friary|Priory|Monastery|Nunnery|Convent',t) or any('monasteries' in c for c in cs):
        if inirl and (hand or (cen and cen!='out')): ty='abbey or friary'
        else: dropped.append(t); continue
    elif re.search(r'Cathedral|Church|Collegiate',t):
        if inirl and (hand or (cen and cen!='out')): ty='church or cathedral'
        else: continue
    elif any(c=='Norman architecture in Ireland' for c in cs) and inirl and cen!='out': ty='castle' if re.search(r'castle|motte|keep',head,re.I) else 'Norman building'
    else: continue
    if cen=='out': cen=None
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    co=m.group(1) if m else ''
    if co=='Derry': co='Londonderry'
    if re.search(r'Dublin',t) and not co: co='Dublin'
    if ty in('manuscript or text','treasure','law or treaty'): co=''
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\((\d+|Ireland|on certification of acts)\)$','',t),'w':t,'ty':ty}
    if cen: s['p']=cen; s['pk']={'battle':'Fought','manuscript or text':'Made','treasure':'Made','law or treaty':'Date','castle':'Built','abbey or friary':'Founded','church or cathedral':'Built','landing place':'Landing'}.get(ty,'Century')
    if co: s['co']=co
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None and inirl and ty not in('manuscript or text','treasure','law or treaty'): s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag|coat of arms',o['img']): s['img']=o['img']
    sites.append(s)
seen=set(); out=[]
for s in sorted(sites,key=lambda s:s['n']):
    if s['id'] in seen: continue
    seen.add(s['id']); out.append(s)
os.makedirs('site/data/normans',exist_ok=True)
W=lambda n,v: json.dump(v,open('site/data/normans/%s.json'%n,'w'),ensure_ascii=False,separators=(',',':'))
W('events',events); W('people',PL); W('sites',out)
from collections import Counter
print('events',len(events),sorted(Counter(e['c'] for e in events).items()),'with people',sum(1 for e in events if e.get('p')))
print('people',len(PL),sorted(Counter(p['c'] for p in PL).items()),Counter(r for p in PL for r in p.get('r',[])).most_common(),'img',sum(1 for p in PL if 'img' in p),'dibid',sum(1 for p in PL if 'dibid' in p),'dib',sum(1 for p in PL if 'dib' in p))
print('sites',len(out),'mapped',sum(1 for s in out if 'lat' in s),Counter(s['ty'] for s in out).most_common(),Counter(s.get('p') for s in out).most_common())
print('top people',[p['w'] for p in PL[:16]])
print('sites:',[s['w']+('*' if 'p' not in s else '') for s in out])
print('dropped',sorted(dropped)[:60])

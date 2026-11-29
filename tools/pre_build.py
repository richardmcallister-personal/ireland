"""Prehistory era: info.json + extra.json (+ wd.json when present) -> site/data/prehistory/sites.json. Prints a report."""
import json, re, os
D='tools/data/prehistory/'
info=json.load(open(D+'info.json')); P=json.load(open(D+'pages.json'))['pages']
ex=json.load(open(D+'extra.json'))['p']
for t,o in ex.items(): info.setdefault(t,o)
FORCE={'Lough Gur':'settlement','Mount Gabriel':'mine','Ross Island, Killarney':'mine','Slieve Gullion':'passage tomb','Tievebulliagh':'quarry','Boora Bog':'settlement',
 "Ferriter's Cove":'settlement','Alice and Gwendoline Cave':'cave','Céide Fields':'field system','Corlea Trackway':'trackway',"Black Pig's Dyke":'earthwork','Dorsey, County Armagh':'earthwork',
 'Drumanagh':'promontory fort','Loughnashade':'find spot','Golden Bog of Cullen':'find spot','Kilclooney More':'portal tomb',"Giant's Ring":'henge','Monknewtown':'henge','Brú na Bóinne':'passage tomb',
 'Mooghaun':'hillfort','Dunbeg Fort':'promontory fort','Freestone Hill':'hillfort','Baltinglass hillfort complex':'hillfort',"Haughey's Fort":'hillfort',"King's Stables":'ritual pool',
 'Beaghmore':'stone circle','Aughlish':'stone circle','Corick':'stone circle','Drumskinny':'stone circle','Ballygroll Prehistoric Landscape':'landscape','Hill of Tara':'royal site','Navan Fort':'royal site',
 'Rathcroghan':'royal site','Dún Ailinne':'royal site','Hill of Uisneach':'royal site','Hill of Ward':'royal site','Mount Sandel Mesolithic site':'settlement','Belderrig (archaeological site)':'settlement',
 'Knowth':'passage tomb','Dowth':'passage tomb','Newgrange':'passage tomb','Carrowmore':'passage tomb','Loughcrew':'passage tomb','Carrowkeel Megalithic Cemetery':'passage tomb','Slieve na Calliagh':'passage tomb',
 'Mound of the Hostages':'passage tomb','Listoghil':'passage tomb','Miosgán Meadhbha':'passage tomb','Dún Aonghasa':'hillfort','Dún Dúchathair':'promontory fort','Grianan of Aileach':'hillfort','Rathgall Hillfort':'hillfort',
 'Cliadh Dubh':'earthwork','Knockans':'earthwork','Carnfree':'mound','Newgrange cursus':'cursus','Lia Fáil':'standing stones','Turoe Stone':'carved stone','Castlestrange Stone':'carved stone','Killycluggin Stone':'carved stone',
 'Clonfinlough Stone':'rock art','Broighter Gold':'hoard','Comerford Crown':'artefact','Corraghy Heads':'artefact','Rath Meave':'henge','Lurgan Canoe':'artefact','Ardgroom':'stone circle','Glantane East':'stone circle','Knocknakilla':'stone circle','Carrigagulla':'stone circle','Bohonagh':'stone circle'}
PERF={'Boora Bog':'Mesolithic',"Ferriter's Cove":'Mesolithic','Belderrig (archaeological site)':'Mesolithic','Lough Gur':'Neolithic','Mount Gabriel':'Bronze Age','Ross Island, Killarney':'Bronze Age','Tievebulliagh':'Neolithic','Dún Aonghasa':'Bronze Age','Mooghaun':'Bronze Age'}
DROP={'Ardagh Hoard','Legananny','Knocknarea','Knockroe','Ashleypark','Ardcroney','Rock of Cashel','Bruree','Tullyhogue Fort','Reask','Lough Scur',"O'Brien's Castle (Inisheer)",'Knockdrum Stone Fort','Craggaunowen','Bog body','Cruciform passage grave'}
EXC=r'medieval|mediaeval|century|monaster|priory|castle|tower house|church|oratory|crozier|shrine|brooch|chalice|plaque|Viking|museum|ringfort|Christian|psalter|crannog|crannóg|England|Scotland|Denmark|Germany|German|Sweden|Netherlands|Finland|Czech|Prussia|Shetland|Bavaria|Saxony|tribe|population group|kingdom|hypothes|mytholog|legend|database|publication|organisation|archaeologist|company|Type of|type of|category|Index of|Period|Topics referred|village|Village|Townland in|townland in|Georgian|residence|Chinese|Roman infants|cloth'
TYPES=[('passage tomb',r'passage (tomb|grave)'),('court tomb',r'court (tomb|cairn)'),('portal tomb',r'dolmen|portal tomb'),('wedge tomb',r'wedge'),
 ('stone circle',r'stone circle'),('standing stones',r'standing stone|stone row|menhir|longstone'),('promontory fort',r'promontory fort'),('hillfort',r'hill ?fort'),
 ('bog body',r'bog body'),('hoard',r'hoard'),('henge',r'\bhenge'),('cairn or barrow',r'cairn|barrow|burial mound|tumulus|burial site|\bcist\b|megalithic tomb|megalithic monument|megalithic|\btombs?\b'),
 ('artefact',r'gorget|lunula|trumpet|idol|flesh-hook|horns|crown|gold artefacts|bronze bowl|wooden shield|carved stone head|stone heads|stone idols|canoe|\bdisc\b')]
CAT=[('Dolmens','portal tomb'),('Stone circles','stone circle'),('Hillforts','hillfort')]
PER=[('Mesolithic',r'mesolithic'),('Neolithic',r'neolithic|stone age'),('Bronze Age',r'bronze[- ]age|copper age|chalcolithic|beaker'),('Iron Age',r'iron[- ]age|la tène|la tene|celtic')]
TYP={'passage tomb':'Neolithic','court tomb':'Neolithic','portal tomb':'Neolithic','wedge tomb':'Bronze Age','stone circle':'Bronze Age','standing stones':'Bronze Age','henge':'Neolithic','cursus':'Neolithic',
 'royal site':'Iron Age','trackway':'Iron Age','promontory fort':'Iron Age','field system':'Neolithic','carved stone':'Iron Age','earthwork':'Iron Age'}
out=[]; dropped=[]
for t,o in info.items():
    if o.get('dis') or t in DROP: continue
    desc=o.get('desc') or ''; x=o.get('x') or ''; head=t+' '+desc; cats=P.get(t,[])
    ty=FORCE.get(t)
    if not ty:
        if re.search(EXC,head): dropped.append(t); continue
        for name,rx in TYPES:
            if re.search(rx,head,re.I): ty=name; break
        if not ty:
            for k,name in CAT:
                if any(k in c for c in cats): ty=name; break
        if not ty:
            for name,rx in TYPES[:8]:
                if re.search(rx,x,re.I): ty=name; break
    if not ty: dropped.append(t); continue
    blob=head+' '+x
    if t not in FORCE and ty in('bog body','hoard','artefact') and not re.search(r'Ireland|Irish|County',desc+' '+x[:200]): dropped.append(t); continue
    lat,lon=o.get('lat'),o.get('lon')
    if lat is not None and not (51.3<=lat<=55.5 and -10.7<=lon<=-5.3):
        if ty in('bog body','hoard','artefact'): lat=lon=None
        else: dropped.append(t); continue
    if lat is None and ty not in('bog body','hoard','artefact') and t not in FORCE and not re.search(r'Ireland|Irish|County',desc): dropped.append(t); continue
    per=None; pt=False
    for name,rx in PER:
        if re.search(rx,head,re.I): per=name; break
    if not per:
        for name,rx in PER[:3]:
            if re.search(rx,x[:300],re.I): per=name; break
    if t in PERF: per=PERF[t]; pt=False
    if not per and ty in TYP: per=TYP[ty]; pt=True
    m=re.search(r'County ([A-Z][a-zé]+)',desc) or re.search(r'County ([A-Z][a-zé]+)',x)
    if not m:
        m2=re.search(r'\b(Cork|Kerry|Sligo|Meath|Carlow|Clare|Mayo|Galway|Donegal|Roscommon|Wicklow|Kildare|Offaly|Tipperary|Limerick|Louth|Waterford|Kilkenny|Cavan|Tyrone|Antrim|Down|Armagh|Fermanagh|Londonderry|Derry|Dublin|Wexford|Leitrim|Longford|Westmeath|Laois|Monaghan)\b',desc+' '+x[:250])
        co=m2.group(1) if m2 else ''
    else: co=m.group(1)
    if co=='Derry': co='Londonderry'
    s={'id':o.get('q') or re.sub(r'\W+','-',t.lower()),'n':re.sub(r'\s*\((archaeological site)\)$','',t),'w':t,'ty':ty}
    if per: s['p']=per
    if pt: s['pt']=1
    if co: s['co']=co
    if desc: s['desc']=desc[0].upper()+desc[1:]
    if lat is not None: s['lat']=round(lat,4); s['lon']=round(lon,4)
    if o.get('img') and not re.search(r'(?i)map|location|locator|\.svg$|logo|flag',o['img']): s['img']=o['img']
    out.append(s)
out.sort(key=lambda s:s['n'])
os.makedirs('site/data/prehistory',exist_ok=True)
json.dump(out,open('site/data/prehistory/sites.json','w'),ensure_ascii=False,separators=(',',':'))
from collections import Counter
print(len(out),'sites; mapped',sum(1 for s in out if 'lat' in s),'img',sum(1 for s in out if 'img' in s),'county',sum(1 for s in out if 'co' in s))
print(Counter(s['ty'] for s in out).most_common()); print(Counter(s.get('p') for s in out).most_common())
print('no county:',[s['n'] for s in out if 'co' not in s])
print('DROPPED:',sorted(dropped))

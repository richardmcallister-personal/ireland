"""Early Christian era (400–795): category crawl + hand list -> page details and Wikidata dates.
Writes tools/data/early-christian/pages.json, info.json, ent.json. Shared cache in tools/data/cache."""
import json, os, re, sys, hashlib, urllib.parse, time
sys.path.insert(0,'tools')
from wd import get
from cats import members
D='tools/data/early-christian/'
ROOTS={'5th-century Irish people':2,'6th-century Irish people':2,'7th-century Irish people':2,'8th-century Irish people':2,'Medieval Irish saints':1,
 'Christian monasteries established in the 5th century':0,'Christian monasteries established in the 6th century':0,'Christian monasteries established in the 7th century':0,'Christian monasteries established in the 8th century':0,
 'Christian monasteries in Northern Ireland':0,'Ogham inscriptions':0,'Hiberno-Saxon manuscripts':0,'Irish manuscripts':0,'Cumdachs':0,'Crannogs in Ireland':0,
 '5th century in Ireland':1,'6th century in Ireland':1,'7th century in Ireland':1,'8th century in Ireland':1}
pages={}; cats={}
def walk(c,depth,root):
    if c in cats: return
    cats[c]=root
    for t in members(c,'page'): pages.setdefault(t,[]).append(c)
    if depth>0:
        for s in members(c,'subcat'):
            s=s.split(':',1)[1]
            if re.search(r'9th|10th|11th|12th|13th|14th|15th|16th|fiction|Cultural depictions',s): continue
            walk(s,depth-1,root)
for r,d in ROOTS.items(): walk(r,d,r); print(r,len(pages),flush=True)
extra=json.load(open(D+'extra_titles.json'))
for t in extra: pages.setdefault(t,[]).append('hand list')
json.dump({'pages':pages,'cats':cats},open(D+'pages.json','w'),ensure_ascii=False,indent=0)
C='tools/data/cache/'
def cached(key,fn):
    f=C+hashlib.md5(key.encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))
    r=fn(); json.dump(r,open(f,'w')); return r
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
titles=sorted(t for t in pages if not re.match(r'^(List of|Timeline of|Template:|Category:|Outline of|\d+s? in Ireland|\d+(th|st|nd|rd) century in Ireland)',t))
info={}; red={}
for i in range(0,len(titles),40):
    ch=titles[i:i+40]
    def f(ch=ch):
        out={'p':{},'r':{}}; cont=''
        while True:
            d=get(WP+'action=query&redirects=1&prop=pageprops|description|coordinates|pageimages|extracts&ppprop=wikibase_item|disambiguation&coprimary=all&colimit=max&piprop=name&pilimit=50&exintro=1&explaintext=1&exsentences=2&exlimit=20&titles='+urllib.parse.quote('|'.join(ch))+cont)
            for r in d['query'].get('redirects',[]): out['r'][r['from']]=r['to']
            for p in d['query']['pages']:
                if p.get('missing'): continue
                o=out['p'].setdefault(p['title'],{})
                if 'pageprops' in p: o['q']=p['pageprops'].get('wikibase_item'); o['dis']='disambiguation' in p['pageprops']
                if 'description' in p: o['desc']=p['description']
                if 'coordinates' in p: o['lat']=p['coordinates'][0]['lat']; o['lon']=p['coordinates'][0]['lon']
                if 'pageimage' in p: o['img']=p['pageimage']
                if p.get('extract'): o['x']=p['extract']
            if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
            else: return out
    r=cached('ecinfo:'+'|'.join(ch),f); info.update(r['p']); red.update(r['r']); print('info',len(info),flush=True)
json.dump({'p':info,'r':red},open(D+'info.json','w'),ensure_ascii=False,indent=0)
qids=sorted({o['q'] for o in info.values() if o.get('q')}); ent={}
for i in range(0,len(qids),50):
    ch=qids[i:i+50]
    def f(ch=ch):
        for k in range(8):
            d=get('https://www.wikidata.org/w/api.php?format=json&action=wbgetentities&props=claims&ids='+'|'.join(ch))
            if 'entities' in d: break
            time.sleep(20)
        out={}
        for q,e in d['entities'].items():
            c=e.get('claims',{}); o={}
            for pid in ('P31','P569','P570','P571','P841','P21'):
                vals=[]
                for s in c.get(pid,[]):
                    if s.get('rank')=='deprecated': continue
                    dv=s['mainsnak'].get('datavalue')
                    if not dv: continue
                    v=dv['value']
                    if dv['type']=='time': vals.append([v['time'],v['precision']])
                    elif dv['type']=='wikibase-entityid': vals.append(v['id'])
                if vals: o[pid]=vals
            out[q]=o
        return out
    ent.update(cached('ecent:'+'|'.join(ch),f)); print('ent',len(ent),flush=True)
json.dump(ent,open(D+'ent.json','w'),ensure_ascii=False,indent=0)
print('done',len(pages),len(info),len(ent))

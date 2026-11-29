"""Prehistory era: crawl Wikipedia categories, then page details (description, coordinates, lead image, Wikidata id).
Writes tools/data/prehistory/pages.json and info.json. Uses the shared cache in tools/data/cache."""
import json, os, re, sys, hashlib, urllib.parse
sys.path.insert(0,'tools')
from wd import get
from cats import members
ROOTS={'Prehistoric Ireland':2,'Megalithic monuments in Ireland':2,'Megalithic monuments in Northern Ireland':2,'Prehistoric sites in Ireland':2,
 'Prehistoric sites in Northern Ireland':2,'Stone circles in Ireland':1,'Stone circles in Northern Ireland':0,'Dolmens in Ireland':1,'Dolmens in Northern Ireland':0,
 'Royal sites of Ireland':0,'Hillforts in Ireland':0,'Bronze Age Ireland':0,'Bog bodies':0,'Treasure troves in Ireland':1,'Archaeological discoveries in Ireland':0}
SKIP=('mytholog','Mythological','Lebor','legend','Cycle','fiction','people','kings','High Kings','tribes','Ogham','Language','language','Medieval','medieval')
pages={}; cats={}
def walk(c,depth,root):
    if c in cats: return
    cats[c]=root
    for t in members(c,'page'): pages.setdefault(t,[]).append(c)
    if depth>0:
        for s in members(c,'subcat'):
            s=s.split(':',1)[1]
            if any(k in s for k in SKIP): continue
            walk(s,depth-1,root)
for r,d in ROOTS.items(): walk(r,d,r); print(r,len(pages),flush=True)
json.dump({'pages':pages,'cats':cats},open('tools/data/prehistory/pages.json','w'),ensure_ascii=False,indent=0)
C='tools/data/cache/'
def cached(key,fn):
    f=C+hashlib.md5(key.encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))
    r=fn(); json.dump(r,open(f,'w')); return r
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
titles=sorted(t for t in pages if not re.match(r'^(List of|Timeline of|Template:|Category:|Outline of)',t))
info={}
for i in range(0,len(titles),40):
    ch=titles[i:i+40]
    def f(ch=ch):
        out={}; cont=''
        while True:
            d=get(WP+'action=query&redirects=1&prop=pageprops|description|coordinates|pageimages|extracts&ppprop=wikibase_item|disambiguation&coprimary=all&colimit=max&piprop=name&pilimit=50&exintro=1&explaintext=1&exsentences=2&exlimit=20&titles='+urllib.parse.quote('|'.join(ch))+cont)
            for p in d['query']['pages']:
                if p.get('missing'): continue
                o=out.setdefault(p['title'],{})
                if 'pageprops' in p: o['q']=p['pageprops'].get('wikibase_item'); o['dis']='disambiguation' in p['pageprops']
                if 'description' in p: o['desc']=p['description']
                if 'coordinates' in p: o['lat']=p['coordinates'][0]['lat']; o['lon']=p['coordinates'][0]['lon']
                if 'pageimage' in p: o['img']=p['pageimage']
                if p.get('extract'): o['x']=p['extract']
            if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
            else: return out
    info.update(cached('preinfo:'+'|'.join(ch),f)); print('info',len(info),flush=True)
json.dump(info,open('tools/data/prehistory/info.json','w'),ensure_ascii=False,indent=0)
from collections import Counter
print(Counter(cats.values())); print(sorted(cats))

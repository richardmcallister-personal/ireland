"""Add hand-picked titles to an era's info.json and ent.json without re-reading the whole crawl.
Usage: python3 tools/late_extra.py <era> "Title" "Title" ...  (titles are also appended to extra_titles.json)."""
import json, sys, urllib.parse
sys.path.insert(0,'tools')
from wd import get
E=sys.argv[1]; D='tools/data/%s/'%E; T=sys.argv[2:]
I=json.load(open(D+'info.json')); ent=json.load(open(D+'ent.json')); P=json.load(open(D+'pages.json')); X=json.load(open(D+'extra_titles.json'))
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
new=[]; pages=[]
for i in range(0,len(T),20):
    cont=''
    while True:
        d=get(WP+'action=query&redirects=1&prop=pageprops|description|coordinates|pageimages|extracts&ppprop=wikibase_item|disambiguation&coprimary=all&colimit=max&piprop=name&pilimit=50&exintro=1&explaintext=1&exsentences=2&exlimit=20&titles='+urllib.parse.quote('|'.join(T[i:i+20]))+cont)
        for r in d['query'].get('redirects',[]): I['r'][r['from']]=r['to']
        pages+=d['query']['pages']
        if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
        else: break
merged={}
for p in pages:
    m=merged.setdefault(p['title'],{}); m.update({k:v for k,v in p.items() if v not in (None,'')})
for p in merged.values():
    if p.get('missing'): print('missing',p['title']); continue
    o=I['p'].setdefault(p['title'],{})
    if 'pageprops' in p: o['q']=p['pageprops'].get('wikibase_item'); o['dis']='disambiguation' in p['pageprops']
    if 'description' in p: o['desc']=p['description']
    if 'coordinates' in p: o['lat']=p['coordinates'][0]['lat']; o['lon']=p['coordinates'][0]['lon']
    if 'pageimage' in p: o['img']=p['pageimage']
    if p.get('extract'): o['x']=p['extract']
    if o.get('q'): new.append(o['q'])
    P['pages'].setdefault(p['title'],[]).append('hand list')
new=sorted(set(new))
for j in range(0,len(new),40):
    d=get('https://www.wikidata.org/w/api.php?format=json&action=wbgetentities&props=claims&ids='+'|'.join(new[j:j+40]))
    for q,e in d['entities'].items():
        c=e.get('claims',{}); o={}
        for pid in ('P31','P569','P570','P571','P585','P6829','P21'):
            vals=[]
            for s in c.get(pid,[]):
                if s.get('rank')=='deprecated': continue
                dv=s['mainsnak'].get('datavalue')
                if not dv: continue
                v=dv['value']
                if dv['type']=='time': vals.append([v['time'],v['precision']])
                elif dv['type']=='wikibase-entityid': vals.append(v['id'])
                elif dv['type']=='string': vals.append(v)
            if vals: o[pid]=vals
        ent[q]=o
for t in T:
    if t not in X: X.append(t)
json.dump(I,open(D+'info.json','w'),ensure_ascii=False,indent=0); json.dump(ent,open(D+'ent.json','w'),ensure_ascii=False,indent=0)
json.dump(P,open(D+'pages.json','w'),ensure_ascii=False,indent=0); json.dump(X,open(D+'extra_titles.json','w'),ensure_ascii=False,indent=0)
print('added',len(new))

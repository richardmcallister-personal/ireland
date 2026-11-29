"""pages.json -> site/data/events.json + people.json. Caches every API response under tools/data/cache."""
import json, os, re, sys, hashlib, urllib.parse
sys.path.insert(0,'tools')
from wd import get
C='tools/data/cache/'
def cached(key, fn):
    f=C+hashlib.md5(key.encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))
    r=fn(); json.dump(r,open(f,'w')); return r
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
WD='https://www.wikidata.org/w/api.php?format=json&'
P=json.load(open('tools/data/pages.json'))['pages']
anch=json.load(open('tools/data/anchors.json'))
titles=sorted(set(P)|{a['w'] for a in anch})
titles=[t for t in titles if not re.match(r'^(List of|Timeline of|Outline of|Template:|Category:|Index of|Bibliography)',t)]
def chunks(l,n):
    for i in range(0,len(l),n): yield l[i:i+n]
info={}
for ch in chunks(titles,50):
    def f(ch=ch):
        out={}; cont=''
        while True:
            d=get(WP+'action=query&redirects=1&prop=pageprops|description|coordinates&ppprop=wikibase_item|disambiguation&colimit=max&titles='+urllib.parse.quote('|'.join(ch))+cont)
            red={r['to']:r['from'] for r in d['query'].get('redirects',[])}
            for p in d['query']['pages']:
                if p.get('missing'): continue
                o=out.setdefault(p['title'],{'from':red.get(p['title'])})
                if 'pageprops' in p: o.update(q=p['pageprops'].get('wikibase_item'), dis='disambiguation' in p['pageprops'])
                if 'description' in p: o['desc']=p['description']
                if 'coordinates' in p: o['lat']=p['coordinates'][0]['lat']; o['lon']=p['coordinates'][0]['lon']
            if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
            else: return out
    info.update(cached('info2:'+'|'.join(ch), f))
print('info',len(info),flush=True)
# map anchor/category titles through redirects
canon={}
for t,o in info.items():
    canon[t]=t
    if o.get('from'): canon[o['from']]=t
qids=sorted({o['q'] for o in info.values() if o.get('q')})
ent={}
for ch in chunks(qids,50):
    def f(ch=ch):
        d=get(WD+'action=wbgetentities&props=claims&ids='+'|'.join(ch))
        out={}
        for q,e in d['entities'].items():
            c=e.get('claims',{}); o={}
            for pid in ('P31','P585','P580','P582','P569','P570','P6829','P625','P18','P19','P21'):
                vals=[]
                for s in c.get(pid,[]):
                    if s.get('rank')=='deprecated': continue
                    dv=s['mainsnak'].get('datavalue')
                    if not dv: continue
                    v=dv['value']
                    if dv['type']=='time': vals.append([v['time'],v['precision']])
                    elif dv['type']=='wikibase-entityid': vals.append(v['id'])
                    elif dv['type']=='globecoordinate': vals.append([v['latitude'],v['longitude']])
                    else: vals.append(v)
                if vals: o[pid]=vals
            out[q]=o
        return out
    ent.update(cached('ent:'+'|'.join(ch), f))
print('ent',len(ent),flush=True)
def wdate(v):
    t,prec=v; m=re.match(r'\+(\d{4})-(\d\d)-(\d\d)',t)
    if not m: return None
    y,mo,d=m.groups()
    return y if prec<=9 else y+'-'+mo if prec==10 else y+'-'+mo+'-'+d
people=[t for t,o in info.items() if 'Q5' in ent.get(o.get('q'),{}).get('P31',[])]
others=[t for t,o in info.items() if t not in set(people) and not o.get('dis')]
# intro extracts for non-people (date fallback + short text)
ext={}
for ch in chunks(sorted(others),20):
    def f(ch=ch):
        d=get(WP+'action=query&redirects=1&prop=extracts&exintro=1&explaintext=1&exsentences=3&exlimit=20&titles='+urllib.parse.quote('|'.join(ch)))
        return {p['title']:p.get('extract','') for p in d['query']['pages']}
    ext.update(cached('ext:'+'|'.join(ch), f))
print('ext',len(ext),flush=True)
# links from event pages to people
links={}
pset=set(people)
for ch in chunks(sorted(others),50):
    def f(ch=ch):
        out={}; cont=''
        while True:
            d=get(WP+'action=query&redirects=1&prop=links&plnamespace=0&pllimit=max&titles='+urllib.parse.quote('|'.join(ch))+cont)
            for p in d['query']['pages']:
                out.setdefault(p['title'],[]).extend(l['title'] for l in p.get('links',[]))
            if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
            else: return out
    links.update(cached('links:'+'|'.join(ch), f))
print('links',len(links),flush=True)
json.dump({'info':info,'ent':ent,'ext':ext,'links':links,'canon':canon,'people':people,'others':others}, open('tools/data/gathered.json','w'))

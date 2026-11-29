"""Fetch wikitext of '<year> in Ireland' pages and coordinates for event articles. Cached under tools/data."""
import json, os, sys, urllib.parse
sys.path.insert(0,'tools')
from wd import get
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
f='tools/data/years.json'
Y=json.load(open(f)) if os.path.exists(f) else {}
for y in range(1912,1924):
    t='%d in Ireland'%y
    if t in Y: continue
    d=get(WP+'action=parse&prop=wikitext&page='+urllib.parse.quote(t))
    Y[t]=d['parse']['wikitext']; json.dump(Y,open(f,'w')); print(t,len(Y[t]),flush=True)
f2='tools/data/coords.json'
Cc=json.load(open(f2)) if os.path.exists(f2) else {}
G=json.load(open('tools/data/gathered.json'))
YL=json.load(open('tools/data/yearlinks.json')) if os.path.exists('tools/data/yearlinks.json') else []
ts=[t for t in G['others']+YL+['Ballyseedy','Ballyseedy massacre','Ballyseedy Massacre'] if t not in Cc]
for i in range(0,len(ts),50):
    ch=ts[i:i+50]; cont=''
    while True:
        d=get(WP+'action=query&redirects=1&prop=coordinates&coprimary=all&colimit=max&titles='+urllib.parse.quote('|'.join(ch))+cont)
        for p in d['query']['pages']:
            c=p.get('coordinates')
            Cc.setdefault(p['title'], [c[0]['lat'],c[0]['lon']] if c else None)
        if 'continue' in d: cont=''.join('&%s=%s'%(k,urllib.parse.quote(str(v))) for k,v in d['continue'].items())
        else: break
    for t in ch: Cc.setdefault(t,None)
    json.dump(Cc,open(f2,'w')); print('coords',i,flush=True)
print(sum(1 for v in Cc.values() if v),'with coords')

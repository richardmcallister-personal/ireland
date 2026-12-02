"""Copy the conquest era pages to a new era, with that era's words. Run once per era; pages are then edited by hand."""
import os, sys, json
SRC='site/conquest/'
def make(c):
    for d in ['','timeline/','people/','person/','sites/','site/','map/','sources/']:
        t=open(SRC+d+'index.html').read()
        for a,b in c['rep'].get(d,[]):
            if a not in t: sys.exit('MISSING in %s: %s'%(d,a[:70]))
            t=t.replace(a,b)
        for a,b in c['rep']['*']: t=t.replace(a,b)
        for w in ('conquest','Conquest','1534','1691',"'cq"):
            if w in t: print('  left in',c['id'],d or 'index',':',w)
        os.makedirs('site/%s/%s'%(c['id'],d),exist_ok=True)
        open('site/%s/%s'%(c['id'],d)+'index.html','w').write(t)
cfgs=json.load(open(sys.argv[1]))
for c in cfgs: make(c); print('made',c['id'])

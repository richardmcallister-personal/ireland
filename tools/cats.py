import json, sys, urllib.parse
sys.path.insert(0,'tools')
from wd import get
API='https://en.wikipedia.org/w/api.php?format=json&'
def members(cat, typ):
    import os, hashlib
    os.makedirs('tools/data/cache', exist_ok=True)
    f='tools/data/cache/cat_'+hashlib.md5((cat+typ).encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))
    r=_members(cat, typ); json.dump(r, open(f,'w')); return r
def _members(cat, typ):
    out=[]; cont=''
    while True:
        d=get(API+'action=query&list=categorymembers&cmlimit=500&cmtype='+typ+'&cmtitle='+urllib.parse.quote('Category:'+cat)+cont)
        out+=[m['title'] for m in d['query']['categorymembers']]
        if 'continue' in d: cont='&cmcontinue='+urllib.parse.quote(d['continue']['cmcontinue'])
        else: return out
def walk(root, depth, seen, pages, skip=()):
    if root in seen or depth<0: return
    seen.add(root)
    for t in members(root,'page'): pages.setdefault(t, root)
    for c in members(root,'subcat'):
        c=c.split(':',1)[1]
        if any(s in c for s in skip): continue
        walk(c, depth-1, seen, pages, skip)
if __name__=='__main__':
    roots=sys.argv[1:]
    for r in roots:
        seen=set(); pages={}
        walk(r,1,seen,pages)
        print(r, len(pages), sorted(seen)[:40])

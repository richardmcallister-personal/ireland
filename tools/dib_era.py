"""Resolve Dictionary of Irish Biography IDs to their page URLs via the DOI resolver. Cache: tools/data/<era>/dib.json. Usage: python3 tools/dib_era.py <era>"""
import json, os, subprocess, time
import sys
E=sys.argv[1]; f='tools/data/%s/dib.json'%E
m=json.load(open(f)) if os.path.exists(f) else {}
pl=json.load(open('site/data/%s/people.json'%E))
todo=[p['dibid'] for p in pl if p.get('dibid') and p['dibid'] not in m]
for i,d in enumerate(todo):
    u=''
    for v in ('v1','v2','v3'):
        r=subprocess.run(['curl','-s','-m','30','-o','/dev/null','-w','%{http_code} %{redirect_url}','https://doi.org/10.3318/dib.%s.%s'%(d,v)],capture_output=True,text=True).stdout.split(' ',1)
        if r[0]=='302' and 'dib.ie/biography/' in r[1]: u=r[1].strip(); break
        time.sleep(0.2)
    m[d]=u
    if i%25==0: json.dump(m,open(f,'w'))
json.dump(m,open(f,'w'))
print('resolved',sum(1 for v in m.values() if v),'unresolved',sum(1 for v in m.values() if not v))

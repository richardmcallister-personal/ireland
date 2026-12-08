"""Two states era (1923–1968): category crawl + hand list -> page details and Wikidata dates.
Writes tools/data/early-christian/pages.json, info.json, ent.json. Shared cache in tools/data/cache."""
import json, os, re, sys, hashlib, urllib.parse, time
sys.path.insert(0,'tools')
from wd import get
from cats import members
D='tools/data/two-states/'
ROOTS={'Taoisigh of Ireland': 0, 'Presidents of Ireland': 0, 'Prime Ministers of Northern Ireland': 0, 'Governors of Northern Ireland': 0, 'Fianna Fáil politicians': 0, 'Fine Gael politicians': 0, 'Cumann na nGaedheal politicians': 0, 'Labour Party (Ireland) politicians': 0, 'Clann na Poblachta politicians': 0, 'Clann na Talmhan politicians': 0, 'Ulster Unionist Party politicians': 0, 'Nationalist Party (Ireland) politicians': 0, 'Northern Ireland Labour Party politicians': 0, 'Irish Republican Army (1922–1969) members': 0, 'Members of the Senate of Northern Ireland': 0, 'Members of the House of Commons of Northern Ireland': 0, 'Irish diplomats': 0, 'Ceann Comhairle': 0, 'Attorneys General of Ireland': 0, 'Ministers for Finance (Ireland)': 0, 'Ministers for Foreign Affairs (Ireland)': 0, 'Ministers for Justice (Ireland)': 0, 'Irish Catholic archbishops': 0, 'Church of Ireland archbishops': 0, 'Irish feminists': 0, 'Irish trade unionists': 0, 'The Emergency (Ireland)': 1, 'Irish Civil War': 0, 'Elections in Ireland': 0, 'Elections in Northern Ireland': 0, 'Political parties in Ireland': 0, 'Political parties in Northern Ireland': 0, 'Irish constitutional law': 0, 'Acts of the Oireachtas': 0, 'Acts of the Parliament of Northern Ireland': 0, 'Border campaign (Irish Republican Army)': 0}
pages={}; cats={}
def walk(c,depth,root):
    if c in cats: return
    cats[c]=root
    for t in members(c,'page'): pages.setdefault(t,[]).append(c)
    if depth>0:
        for s in members(c,'subcat'):
            s=s.split(':',1)[1]
            if re.search(r'\b[5-9]th-|1[0-8]th|21st|fiction|Cultural depictions|women writers|Members of|MPs|American|Scotland|England|in Canada|in the United States|Australia',s): continue
            walk(s,depth-1,root)
for r,d in ROOTS.items(): walk(r,d,r); print(r,len(pages),flush=True)
CENF=D+'centuries.json'; CENT=json.load(open(CENF)) if os.path.exists(CENF) else {}
yp=[]
for c_ in ('Years of the 20th century in Ireland','Years of the 20th century in Northern Ireland','1920s in Ireland','1930s in Ireland','1940s in Ireland','1950s in Ireland','1960s in Ireland','1920s in Northern Ireland','1930s in Northern Ireland','1940s in Northern Ireland','1950s in Northern Ireland','1960s in Northern Ireland'):
    for t in members(c_,'page'):
        m_=re.match(r'^(\d{4}) in (?:Ireland|Northern Ireland)$',t)
        if m_ and 1924<=int(m_.group(1))<=1967 and t not in yp: yp.append(t)
for y_ in range(1924,1968):
    for t in ('%d in Ireland'%y_,'%d in Northern Ireland'%y_):
        if t not in yp: yp.append(t)
print('year pages found',len(yp),flush=True)
todo=[t for t in yp if t not in CENT]
for i in range(0,len(todo),25):
    d=get('https://en.wikipedia.org/w/api.php?format=json&formatversion=2&action=query&prop=revisions&rvprop=content&rvslots=main&titles='+urllib.parse.quote('|'.join(todo[i:i+25])))
    for p in d['query']['pages']:
        if not p.get('missing'): CENT[p['title']]=p['revisions'][0]['slots']['main']['content']
    json.dump(CENT,open(CENF,'w'),ensure_ascii=False); print('year pages',len(CENT),flush=True)
extra=json.load(open(D+'extra_titles.json'))
for t in extra: pages.setdefault(t,[]).append('hand list')
json.dump({'pages':pages,'cats':cats},open(D+'pages.json','w'),ensure_ascii=False,indent=0)
C='tools/data/cache/'
def cached(key,fn):
    f=C+hashlib.md5(key.encode()).hexdigest()+'.json'
    if os.path.exists(f): return json.load(open(f))
    r=fn(); json.dump(r,open(f,'w')); return r
WP='https://en.wikipedia.org/w/api.php?format=json&formatversion=2&'
titles=sorted(t for t in pages if not re.match(r'^(List of|Timeline of|Template:|Category:|Outline of|\d+s? in (Northern )?Ireland|\d+(th|st|nd|rd) century in Ireland|.*election.*constituenc)',t))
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
    r=cached('tsinfo:'+'|'.join(ch),f); info.update(r['p']); red.update(r['r']); print('info',len(info),flush=True)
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
            out[q]=o
        return out
    ent.update(cached('tsent:'+'|'.join(ch),f)); print('ent',len(ent),flush=True)
json.dump(ent,open(D+'ent.json','w'),ensure_ascii=False,indent=0)
print('done',len(pages),len(info),len(ent))

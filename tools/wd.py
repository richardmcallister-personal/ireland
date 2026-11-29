import json, sys, time, subprocess, urllib.parse
UA = 'IrishHistorySiteBuild/0.1 (https://richardmcallister.app; postmaster@manutd.wiki)'
def get(url, tries=14):
    for i in range(tries):
        time.sleep(0.4)
        p = subprocess.run(['curl','-s','-m','90','-A',UA,'-H','Accept: application/json','-w','\n%{http_code}',url], capture_output=True, text=True)
        body, _, code = p.stdout.rpartition('\n')
        if code == '200':
            try: return json.loads(body)
            except Exception: pass
        if i == tries-1: raise RuntimeError('HTTP %s %s' % (code, url[:120]))
        time.sleep(min(45, 8*(i+1)))
def sparql(q):
    d = get('https://query.wikidata.org/sparql?format=json&query=' + urllib.parse.quote(q))
    return [{k: v['value'] for k, v in b.items()} for b in d['results']['bindings']]
def search(name):
    d = get('https://www.wikidata.org/w/api.php?action=wbsearchentities&format=json&language=en&limit=3&search=' + urllib.parse.quote(name))
    return [(x['id'], x.get('label'), x.get('description')) for x in d['search']]

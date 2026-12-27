"""Irish names for people, places and events: Wikidata's Irish label and Irish Wikipedia title for every Q id on the site.
Writes tools/data/i18n/wd_ga.json {Q: [label or '', gawiki title or '']}. Safe to stop and re-run: it carries on where it left off."""
import json, glob, os, re, subprocess, time, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = ROOT + '/tools/data/i18n/wd_ga.json'
UA = 'irish-history-build/1.0 (static site build script; python curl)'
def ids():
    s = set()
    for f in glob.glob(ROOT + '/site/data/*.json') + glob.glob(ROOT + '/site/data/*/*.json'):
        s |= set(re.findall(r'"(Q\d+)"', open(f).read()))
    return sorted(s, key=lambda q: int(q[1:]))
have = json.load(open(OUT)) if os.path.exists(OUT) else {}
todo = [q for q in ids() if q not in have]; print(len(todo), 'to fetch', flush=True)
wait = 5
while todo:
    b = todo[:120]
    q = 'SELECT ?q ?l ?a WHERE { VALUES ?q {' + ' '.join('wd:' + x for x in b) + '} {?q rdfs:label ?l FILTER(lang(?l)="ga")} UNION {?a schema:about ?q; schema:isPartOf <https://ga.wikipedia.org/>} }'
    p = subprocess.run(['curl', '-s', '-m', '90', '-A', UA, '-H', 'Accept: application/json', '-w', '\n%{http_code}', '--data-urlencode', 'query=' + q, 'https://query.wikidata.org/sparql'], capture_output=True, text=True)
    body, _, code = p.stdout.rpartition('\n')
    try: rows = json.loads(body)['results']['bindings'] if code == '200' else None
    except Exception: rows = None
    if rows is None:
        wait = min(60, wait * 2); print(code, 'wait', wait, flush=True); time.sleep(wait); continue
    wait = 5
    for x in b: have[x] = ['', '']
    for r in rows:
        h = have[r['q']['value'].rsplit('/', 1)[1]]
        if 'l' in r: h[0] = r['l']['value']
        if 'a' in r: h[1] = urllib.parse.unquote(r['a']['value'].rsplit('/wiki/', 1)[-1]).replace('_', ' ')
    todo = todo[120:]; json.dump(have, open(OUT, 'w'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
    print(len(todo), 'left', flush=True); time.sleep(2)

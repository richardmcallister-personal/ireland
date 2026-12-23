"""Build site/data/media.json: every film and sound clip on the site, from
tools/data/media/clips.tsv (YouTube uploads by the archives themselves),
tools/data/media/audio.tsv (Library of Congress / Internet Archive recordings, RTÉ links)
and each era's hand-written films.json (IFI and RTÉ links).

Item: {e: era id, y: sort year, d: date shown, t: caption, k: yt|ia|link, id, u, by, f: film|sound, ev: [event ids]}
Clips of 1912-1923 are matched to event pages by year and the match words in the tsv."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, 'site')
MD = os.path.join(ROOT, 'tools/data/media')

def tsv(name):
    out = []
    for line in open(os.path.join(MD, name), encoding='utf-8'):
        if not line.strip() or line.startswith('#'): continue
        out.append(line.rstrip('\n').split('\t'))
    return out

events = json.load(open(os.path.join(SITE, 'data/events.json')))
MONTHS = {m: i + 1 for i, m in enumerate('January February March April May June July August September October November December'.split())}

def match(year, d, words):
    """Best 1912-1923 event for a clip: same year, text holds a match word; prefer the month in the date shown."""
    ws = [w.strip().lower() for w in words.split(';') if w.strip() and w.strip() != '-']
    mon = next((MONTHS[m] for m in MONTHS if m in d), None)
    hits = []
    for e in events:
        if e['d'][:4] != str(year): continue
        text = (e['t'] + ' ' + (e.get('w') or '') + ' ' + (e.get('pl') or '')).lower()
        n = sum(1 for w in ws if w in text)
        if not n: continue
        em = int(e['d'][5:7]) if len(e['d']) >= 7 else 0
        hits.append((n, mon is not None and em == mon, e['id']))
    hits.sort(key=lambda h: (-h[0], not h[1]))
    if mon is not None: hits = [h for h in hits if h[1]] or hits[:0]
    return [h[2] for h in hits[:2]]

items = []
for era, y, d, t, k, i, by, words in tsv('clips.tsv'):
    it = dict(e=era, y=int(y), d=d, t=t, k=k, id=i, by=by, f='film')
    if era == '1912-1923': it['ev'] = match(y, d, words)
    items.append(it)
for era, y, d, t, k, i, by, words in tsv('audio.tsv'):
    it = dict(e=era, y=int(y), d=d, t=t, k=k, by=by, f='sound')
    if k == 'ia':
        ident, fn = i.split('|'); it['id'] = ident; it['file'] = fn
    else:
        it['u'] = i
    items.append(it)

# Hand-written link cards (IFI Archive Player, RTÉ Archives) kept from the era homes, minus ones now embedded.
have = {re.sub(r'\W', '', x['t'].lower()) for x in items}
for era in ('two-states', 'troubles'):
    p = os.path.join(SITE, 'data', era, 'films.json')
    if not os.path.exists(p): continue
    for f in json.load(open(p)):
        if 'million people' in f['t'].lower() and era == 'two-states': continue  # same film is embedded from British Pathé
        y = int(re.search(r'\d{4}', f['d']).group())
        items.append(dict(e=era, y=y, d=f['d'], t=f['t'], k='link', u=f['u'], by=f['by'], f='film', p=f.get('p', '')))

items.sort(key=lambda x: (x['y'], x['f'] != 'film'))
json.dump({'items': items}, open(os.path.join(SITE, 'data/media.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(len(items), 'items', dict(Counter(x['e'] for x in items)), dict(Counter(x['k'] for x in items)))
print('1912-1923 clips matched to events:', sum(1 for x in items if x.get('ev')), 'of', sum(1 for x in items if x['e'] == '1912-1923' and x['f'] == 'film'))

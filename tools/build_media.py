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
ALSO = set()
for row in tsv('clips.tsv'):
    era, y, d, t, k, i, by, words = row[:8]
    it = dict(e=era, y=int(y), d=d, t=t, k=k, id=i, by=by, f='film')
    if len(row) > 8 and row[8]:
        it['also'] = row[8]; ALSO.add(row[8].rstrip('/'))
    if era == '1912-1923': it['ev'] = match(y, d, words)
    items.append(it)
for era, y, d, t, k, i, by, words in tsv('audio.tsv'):
    if k == 'link' and i.rstrip('/') in ALSO: continue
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
        if f['u'].rstrip('/') in ALSO: continue
        y = int(re.search(r'\d{4}', f['d']).group())
        items.append(dict(e=era, y=y, d=f['d'], t=f['t'], k='link', u=f['u'], by=f['by'], f='film', p=f.get('p', '')))

# Link cards (RTÉ, IFI) can't show the archive's own stills: show a Wikipedia lead photo of the subject, labelled as such.
PHOTO = {'2rn': ['2RN', 'Douglas Hyde'], 'blueshirts': ['Blueshirts', 'Eoin O\'Duffy'], 'address-by-mr-de-valera': ['The Ireland That We Dreamed Of', 'Éamon de Valera'],
  'response-to-churchill': ['Éamon de Valera'], 'opening-night-presidents-address': ['Éamon de Valera'],
  'lemass-goes-to-stormont': ['Parliament Buildings (Northern Ireland)', 'Seán Lemass'], 'oneill-meets-lemass': ['Terence O\'Neill'],
  'coalisland-to-dungannon': ['Coalisland'], 'derry-civil-rights-demonstration': ['Northern Ireland civil rights movement', 'Derry'],
  'broadcast-by-an-taoiseach': ['Jack Lynch'], 'tallaght-eec-tree': ['Tallaght'], 'bobby-sands-campaign': ['Bobby Sands', 'HM Prison Maze'],
  'mary-robinson': ['Mary Robinson', 'Áras an Uachtaráin'], 'ira-announce-ceasefire': ['Northern Ireland peace process', 'Belfast'],
  'british-apology': ['Bloody Sunday Inquiry', 'Guildhall, Derry'], 'marriage-equality': ['Thirty-fourth Amendment of the Constitution of Ireland']}
for it in items:
    if it['k'] == 'link':
        for key, w in PHOTO.items():
            if key in it['u']: it['w'] = w; break
items.sort(key=lambda x: (x['y'], x['f'] != 'film'))
json.dump({'items': items}, open(os.path.join(SITE, 'data/media.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(len(items), 'items', dict(Counter(x['e'] for x in items)), dict(Counter(x['k'] for x in items)))
print('link cards:', sum(1 for x in items if x['k']=='link'), 'with photo', sum(1 for x in items if x.get('w')), '· paired', len(ALSO))
print('1912-1923 clips matched to events:', sum(1 for x in items if x.get('ev')), 'of', sum(1 for x in items if x['e'] == '1912-1923' and x['f'] == 'film'))

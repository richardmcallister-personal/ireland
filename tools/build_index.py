#!/usr/bin/env python3
"""Cross-era files built from every era's data (run after the era builders):
  site/data/otd/MM.json     On this day, one file per month: {"MM-DD": [[year, text, href, era, key], ...]}
  site/data/turning.json    every era's key dates in one list (Turning points page)
  site/data/search.json     compact index for the search box: people, places, key dates
  site/p/<Q>/index.html     one static page per person, joining every era they appear in
  site/pl/<Q>/index.html    one static page per place or record, joining every era
  site/sitemap.xml, site/robots.txt
"""
import json, os, re, shutil, html, glob
from collections import defaultdict

S = os.path.join(os.path.dirname(__file__), '..', 'site')
BASE = 'https://irishhistory.app/'
D = lambda *p: os.path.join(S, 'data', *p)
J = lambda p: json.load(open(p))
ERAS = J(D('eras.json'))['eras']
EB = {e['id']: e for e in ERAS}
ORDER = [e['id'] for e in ERAS]
MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
MI = {m: i + 1 for i, m in enumerate(MON)}
esc = lambda s: html.escape(str(s or ''), quote=True)


def opt(p):
    return J(p) if os.path.exists(p) else []


def day_of(s):
    """(month, day) from '1912-02-08', '3 February' or 'February 3'; None otherwise."""
    if not s: return None
    m = re.match(r'^\d{4}-(\d\d)-(\d\d)', s)
    if m: return int(m.group(1)), int(m.group(2))
    m = re.match(r'^(\d{1,2})\s+(' + '|'.join(MON) + r')\b', s)
    if m: return MI[m.group(2)], int(m.group(1))
    m = re.match(r'^(' + '|'.join(MON) + r')\s+(\d{1,2})\b', s)
    if m: return MI[m.group(1)], int(m.group(2))
    return None


# ---------- load every era ----------
data = {}
for e in ORDER:
    if e == '1912-1923':
        data[e] = {'events': J(D('events.json')), 'people': J(D('people.json')), 'sites': [], 'miles': [x for x in J(D('events.json')) if x.get('ds') == 'hand']}
    else:
        data[e] = {k: opt(D(e, f + '.json')) for k, f in (('events', 'events'), ('people', 'people'), ('sites', 'sites'), ('miles', 'milestones'))}


def era_person_href(e, pid):
    return ('person/?id=' if e == '1912-1923' else e + '/person/?id=') + pid


def era_site_href(e, sid):
    return e + '/site/?id=' + sid


def ev_href(e, ev):
    return 'event/?id=' + ev['id'] if e == '1912-1923' else e + '/timeline/'


def year_of(e, ev):
    return int(ev['d'][:4]) if e == '1912-1923' else ev.get('y')


# ---------- On this day, by month ----------
otd = defaultdict(lambda: defaultdict(list))
for e in ORDER:
    if e == 'prehistory': continue
    seen = set()
    for m in data[e]['miles']:
        dd = day_of(m.get('d'))
        if not dd: continue
        y = int(m['d'][:4]) if e == '1912-1923' else int(m['y'] // 1)
        href = ev_href(e, m) if e == '1912-1923' else e + '/'
        otd[dd[0]]['%02d-%02d' % dd].append([y, m['t'], href, e, 1])
        seen.add((y, dd))
    if e == '1912-1923':
        for ev in data[e]['events']:
            if ev.get('ds') == 'hand': continue
            dd = day_of(ev.get('d'))
            if dd: otd[dd[0]]['%02d-%02d' % dd].append([int(ev['d'][:4]), ev['t'], ev_href(e, ev), e, 0])
        continue
    for ev in data[e]['events']:
        dd = day_of(ev.get('d'))
        if not dd or (ev['y'], dd) in seen: continue
        otd[dd[0]]['%02d-%02d' % dd].append([ev['y'], ev['t'], e + '/timeline/', e, 0])
os.makedirs(D('otd'), exist_ok=True)
for mo in range(1, 13):
    days = {k: sorted(v, key=lambda r: (-r[4], r[0])) for k, v in sorted(otd[mo].items())}
    json.dump(days, open(D('otd', '%02d.json' % mo), 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------- people and places across eras ----------
people = {}
for e in ORDER:
    for p in data[e]['people']:
        q = p['id']
        x = people.setdefault(q, {'id': q, 'n': p['n'], 'w': p.get('w'), 'eras': [], 'r': [], 'desc': p.get('desc'), 'img': p.get('img'), 'dib': p.get('dib')})
        x['eras'].append(e)
        for r in p.get('r', []):
            if r not in x['r']: x['r'].append(r)
        for k in ('desc', 'img', 'dib', 'w'):
            if not x.get(k) and p.get(k): x[k] = p[k]
        if not x.get('life'):
            if p.get('life'): x['life'] = p['life']
            elif p.get('b') or p.get('dd'): x['life'] = (p.get('b') or '?')[:4] + '–' + (p.get('dd') or '')[:4]
places = {}
for e in ORDER:
    for s in data[e]['sites']:
        q = s['id']
        x = places.setdefault(q, {'id': q, 'n': s['n'], 'w': s.get('w'), 'eras': [], 'ty': s.get('ty'), 'desc': s.get('desc'), 'img': s.get('img')})
        x['eras'].append(e)
        for k in ('lat', 'lon', 'co', 'y', 'desc', 'img'):
            if x.get(k) is None and s.get(k) is not None: x[k] = s[k]

# which year entries link to each person, per era
mentions = defaultdict(lambda: defaultdict(list))
for e in ORDER:
    for ev in data[e]['events']:
        for q in ev.get('p', []) or []:
            mentions[q][e].append(ev)

# ---------- key dates, all eras ----------
turning = []
for e in ORDER:
    for m in data[e]['miles']:
        if e == '1912-1923':
            turning.append({'e': e, 'y': int(m['d'][:4]) + (int(m['d'][5:7]) - 1) / 12, 'd': m['d'], 't': m['t'], 'href': ev_href(e, m), 'k': 1})
            continue
        o = {'e': e, 'y': m['y'], 'd': m['d'], 't': m['t'], 'href': e + '/'}
        w = m.get('w')
        sid = next((s['id'] for s in data[e]['sites'] if s.get('w') == w), None)
        pid = next((p['id'] for p in data[e]['people'] if p.get('w') == w), None)
        if sid: o['href'] = 'pl/' + sid + '/'
        elif pid: o['href'] = 'p/' + pid + '/'
        elif w: o['wk'] = w
        if m.get('k'): o['k'] = 1
        if m.get('rg'): o['rg'] = m['rg']
        turning.append(o)


def nice_date(s):
    m = re.match(r'^(\d{4})-(\d\d)-(\d\d)$', s or '')
    return '%d %s %s' % (int(m.group(3)), MON[int(m.group(2)) - 1], m.group(1)) if m else s


for t in turning:
    if t['e'] == '1912-1923': t['d'] = nice_date(t['d'])
turning.sort(key=lambda t: t['y'])
json.dump(turning, open(D('turning.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------- search index ----------
EI = {e: i for i, e in enumerate(ORDER)}
idx = {
    'eras': [[e['id'], e['t'], e['yrs']] for e in ERAS],
    'p': [[p['n'], p['id'], p.get('life', ''), [EI[e] for e in p['eras']]] for p in people.values()],
    'l': [[s['n'], s['id'], s.get('ty') or '', [EI[e] for e in s['eras']]] for s in places.values()],
    'k': [[t['d'], t['t'], t.get('href') or '', EI[t['e']]] for t in turning],
}
json.dump(idx, open(D('search.json'), 'w'), ensure_ascii=False, separators=(',', ':'))


# ---------- atlas: every mapped place and 1912–1923 event, with a date range for the time slider ----------
def date_range(e, s):
    if s.get('y') is not None: return int(s['y']), int(s['y']), 1
    pv = s.get('p') or ''
    m = re.match(r'^(\d+)(?:st|nd|rd|th) century$', pv)
    if m: c = int(m.group(1)); return (c - 1) * 100, (c - 1) * 100 + 99, 0
    m = re.match(r'^(\d{4})–(\d{4})$', pv)
    if m: return int(m.group(1)), int(m.group(2)), 0
    PRE = {'Mesolithic': (-8000, -4000), 'Neolithic': (-4000, -2500), 'Bronze Age': (-2500, -500), 'Iron Age': (-500, 400)}
    if pv in PRE: return PRE[pv][0], PRE[pv][1], 0
    yrs = EB[e]['yrs']
    if e == 'prehistory': return -8000, 400, 0
    a, b = yrs.split('–'); return int(a), (2026 if b == 'today' else int(b)), 0

def short(t, n=130):
    t = (t or '').strip()
    return t if len(t) <= n else t[:n].rsplit(' ', 1)[0].rstrip(',;:') + '…'

# lat, lon, from, to, name, era, link, kind, exact date?, photo (Commons file), one line
atlas = []
for e in ORDER:
    ei = EI[e]
    if e == '1912-1923':
        for ev in data[e]['events']:
            if ev.get('lat') is None: continue
            y = int(ev['d'][:4])
            atlas.append([round(ev['lat'], 4), round(ev['lon'], 4), y, y, ev['t'][:140], ei, 'event/?id=' + ev['id'], 'event · ' + nice_date(ev['d']) if len(ev['d']) == 10 else 'event', 1, '', ''])
        continue
    for s in data[e]['sites']:
        if s.get('lat') is None: continue
        a, b, ex = date_range(e, s)
        atlas.append([round(s['lat'], 4), round(s['lon'], 4), a, b, s['n'], ei, 'pl/' + s['id'] + '/', (s.get('ty') or '') + ((' · ' + s['p']) if s.get('p') else ''), ex, s.get('img') or '', short(s.get('desc'))])
json.dump({'eras': [[e['id'], e['t'], e['yrs'], e['c'], e['cd']] for e in ERAS], 'pts': atlas}, open(D('atlas.json'), 'w'), ensure_ascii=False, separators=(',', ':'))

# ---------- static pages ----------
HEAD = ('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
        '<meta name="color-scheme" content="light dark"><script src="/lang.js"></script><title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canon}">'
        '<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canon}"><meta property="og:type" content="article">{ogimg}'
        '<link rel="stylesheet" href="../../ih.css"><link rel="icon" href="/favicon.ico" sizes="32x32"><link rel="icon" href="/favicon.svg" type="image/svg+xml">'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes">'
        '<meta name="apple-mobile-web-app-status-bar-style" content="default"><meta name="apple-mobile-web-app-title" content="Irish History"><meta name="application-name" content="Irish History">'
        '<link rel="manifest" href="/site.webmanifest"><meta name="theme-color" content="#14201c"></head><body>')
FOOT = '<script src="../../ih.js"></script><script>IH.shell("hub");{extra}</script></body></html>'


def commons(f, w=640):
    from urllib.parse import quote
    return 'https://commons.wikimedia.org/wiki/Special:FilePath/' + quote(f, safe='') + '?width=%d' % w


def wiki(w):
    return 'https://en.wikipedia.org/wiki/' + w.replace(' ', '_').replace('"', '%22').replace('?', '%3F')


def era_chip(e):
    x = EB[e]
    return '<a class="erachip" href="../../%s/" style="--era:%s">%s <span>%s</span></a>' % (e if e != '1912-1923' else '1912-1923', x['c'], esc(x['t']), esc(x['yrs']))


for d in ('p', 'pl'):
    shutil.rmtree(os.path.join(S, d), ignore_errors=True)

urls = []
for p in people.values():
    q = p['id']; canon = BASE + 'p/' + q + '/'
    eras_txt = ', '.join(EB[e]['t'] for e in p['eras'])
    desc = (p['n'] + (' (' + p['life'] + ')' if p.get('life') else '') + (', ' + p['desc'] if p.get('desc') else '') + '. In Irish history: ' + eras_txt + '.')[:300]
    body = ['<main id="main" class="hub"><p class="label">Person%s</p><h1>%s</h1>' % (' · ' + esc(p['life']) if p.get('life') else '', esc(p['n']))]
    if p.get('desc'): body.append('<p class="lede">%s</p>' % esc(p['desc'][0].upper() + p['desc'][1:]))
    body.append('<div class="two"><div><div class="card" id="lead"></div>')
    for e in p['eras']:
        ms = mentions[q].get(e, [])
        body.append('<h2>%s <small>%s</small></h2><div class="card"><p><a href="../../%s">Open %s in %s</a></p>' % (esc(EB[e]['t']), esc(EB[e]['yrs']), era_person_href(e, q), esc(p['n']), esc(EB[e]['t'])))
        if ms:
            body.append('<ul class="tl">' + ''.join('<li class="wide"><time>%s</time><div>%s</div></li>' % (esc(((m.get('d') + ' ') if m.get('d') and e != '1912-1923' else '') + str(nice_date(m['d']) if e == '1912-1923' else (m.get('yl') or m.get('y')))), esc(m['t'])) for m in ms[:12]) + '</ul>')
            if len(ms) > 12: body.append('<p class="credit">and %d more entries on the era page</p>' % (len(ms) - 12))
        body.append('</div>')
    body.append('</div><aside>')
    if p.get('img'): body.append('<figure class="card hubimg"><img src="%s" alt="%s" loading="lazy" onerror="this.parentNode.remove()"><figcaption class="credit">Image: Wikimedia Commons</figcaption></figure>' % (esc(commons(p['img'], 400)), esc(p['n'])))
    body.append('<div class="card"><dl class="facts">' + ('<dt>Dates</dt><dd>%s <span class="credit">(Wikidata)</span></dd>' % esc(p['life']) if p.get('life') else '') +
                '<dt>Eras</dt><dd>' + ''.join(era_chip(e) for e in p['eras']) + '</dd>' + ('<dt>Known as</dt><dd>%s</dd>' % '<br>'.join(esc(r) for r in p['r'][:8]) if p['r'] else '') + '</dl></div>')
    src = []
    if p.get('w'): src.append('<li><a href="%s">Wikipedia: %s</a><small>Article and its references</small></li>' % (esc(wiki(p['w'])), esc(p['w'])))
    src.append('<li><a href="https://www.wikidata.org/wiki/%s">Wikidata %s</a><small>Source of the dates shown here</small></li>' % (q, q))
    if p.get('dib'): src.append('<li><a href="https://www.dib.ie/biography/%s">Dictionary of Irish Biography</a><small>Scholarly life, Royal Irish Academy</small></li>' % esc(p['dib']))
    body.append('<h2>Sources</h2><div class="card"><ul class="src">' + ''.join(src) + '</ul></div></aside></div></main>')
    extra = 'IH.wikiLead(%s,document.getElementById("lead"),%s);' % (json.dumps(p['w']), 'true' if p.get('img') else 'false') if p.get('w') else ''
    title = p['n'] + ' · Ireland: a history'
    out = HEAD.format(title=esc(title), desc=esc(desc), canon=canon, ogimg=('<meta property="og:image" content="%s">' % esc(commons(p['img'], 800)) if p.get('img') else '')) + ''.join(body) + FOOT.format(extra=extra)
    os.makedirs(os.path.join(S, 'p', q), exist_ok=True)
    open(os.path.join(S, 'p', q, 'index.html'), 'w').write(out)
    urls.append(canon)

for s in places.values():
    q = s['id']; canon = BASE + 'pl/' + q + '/'
    eras_txt = ', '.join(EB[e]['t'] for e in s['eras'])
    desc = (s['n'] + (', ' + s['ty'] if s.get('ty') else '') + (', ' + str(s['y']) if s.get('y') else '') + (', County ' + s['co'] if s.get('co') else '') + '. In Irish history: ' + eras_txt + '.')[:300]
    body = ['<main id="main" class="hub"><p class="label">%s%s</p><h1>%s</h1>' % (esc((s.get('ty') or 'Place')[0].upper() + (s.get('ty') or 'place')[1:]), (' · ' + str(s['y'])) if s.get('y') else '', esc(s['n']))]
    if s.get('desc'): body.append('<p class="lede">%s</p>' % esc(s['desc'][0].upper() + s['desc'][1:]))
    body.append('<div class="two"><div><div class="card" id="lead"></div>')
    for e in s['eras']:
        body.append('<h2>%s <small>%s</small></h2><div class="card"><p><a href="../../%s">Open %s in %s</a></p></div>' % (esc(EB[e]['t']), esc(EB[e]['yrs']), era_site_href(e, q), esc(s['n']), esc(EB[e]['t'])))
    body.append('</div><aside>')
    if s.get('img'): body.append('<figure class="card hubimg"><img src="%s" alt="%s" loading="lazy" onerror="this.parentNode.remove()"><figcaption class="credit">Image: Wikimedia Commons</figcaption></figure>' % (esc(commons(s['img'], 400)), esc(s['n'])))
    facts = ''
    if s.get('co'): facts += '<dt>County</dt><dd>%s</dd>' % esc(s['co'])
    if s.get('lat') is not None: facts += '<dt>Location</dt><dd><a href="https://www.openstreetmap.org/?mlat=%s&amp;mlon=%s#map=14/%s/%s">%.4f, %.4f</a></dd>' % (s['lat'], s['lon'], s['lat'], s['lon'], s['lat'], s['lon'])
    facts += '<dt>Eras</dt><dd>' + ''.join(era_chip(e) for e in s['eras']) + '</dd>'
    body.append('<div class="card"><dl class="facts">' + facts + '</dl></div>')
    src = []
    if s.get('w'): src.append('<li><a href="%s">Wikipedia: %s</a><small>Article and its references</small></li>' % (esc(wiki(s['w'])), esc(s['w'])))
    if q.startswith('Q'): src.append('<li><a href="https://www.wikidata.org/wiki/%s">Wikidata %s</a><small>Dates and location</small></li>' % (q, q))
    body.append('<h2>Sources</h2><div class="card"><ul class="src">' + ''.join(src) + '</ul></div></aside></div></main>')
    extra = 'IH.wikiLead(%s,document.getElementById("lead"),%s);' % (json.dumps(s['w']), 'true' if s.get('img') else 'false') if s.get('w') else ''
    out = HEAD.format(title=esc(s['n'] + ' · Ireland: a history'), desc=esc(desc), canon=canon, ogimg=('<meta property="og:image" content="%s">' % esc(commons(s['img'], 800)) if s.get('img') else '')) + ''.join(body) + FOOT.format(extra=extra)
    os.makedirs(os.path.join(S, 'pl', q), exist_ok=True)
    open(os.path.join(S, 'pl', q, 'index.html'), 'w').write(out)
    urls.append(canon)

# ---------- sitemap and robots ----------
fixed = ['', 'about/', 'turning-points/', 'atlas/', 'film/', 'old-maps/', 'timeline/', 'people/', 'map/', 'sources/']
for e in ORDER:
    if e == '1912-1923': fixed.append('1912-1923/'); continue
    fixed.append(e + '/')
    for sub in ('timeline/', 'people/', 'sites/', 'map/', 'sources/'):
        if os.path.exists(os.path.join(S, e, sub, 'index.html')): fixed.append(e + '/' + sub)
allu = [BASE + u for u in fixed] + urls
with open(os.path.join(S, 'sitemap.xml'), 'w') as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n')
    for u in allu: f.write('<url><loc>%s</loc></url>\n' % esc(u))
    f.write('</urlset>\n')
open(os.path.join(S, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n\nSitemap: ' + BASE + 'sitemap.xml\n')
print('atlas points', len(atlas), '· otd months 12 · key dates', len(turning), '· people', len(people), '· places', len(places), '· sitemap urls', len(allu))

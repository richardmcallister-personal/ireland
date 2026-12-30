#!/usr/bin/env python3
"""The adoption section (site/adoption/, not linked from anywhere, noindex). tools/data/adoption/*.txt -> site/data/adoption/*.json
and site/i18n/adoption.json (its own Irish dictionary, loaded only by these pages). Stops if a source id is unknown or the figures don't add up."""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); A = os.path.join(R, 'tools/data/adoption'); O = os.path.join(R, 'site/data/adoption')
os.makedirs(O, exist_ok=True)
def rd(n): return [l.rstrip('\n') for l in open(os.path.join(A, n), encoding='utf-8')]
def rows(n): return [l.split('|') for l in (x.replace(' || ', '\x00') for x in rd(n)) if l.strip() and not l.startswith('# ')]
ga = []
def pair(where, en, g):
    en, g = en.strip(), g.strip(); assert en and g, (where, en)
    ga.append((where, en, g)); return en
def both(where, s): a, b = s.split('\x00'); return pair(where, a, b)
S = []
for i, grp, t, by, u, d in rows('sources.txt'): S.append({'id': i, 'g': grp, 'n': t, 'by': by, 'u': u, 'd': both('sources', d)})
ids = {s['id'] for s in S}; assert len(ids) == len(S); used = set()
def src(s):
    r = [x.strip() for x in s.split(',')]
    for x in r: assert x in ids, x
    used.update(r); return r
I, shown = {}, set()   # pictures: images.txt
for i, f, by, lic, alt, cap, wh in rows('images.txt'):
    p = f.split(':', 2) if f.startswith('flickr:') else None
    I[i] = {'f': f, 'u': None, 'by': by, 'l': lic, 'a': both('images', alt), 'c': both('images', cap), 'wh': [int(x) for x in wh.split('x')]}
    if p: I[i].update(f='https://live.staticflickr.com/%s.jpg' % p[1], u=p[2])
def pic(i): assert i in I, ('no picture', i); shown.add(i); return i
parts, wait = [], None
for l in rd('parts-1.txt') + rd('parts-2.txt'):
    if not l.strip(): continue
    if l.startswith('@ '): parts.append({'id': l.split()[1], 'img': pic(l.split()[2]), 'secs': []}); continue
    P = parts[-1]
    if l.startswith('= '):
        k, en, sr = wait; en = pair('part ' + P['id'], en, l[2:]); wait = None
        if k == '#': P['t'] = en
        elif k == '%': P['lede'] = en
        elif k == '##': P['secs'].append({'t': en, 'b': []})
        else: P['secs'][-1]['b'].append({k: en, 's': sr})
        continue
    assert wait is None, ('no Irish for', wait)
    if l.startswith('!'):
        if l[1:4] in ('img', 'who'): [pic(x) for x in l.split()[1:]]
        P['secs'][-1]['b'].append({'x': l[1:].strip()}); continue
    m = re.match(r'(##|#|%|\*) (.*)', l)
    if m and m[1] != '*': wait = (m[1], m[2], None); continue
    k, txt = ('li', m[2]) if m else ('p', l)
    q = re.match(r'(.*) \[([\w, ]+)\]$', txt); assert q, ('no source', txt)
    wait = (k, q[1], src(q[2]))
assert wait is None
T = [dict({'y': float(y), 'd': d, 'w': w, 't': both('timeline', t), 's': src(s)}, **({'i': pic(p[0])} if p else {})) for y, d, w, t, s, *p in rows('timeline.txt')]
assert T == sorted(T, key=lambda x: x['y'])
L = []
for ty, n, g, ll, yrs, w, t, s, *p in rows('places.txt'):
    if g: pair('places', n, g)
    L.append({'k': ty, 'n': n, 'll': [float(x) for x in ll.split(',')], 'd': yrs, 'w': w, 't': both('places', t), 's': src(s)})
    if p: L[-1]['i'] = pic(p[0])
nums = {}
for l in rd('numbers.txt'):
    if l.startswith('orders ') or l.startswith('abroad '):
        k, *v = l.split(); y0 = int(v[0]); nums[k] = [[y0 + i, int(x)] for i, x in enumerate(v[1:])]
assert sum(v for _, v in nums['orders']) == 45288 and nums['orders'][-1][0] == 2025, sum(v for _, v in nums['orders'])
assert sum(v for _, v in nums['abroad']) + 15 + 10 + 3 + 88 == 1638 and nums['abroad'][-1][0] == 1969, sum(v for _, v in nums['abroad'])
C = [[both('compare', a), both('compare', b), both('compare', c)] for a, b, c in rows('compare.txt')]
assert shown == set(I), ('picture not used', set(I) - shown)
assert not ids - used - {'birthinfo'}, ('unused', ids - used)
for x in rows('ui.txt'): both('ui', '|'.join(x))
D = lambda n, o: json.dump(o, open(os.path.join(O, n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
D('parts.json', parts); D('timeline.json', T); D('places.json', L); D('sources.json', S); D('images.json', I); D('numbers.json', dict(nums, compare=C))
seen = {}
for w, a, b in ga: assert seen.setdefault(a, b) == b, a
json.dump({'exact': seen, 'patterns': [r for r in rows('patterns.txt')]}, open(os.path.join(R, 'site/i18n/adoption.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(parts), 'parts,', sum(len(b.get('p', b.get('li', '')).split()) for p in parts for s in p['secs'] for b in s['b']), 'words,', len(T), 'dates,', len(L), 'places,', len(S), 'sources,', len(I), 'pictures; not cited:', ids - used)

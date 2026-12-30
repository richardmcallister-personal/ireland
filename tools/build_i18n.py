#!/usr/bin/env python3
"""Irish: tools/data/i18n/*.tsv + wd_ga.json -> site/i18n/ga.json and names.json. Run after changing a word or adding text.

text.tsv      hand-written site text from site/data (where, English, Irish)
ui.tsv        interface words and page text (exact)
patterns.tsv  regular expressions; $1 = as it is, {t1} = translated in lower case, {T1} = translated
blocks.tsv    paragraphs with links inside; {0}, {1}... are the links, in the order they have in English
names_fix.tsv names where the Wikidata label or Irish Wikipedia title is wrong or missing (Irish left empty = keep English)
wd_ga.json    Irish names of everyone and every place, from Wikidata and the Irish Wikipedia (tools/ga_names.py)
Prints any hand-written text in site/data that has no Irish yet.
"""
import json, os, re, glob, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ga_desc
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); T = os.path.join(R, 'tools/data/i18n'); S = os.path.join(R, 'site')
def tsv(n): return [l.rstrip('\n').split('\t') for l in open(os.path.join(T, n + '.tsv'), encoding='utf-8')][1:]
sp = lambda s: re.sub(r'\s+', ' ', s).strip()
exact = {}
for r in tsv('text'): exact[sp(r[1])] = r[2]
for r in tsv('ui'): exact[sp(r[0])] = r[1]
pats = [[r[0], r[1]] for r in tsv('patterns')]
for p in pats: re.compile(p[0])
blocks = {sp(re.sub(r'\{\d+:([^}]*)\}', r'\1', r[0])): r[1] for r in tsv('blocks')}
J = lambda p: json.load(open(os.path.join(S, 'data', p), encoding='utf-8'))
# names
wd = json.load(open(os.path.join(T, 'wd_ga.json'), encoding='utf-8')); fix = {r[0]: (r[1] if len(r) > 1 else '') for r in tsv('names_fix')}
GEN = [(r'^(?:(\w+) )?(\d{4}) Irish general election$', lambda m: 'Olltoghchán na hÉireann, ' + (MON[m[1]] + ' ' if m[1] else '') + m[2]),
       (r'^(\d{4}) Northern Ireland general election$', lambda m: 'Olltoghchán Thuaisceart Éireann, ' + m[1])]
MON = {'June': 'Meitheamh', 'September': 'Meán Fómhair', 'February': 'Feabhra', 'November': 'Samhain'}
def name(q, en):
    if en in fix: return fix[en] or None
    lab, title = wd.get(q, ['', ''])
    g = re.sub(r' \([^)]*\)$', '', title) or re.sub(r' \([^)]*\)$', '', lab)
    if not g:
        for p, f in GEN:
            m = re.match(p, en)
            if m: return f(m)
        return None
    g = g[0].upper() + g[1:]; w = lambda s: set(re.findall(r"[\w'’.]+", s.lower()))
    if w(g) <= w(en): return None                 # same name, or the English one with its title cut off
    y = re.search(r' \((\d{4}(?:[–-]\d+)?)\)$', en)
    if y and y[1] not in g: g += ' (' + y[1] + ')'
    return g
rows = {}
for f in glob.glob(os.path.join(S, 'data', '*', 'people.json')) + glob.glob(os.path.join(S, 'data', '*', 'sites.json')) + [os.path.join(S, 'data/people.json')]:
    for x in json.load(open(f, encoding='utf-8')): rows[(x['id'], x['n'])] = x.get('w')
by = {}
for (q, en) in rows: by.setdefault(en, {})[q] = name(q, en)
N, Q = {}, {}
for en, d in by.items():
    if len(set(d.values())) == 1:
        g = next(iter(d.values()))
        if g and g != en: N[en] = g
    else:
        for q, g in d.items(): Q[q] = g or en
for en, g in fix.items():
    if g and en not in N and en not in by: N[en] = g
W = {w: wd[q][1] for (q, en), w in rows.items() if w and wd.get(q, ['', ''])[1]}
# short descriptions of people and places
CO = {k[7:]: v for k, v in exact.items() if re.match(r'County \w+$', k)}
descs = set()
for f in glob.glob(os.path.join(S, 'data', '*', 'people.json')) + glob.glob(os.path.join(S, 'data', '*', 'sites.json')) + [os.path.join(S, 'data/people.json')]:
    for x in json.load(open(f, encoding='utf-8')):
        if x.get('desc'): descs |= {x['desc'], x['desc'][0].upper() + x['desc'][1:]}
DS = {d: g for d in descs if d not in exact for g in [ga_desc.ga(d, CO)] if g}
exact.update(DS)
# text with no Irish yet
miss = []
def need(where, s):
    if s and sp(s) not in exact and s not in N and re.search('[A-Za-z]{3}', s): miss.append((where, s))
def sweep(where, o, keys):
    if isinstance(o, list): [sweep(where, x, keys) for x in o]
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in keys:
                for s in (v if isinstance(v, list) else [v]):
                    if isinstance(s, str): need(where, s)
                    else: sweep(where, s, keys)
            else: sweep(where, v, keys)
for e in ('prehistory', 'early-christian', 'viking-age', 'normans', 'conquest', 'ascendancy', 'famine', 'two-states', 'troubles'):
    sweep(e + '/periods', J(e + '/periods.json'), ('t', 'p', 'ie', 'ni')); sweep(e + '/milestones', J(e + '/milestones.json'), ('t',)); sweep(e + '/sources', J(e + '/sources.json'), ('g', 'n', 'by', 'd'))
sweep('chapters', J('chapters.json'), ('t', 'p')); sweep('sources', J('sources.json'), ('g', 'n', 'by', 'd')); sweep('eras', J('eras.json'), ('t', 'hook')); sweep('features', J('features.json'), ('t', 'p', 'h')); sweep('media', J('media.json'), ('t', 'p')); sweep('turning', J('turning.json'), ('t',)); sweep('map', J('oldmaps.json'), ('t', 'd', 'by', 'p', 'held'))
os.makedirs(os.path.join(S, 'i18n'), exist_ok=True)
D = lambda n, o: json.dump(o, open(os.path.join(S, 'i18n', n), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
D('ga.json', {'exact': exact, 'patterns': pats, 'blocks': blocks}); D('names.json', {'n': N, 'q': Q, 'w': W})
print('exact', len(exact), '· patterns', len(pats), '· paragraphs', len(blocks), '· descriptions', len(DS), 'of', len(descs), '· names', len(N) + len(Q), '· Irish Wikipedia articles', len(W), '· no Irish yet', len(set(miss)))
for w, s in sorted(set(miss)): print('  ', w, '|', s)

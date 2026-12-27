"""Writes the spreadsheet Richard reviews the Irish in: python3 tools/ga_sheet.py <out.xlsx>"""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
D = 'tools/data/i18n/'
rd = lambda f: [l.rstrip('\n').split('\t') for l in open(D + f, encoding='utf-8')][1:]
ERA = {'prehistory': 'Prehistory', 'early-christian': 'Early Christian', 'viking-age': 'Viking age', 'normans': 'Normans', 'conquest': 'Conquest',
       'ascendancy': 'Ascendancy', 'famine': 'Famine to Home Rule', 'two-states': 'Two states', 'troubles': 'Troubles', '1912-1923': '1912–1923'}
KIND = {'per': 'Part of the era', 'mile': 'Key date', 'anchor': 'Key date', 'src': 'Source', 'fsrc': 'Start here source', 'feat': 'Start here story',
        'era': 'Era introduction', 'chap': 'Part of 1912–1923', 'media': 'Film and sound caption', 'pol': 'The politics, part by part'}
W = Workbook(); W.remove(W.active)
def where(w):
    a = w.split(' ')
    return ' · '.join([KIND.get(a[0], a[0])] + [ERA.get(x, {'ie': 'Dublin', 'ni': 'Belfast'}.get(x, x)) for x in a[1:]])
def sheet(name, head, rows, widths):
    s = W.create_sheet(name); s.append(head)
    for r in rows: s.append(list(r))
    for i, x in enumerate(widths): s.column_dimensions['ABCDE'[i]].width = x
    for c in s[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='16211D')
    for r in s.iter_rows(min_row=2):
        for c in r: c.alignment = Alignment(wrap_text=True, vertical='top')
    s.freeze_panes = 'A2'; s.auto_filter.ref = s.dimensions; print(name, len(rows))
T, U = rd('text.tsv'), rd('ui.tsv')
g = json.load(open('site/i18n/ga.json', encoding='utf-8'))['exact']; n = json.load(open('site/i18n/names.json', encoding='utf-8'))
H = ['English', 'Irish', 'Your correction']
sheet('Era text', ['Where'] + H, [(where(r[0]), r[1], r[2]) for r in T], [30, 60, 60, 40])
sheet('Menus and pages', H, [r[:2] for r in U], [65, 65, 40])
sheet('With numbers or names', ['English (pattern)', 'Irish (pattern)', 'Your correction'], [r[:2] for r in rd('patterns.tsv')], [65, 65, 40])
have = {r[1] for r in T} | {r[0] for r in U}
sheet('Short descriptions', H, sorted((k, v) for k, v in g.items() if k not in have), [50, 55, 40])
P = {}
import glob
for f in glob.glob('site/data/*/*.json') + ['site/data/people.json']:
    d = json.load(open(f, encoding='utf-8'))
    if isinstance(d, list):
        for x in d:
            if isinstance(x, dict) and x.get('id') in n['q'] and x.get('n'): P[x['id']] = x['n']
sheet('Names', H, sorted(n['n'].items()) + sorted((P.get(k, k), v) for k, v in n['q'].items()), [50, 50, 40])
W.save(sys.argv[1])

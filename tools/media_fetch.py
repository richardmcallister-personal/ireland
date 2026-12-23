"""Find public-domain or freely licensed film and sound about Ireland on Wikimedia Commons.
Writes tools/data/media/commons.json: {title: {mime, dur, w, h, url, thumb, desc, date, lic, artist, cats}}"""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from wd import get
API = 'https://commons.wikimedia.org/w/api.php?format=json&'
OUT = os.path.join(os.path.dirname(__file__), 'data/media/commons.json')
QUERIES = ['Ireland filetype:video', 'Irish filetype:video', 'Dublin filetype:video', 'Belfast filetype:video',
  'Cork filetype:video', 'Easter Rising filetype:video', 'Sinn Féin filetype:video', 'de Valera filetype:video',
  'Michael Collins filetype:video', 'Irish Free State filetype:video', 'Ulster filetype:video', 'IRA filetype:video',
  'Derry filetype:video', 'Limerick filetype:video', 'Galway filetype:video', 'Home Rule filetype:video',
  'British Pathé Ireland filetype:video', 'Ireland newsreel filetype:video', 'Irish filetype:audio',
  'Ireland filetype:audio', 'de Valera filetype:audio', 'John McCormack filetype:audio', 'Irish song filetype:audio',
  'uilleann filetype:audio', 'Irish fiddle filetype:audio', 'Irish speech filetype:audio', 'Irish language filetype:audio',
  'Northern Ireland filetype:video', 'Kennedy Ireland filetype:video', 'Titanic Belfast filetype:video']
CATS = ['Category:Videos of Ireland', 'Category:Videos of Northern Ireland', 'Category:Easter Rising',
  'Category:Films of Ireland', 'Category:Audio files of Ireland', 'Category:Videos of Dublin',
  'Category:Videos of Belfast', 'Category:Irish War of Independence', 'Category:Irish Civil War',
  'Category:Silent films of Ireland', 'Category:Videos of the Irish Free State', 'Category:Sound recordings of Irish music']
def load():
    return json.load(open(OUT)) if os.path.exists(OUT) else {}
def save(d): json.dump(d, open(OUT, 'w'), ensure_ascii=False, indent=0)
def titles():
    seen = set()
    for q in QUERIES:
        d = get(API + 'action=query&list=search&srnamespace=6&srlimit=100&srsearch=' + urllib.parse.quote(q))
        for x in d['query']['search']: seen.add(x['title'])
    for c in CATS:
        d = get(API + 'action=query&list=categorymembers&cmlimit=500&cmtype=file&cmtitle=' + urllib.parse.quote(c))
        for x in d.get('query', {}).get('categorymembers', []): seen.add(x['title'])
    return sorted(t for t in seen if t.lower().rsplit('.', 1)[-1] in ('webm', 'ogv', 'ogg', 'oga', 'mp3', 'wav', 'flac', 'opus', 'mpg', 'mpeg'))
def main():
    out = load()
    tl = [t for t in titles() if t not in out]
    print(len(tl), 'new titles')
    for i in range(0, len(tl), 40):
        b = tl[i:i+40]
        d = get(API + 'action=query&prop=imageinfo|categories&cllimit=max&iiprop=url|mime|size|extmetadata&iiurlwidth=640&titles=' + urllib.parse.quote('|'.join(b)))
        for p in d['query']['pages'].values():
            ii = (p.get('imageinfo') or [{}])[0]; m = ii.get('extmetadata', {})
            g = lambda k: (m.get(k) or {}).get('value', '')
            out[p['title']] = dict(mime=ii.get('mime'), dur=ii.get('duration'), w=ii.get('width'), h=ii.get('height'),
              url=ii.get('url'), thumb=ii.get('thumburl'), page=ii.get('descriptionurl'), desc=g('ImageDescription'),
              date=g('DateTimeOriginal'), lic=g('LicenseShortName'), artist=g('Artist'), credit=g('Credit'),
              cats=[c['title'][9:] for c in p.get('categories', [])])
        save(out)
    print(len(out), 'total')
main()

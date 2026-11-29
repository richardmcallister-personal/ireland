import json, sys
sys.path.insert(0,'tools')
from wd import sparql
q = '''
SELECT DISTINCT ?p ?pLabel ?pDescription ?born ?died ?dib ?img ?article ?why ?pob ?pobLabel ?pobc ?sex WHERE {
  { ?p wdt:P607 ?c . VALUES ?c { wd:Q193689 wd:Q208297 wd:Q748042 } BIND(?c AS ?why) }
  UNION { ?p wdt:P1344 ?c . VALUES ?c { wd:Q193689 wd:Q208297 wd:Q748042 wd:Q448920 wd:Q16257567 } BIND(?c AS ?why) }
  UNION { ?p p:P39 ?st . ?st ps:P39 wd:Q654291 ; pq:P2937 ?t . VALUES ?t { wd:Q3356572 wd:Q7443260 wd:Q7784824 } BIND(?t AS ?why) }
  UNION { ?p wdt:P463 ?o . VALUES ?o { wd:Q1074958 wd:Q1190570 wd:Q427496 wd:Q935581 wd:Q1062580 } BIND(?o AS ?why) }
  ?p wdt:P31 wd:Q5 .
  ?article schema:about ?p ; schema:isPartOf <https://en.wikipedia.org/> .
  OPTIONAL { ?p wdt:P569 ?born } OPTIONAL { ?p wdt:P570 ?died }
  OPTIONAL { ?p wdt:P6829 ?dib } OPTIONAL { ?p wdt:P18 ?img }
  OPTIONAL { ?p wdt:P19 ?pob . OPTIONAL { ?pob wdt:P625 ?pobc } }
  OPTIONAL { ?p wdt:P21 ?sex }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}'''
r = sparql(q)
json.dump(r, open('tools/data/raw_people.json','w'), indent=0)
ids={}
for x in r: ids.setdefault(x['p'],x)
print(len(r), len(ids), sum(1 for x in ids.values() if 'dib' in x), sum(1 for x in ids.values() if 'img' in x))

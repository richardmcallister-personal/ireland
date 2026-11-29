"""Prehistory era: megaliths and other prehistoric monument types on the island, from the Wikidata query service.
Writes tools/data/prehistory/wd.json."""
import json, sys
sys.path.insert(0,'tools')
from wd import sparql
Q='''SELECT DISTINCT ?s ?sLabel ?typeLabel ?coord ?article ?img ?adminLabel WHERE {
  { ?type wdt:P279* wd:Q164240 } UNION { ?type wdt:P279* wd:Q10521078 }
  UNION { ?type rdfs:label ?tl . FILTER(?tl IN ("hillfort"@en,"promontory fort"@en,"bog body"@en,"fulacht fiadh"@en,"ring barrow"@en,"henge"@en,"rock art"@en,"cursus"@en,"causewayed enclosure"@en,"togher"@en,"royal site"@en)) }
  ?s wdt:P31 ?type .
  { ?s wdt:P17 wd:Q27 } UNION { ?s wdt:P131* wd:Q26 }
  OPTIONAL { ?s wdt:P625 ?coord }
  OPTIONAL { ?article schema:about ?s ; schema:isPartOf <https://en.wikipedia.org/> }
  OPTIONAL { ?s wdt:P18 ?img }
  OPTIONAL { ?s wdt:P131 ?admin }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}'''
r=sparql(Q)
json.dump(r,open('tools/data/prehistory/wd.json','w'),ensure_ascii=False,indent=0)
ids={}
for x in r: ids.setdefault(x['s'],x)
from collections import Counter
print(len(r),len(ids),'with article',sum(1 for x in ids.values() if 'article' in x),'coords',sum(1 for x in ids.values() if 'coord' in x),'img',sum(1 for x in ids.values() if 'img' in x))
print(Counter(x.get('typeLabel') for x in ids.values()).most_common(40))

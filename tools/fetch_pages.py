"""Collect Wikipedia article titles for 1912-1923 from categories. Writes tools/data/pages.json {title: [categories]}"""
import json, sys, os
sys.path.insert(0,'tools')
from cats import members
ROOTS = {
 'Easter Rising':2, 'Irish War of Independence':2, 'Irish Civil War':2, 'Home rule in Ireland':1,
 'Dublin lock-out':1, 'Ireland in World War I':1, 'Partition of Ireland':1, 'Irish Free State':0,
 '1912 in Ireland':0,'1913 in Ireland':0,'1914 in Ireland':0,'1915 in Ireland':0,'1916 in Ireland':0,'1917 in Ireland':0,
 '1918 in Ireland':0,'1919 in Ireland':0,'1920 in Ireland':0,'1921 in Ireland':0,'1922 in Ireland':0,'1923 in Ireland':0,
 'Members of the 1st Dáil':0,'Members of the 2nd Dáil':0,'Members of the 3rd Dáil':0,'Members of the 4th Dáil':0,
 'Irish Volunteers':1,'Irish Citizen Army':1,'Cumann na mBan':1,'Ulster Volunteers':1,'Irish Republican Brotherhood':1,
 'The Troubles in Ulster (1920–1922)':1,'Royal Irish Constabulary':0,'Black and Tans':0,'Auxiliary Division':0,'Irish Parliamentary Party':0,'Irish suffragists':0,'Irish Transport and General Workers\' Union':0,
 '1921 in Northern Ireland':0,'1922 in Northern Ireland':0,'1923 in Northern Ireland':0,
}
SKIP = ('Films','Centenary','in fiction','Works about','Songs','Novels','Plays','Television','Video games','Cultural depictions','Books about','Documentary','sport','Gaelic games','football','hurling','rugby','cricket','Images','stubs')
pages={}; cats={}
def walk(c, depth, root):
    if c in cats: return
    cats[c]=root
    for t in members(c,'page'): pages.setdefault(t, []).append(c)
    if depth>0:
        for s in members(c,'subcat'):
            s=s.split(':',1)[1]
            if any(k.lower() in s.lower() for k in SKIP): continue
            walk(s, depth-1, root)
for r,d in ROOTS.items():
    walk(r,d,r); print(r, len(pages), flush=True)
json.dump({'pages':pages,'cats':cats}, open('tools/data/pages.json','w'), indent=0)
print(len(pages), len(cats))

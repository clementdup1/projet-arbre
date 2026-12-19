import re, pickle, collections
from parse import split_name
from link import nname, strip_acc, year_of
M = pickle.load(open('merged.pkl','rb')); people=M['people']; fams=M['fams']; rep=M['rep']
txt = open('../1bb463_4631577p61j24bb2bkhf46_A.ged', encoding='utf-8-sig', errors='replace').read()
ind = {}; fam = {}
for blk in txt.split('\n0 ')[1:]:
    h = blk.split('\n')[0]
    m = re.match(r'(@\w+@) INDI', h)
    if m:
        n = re.search(r'1 NAME ([^\n]*)', blk); b = re.search(r'1 BIRT\n2 DATE ([^\n]*)', blk)
        nm = n.group(1).replace('/', ' ') if n else ''
        ind[m.group(1)] = (' '.join(sorted(nname(nm))), year_of(b.group(1)) if b else None)
    m = re.match(r'(@\w+@) FAM', h)
    if m:
        fam[m.group(1)] = (re.findall(r'1 (?:HUSB|WIFE) (@\w+@)', blk), re.findall(r'1 CHIL (@\w+@)', blk))
# my index by (key, year)
mine = collections.defaultdict(list)
for r, mem in M['merged'].items():
    p = people[mem[0]]
    k = ' '.join(sorted(nname(p['given'] + ' ' + p['surn'])))
    mine[(k, year_of(p['birt']))].append(r)
def find(i):
    k = ind[i]; c = mine.get(k, [])
    return c[0] if len(c) == 1 else None
# my parent sets
myparents = collections.defaultdict(set)
for fm in fams:
    for c in fm['children']:
        for p in fm['parents']: myparents[rep[c]].add(rep[p])
ok = wrong = missing = nomatch = 0; ex = []
for h, (ps, cs) in fam.items():
    for c in cs:
        rc = find(c)
        if rc is None: nomatch += 1; continue
        for p in ps:
            rp = find(p)
            if rp is None: continue
            if rp in myparents.get(rc, ()): ok += 1
            elif myparents.get(rc): wrong += 1; ex.append(('wrong', ind[c], ind[p]))
            else: missing += 1; ex.append(('missing', ind[c], ind[p]))
print('ged individus', len(ind), 'apparies', sum(1 for i in ind if find(i)), 'liens ok', ok, 'faux', wrong, 'manquants', missing, 'enfant non trouvé', nomatch)
for e in ex[:25]: print(e)

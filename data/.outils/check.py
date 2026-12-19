import re, collections, sys
t=open('/home/clemdup7/Documents/arbre/Arbre_Genealogique_Laurent_DUPIN.ged',encoding='utf-8').read()
ind={};fam={}
cur=None
for l in t.split('\n'):
    m=re.match(r'0 (@\w+@) (INDI|FAM)',l)
    if m: cur=m.group(1); (ind if m.group(2)=='INDI' else fam)[cur]=collections.defaultdict(list); continue
    if l.startswith('0 '): cur=None
    m=re.match(r'1 (FAMS|FAMC|HUSB|WIFE|CHIL) (@\w+@)',l)
    if m and cur: (ind if cur in ind else fam)[cur][m.group(1)].append(m.group(2))
err=0
for f,d in fam.items():
    for k in ('HUSB','WIFE'):
        for i in d[k]:
            if i not in ind or f not in ind[i]['FAMS']: err+=1
    for c in d['CHIL']:
        if c not in ind or f not in ind[c]['FAMC']: err+=1
        if c in d['HUSB']+d['WIFE']: err+=1
for i,d in ind.items():
    for f in d['FAMS']+d['FAMC']:
        if f not in fam: err+=1
# cycles
par=collections.defaultdict(set)
for f,d in fam.items():
    for c in d['CHIL']:
        for p in d['HUSB']+d['WIFE']: par[c].add(p)
state={}
cyc=0
sys.setrecursionlimit(10000)
def dfs(x):
    global cyc
    state[x]=1
    for p in par[x]:
        if state.get(p)==1: cyc+=1
        elif p not in state: dfs(p)
    state[x]=2
for i in ind:
    if i not in state: dfs(i)
print('individus',len(ind),'familles',len(fam),'erreurs de reference',err,'cycles',cyc)

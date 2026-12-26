import json,glob,sys
P={}
for f in glob.glob('registre/personnes/*.json'):
    d=json.load(open(f)); P[d['sosa']]=d
a,b=int(sys.argv[1]),int(sys.argv[2]); ok=('verifie','releve','famille')
for s in sorted(P):
    if not a<=s<=b: continue
    d=P[s]; m=[]
    for e in ('naissance','mariage','deces'):
        if e=='mariage' and s%2: continue
        x=d.get(e) or {}
        if x.get('statut') in ok: continue
        m.append(f"{e[0]}:{x.get('date') or '?'}@{(x.get('lieu_texte') or '?').split(',')[0]}")
    if m: print(s,d['prenoms'][:18],d['nom'],'|',' ; '.join(m))

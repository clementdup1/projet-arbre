"""ap.py fichier.py : le fichier definit L = [...] avec D(sosa, evt, date, lieu, ark, vue, cote, texte, **extra) ; verifie sur copie puis applique."""
import sys,json,subprocess,os,re
S='/tmp/claude-1000/s/968054582018/scratchpad/'; R='/home/clemdup7/Documents/projet-arbre'
def D(sosa,evt,date,lieu,ark,vue,cote,texte,**x):
    v=str(vue).split('-')[0]; url=open(f'{S}d25/{ark}_{v}.jpg.url').read()
    o={"sosa":sosa,"evenement":evt,"date":date,"lieu":lieu+", Doubs, France","source":{"type":"acte","niveau":"A","depot":"AD Doubs","cote":cote,"vue":str(vue),"url":url,"transcription":texte}}
    if 'cit' in x: o["source"]["personnes_citees"]=[dict(zip(("nom","role","age","metier"),c)) for c in x.pop('cit')]
    o.update(x); return o
def N(sosa,note,**x): return {"sosa":sosa,"note":note,**x}
g={'D':D,'N':N,'S':S}; exec(open(sys.argv[1]).read(),g)
f=sys.argv[1].rsplit('.',1)[0]+'.json'; json.dump(g['L'],open(f,'w'),ensure_ascii=False,indent=1)
r=subprocess.run(['python3','outils/arbre.py','maj',os.path.abspath(f)],cwd=R,capture_output=True,text=True); print(r.stdout[-3500:],r.stderr[-1500:])

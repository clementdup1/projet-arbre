"""pl.py [cols=2] [w=1000] ARK:v1,v2[:g|d|t[:haut-bas]] ... : telecharge (departs espaces de 1 s, 3 en vol max) puis planches."""
import sys,os,json,time,threading
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/clemdup7/Documents/projet-arbre/outils/sources')
import ad25,requests
from PIL import Image,ImageDraw,ImageFont
D='/tmp/claude-1000/s/968054582018/scratchpad/d25/'
cols,w=2,1000; jobs=[]
for a in sys.argv[1:]:
    if a.startswith('cols='): cols=int(a[5:])
    elif a.startswith('w='): w=int(a[2:])
    else:
        q=a.split(':'); p=[x for x in q[2:] if x in ('g','d','t')] or ['t']; h=[x for x in q[2:] if '-' in x] or ['0-100']
        jobs.append((q[0],[int(x) for x in q[1].split(',')],p[0],h[0]))
S=requests.Session(); S.headers['User-Agent']=ad25.m.UA
L=threading.Lock(); LM=threading.Lock(); last=[0.]
def get(u,**k):
    with L:
        t=last[0]+1-time.time()
        if t>0: time.sleep(t)
        last[0]=time.time()
    r=S.get(u,timeout=50,**k)
    if r.status_code>=500:
        time.sleep(6); r=S.get(u,timeout=50,**k)
    r.raise_for_status(); return r
def man(ark):
    f=f'{D}man_{ark}.json'
    LM.acquire()
    try: return _man(ark,f)
    finally: LM.release()
def _man(ark,f):
    if not os.path.exists(f):
        P=f'/ark:/{ad25.NAAN}/{ark}/'
        j=get(f'{ad25.BASE}/iiif{P}manifest.json').json(); its=j['items']
        if j.get('type')=='Collection': its=[c for g in its for c in get(g['id']).json()['items']]
        ids=[i['id'].split(P)[1].split('/') for i in its]
        json.dump([next((p for p in q if len(p)==36),q[0]) for q in ids],open(f,'w'))
    return json.load(open(f))
def img(ark,v):
    f=f'{D}{ark}_{v}.jpg'
    if os.path.exists(f): return
    u=man(ark)[v-1]; ref=f'{ad25.BASE}/ark:/{ad25.NAAN}/{ark}/{u}'
    r=get(f'{ad25.BASE}/images/{u}.jpg',headers={'Referer':ref})
    if 'image' not in r.headers.get('content-type',''): raise RuntimeError(f'{ark} {v} : pas une image')
    open(f,'wb').write(r.content); open(f+'.url','w').write(ref)
need=[(a,v) for a,vs,_,_ in jobs for v in vs if not os.path.exists(f'{D}{a}_{v}.jpg')]
def planche(j):
    ark,vs,p,hb=j; h,b=[float(x)/100 for x in hb.split('-')]; T=[]
    for v in vs:
        f=f'{D}{ark}_{v}.jpg'
        if not os.path.exists(f): continue
        im=Image.open(f).convert('RGB'); W,H=im.size; x0,x1={'g':(0,.52),'d':(.48,1),'t':(0,1)}[p]
        im=im.crop((int(W*x0),int(H*h),int(W*x1),int(H*b))); im=im.resize((w,int(im.height*w/im.width)))
        d=ImageDraw.Draw(im); d.rectangle((0,0,70,24),fill='red'); d.text((4,2),str(v),fill='white',font=ImageFont.load_default(20)); T.append(im)
    if not T: return ark+' : rien'
    c=min(cols,len(T)); hh=max(i.height for i in T); r=-(-len(T)//c); M=Image.new('RGB',(w*c,hh*r))
    for i,im in enumerate(T): M.paste(im,((i%c)*w,(i//c)*hh))
    o=f'{D}p_{ark}_{vs[0]}_{vs[-1]}_{p}{hb}.jpg'; M.save(o,quality=80); return f'{o} {M.size}'
if need: get(f'{ad25.BASE}/ark:/{ad25.NAAN}/{need[0][0]}')
with ThreadPoolExecutor(2) as ex:
    F=[(j,[(v,ex.submit(img,j[0],v)) for v in j[1]]) for j in jobs]
    for j,fs in F:
        for v,f in fs:
            try: f.result()
            except Exception as e: print('ECHEC',j[0],v,str(e)[:120],flush=True)
        print(planche(j),flush=True)

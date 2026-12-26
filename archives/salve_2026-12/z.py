"""z.py ARK VUE x0-x1 y0-y1 [w] : zoom en % de la double page ; plusieurs zooms separes par des arguments ARK:VUE:x0-x1:y0-y1"""
import sys
from PIL import Image
D='/tmp/claude-1000/s/968054582018/scratchpad/d25/'; w=1200; T=[]
for a in sys.argv[2:]:
    k,v,x,y=a.split(':'); im=Image.open(f'{D}{k}_{v}.jpg').convert('RGB'); W,H=im.size
    x0,x1=[int(float(i)*W/100) for i in x.split('-')]; y0,y1=[int(float(i)*H/100) for i in y.split('-')]
    im=im.crop((x0,y0,x1,y1)); T.append(im.resize((w,int(im.height*w/im.width))))
M=Image.new('RGB',(w,sum(i.height+12 for i in T)),'red'); y=0
for i in T: M.paste(i,(0,y)); y+=i.height+12
o=D+sys.argv[1]+'.jpg'; M.save(o,quality=80); print(o,M.size)

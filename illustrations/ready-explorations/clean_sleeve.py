"""Removes the leftover of a stray hand from the shop owner's sleeve in Toast 1 (R7, upscaled 3288 x 4096): whites the patch and continues the
sleeve's own staggered dots. Usage: python3 clean_sleeve.py IN OUT"""
import sys
from PIL import Image,ImageDraw
a=Image.open(sys.argv[1]).convert('RGB');s=a.width/410;ox,oy=int(315*s),int(145*s);k=60*s/900;U=8
x0,y0,x1,y1=[int(v) for v in (ox+340*k,oy+250*k,ox+560*k,oy+470*k)]
p=a.crop((x0,y0,x1,y1)).resize(((x1-x0)*U,(y1-y0)*U),Image.LANCZOS);d=ImageDraw.Draw(p)
T=lambda x,y:((ox+x*k-x0)*U,(oy+y*k-y0)*U)
d.polygon([T(*q) for q in [(362,310),(396,272),(470,272),(540,456),(400,456),(388,420),(358,376)]],fill='white')
rows={288:[416,452],325:[391,430,468],362:[370,409,449,486],400:[391,430,469,503],437:[404,443,482,519]}
c=(8,18,62)
for y,xs in rows.items():
    for i,x in enumerate(xs):
        r=6.3 if i==len(xs)-1 else 5.2;X,Y=T(x,y);R=r*k*U;d.rounded_rectangle((X-R,Y-R,X+R,Y+R),R*.7,fill=c)
a.paste(p.resize((x1-x0,y1-y0),Image.LANCZOS),(x0,y0));a.save(sys.argv[2])

"""Across the sun: replaces the bird's reflection with a true mirror of the bird, printed as navy dots on the same square grid as the sun's reflection.
Usage: python3 mirror_reflection.py UPSCALED.png OUT.png   (4096 x 4096)"""
import sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im).astype(float);r,g,b=a[...,0],a[...,1],a[...,2]
mx,mn=a.max(2),a.min(2);sat=(mx-mn)/np.maximum(mx,1);gold=(r>b+40)&(r>120);navy=(a.mean(2)<170)&~gold
rows=navy.mean(1);cand=np.where(rows>0.8)[0];y0,y1=cand[0],cand[-1];print('line',y0,y1)
# 1. below the line: keep only the gold dots
low=a[y1+6:];gl=gold[y1+6:]|((r[y1+6:]-b[y1+6:])>14);low[~gl]=255;a[y1+6:]=low
out=Image.fromarray(a.astype(np.uint8))
# 2. mirror the bird's tone, squeezed to 55 percent, and fade it
c=0.55;tone=Image.fromarray((navy[:y0]*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(16))
h=int(y0*c);t=np.asarray(tone.transpose(Image.FLIP_TOP_BOTTOM).resize((W,h),Image.BILINEAR)).astype(float)/255
p=28.0;U=2;d=ImageDraw.Draw(L:=Image.new('L',(W*U,(H-y1-6)*U),0));top=y1+6;span=H-top
j=0
while True:
    y=14+j*p
    if y>=min(h,span)-20: break
    f=max(0,1-y/(span*0.92))**0.8
    for i in range(int(W/p)):
        x=14+i*p;v=t[int(y),int(x)]
        if v>0.12:
            R=min(0.41,0.46*np.sqrt(v))*p*(0.02+0.86*f)
            if R>2.2: d.rounded_rectangle(((x-R)*U,(y-R)*U,(x+R)*U,(y+R)*U),R*U*0.55,fill=255)
    j+=1
L=L.resize((W,span),Image.LANCZOS)
# the gold dots do not show under the bird: clear a soft mask first
m=Image.fromarray(((np.pad(t,((0,max(0,span-h)),(0,0)))[:span]>0.12)*255).astype(np.uint8))
out.paste((255,255,255),(0,top),m);out.paste((16,26,60),(0,top),L);out.save(sys.argv[2])

"""Rounds the two square-cut ends of a treeline, scalloped like the crowns; the cone above is left alone. Izalco, Dec 29, 2026."""
import sys
import numpy as np
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).copy();H,W,_=a.shape;y0=2896
nv=(a[:y0].astype(int).mean(2)<170);xs=np.where(nv[2600:2880].any(0))[0];L,Rr=xs[0],xs[-1]
yy,xx=np.mgrid[2300:y0-4,0:W]
def cut(d,w,h,ph):
    t=(y0-yy)/h; e=w*(1-np.sqrt(np.clip(1-np.minimum(t,1)**2,0,1)))+12*np.abs(np.sin(t*6+ph))*(t>.1)
    return (t<=1)&(d<e)
z=cut(xx-L,190,345,0)|cut(Rr-xx,150,185,1)
a[2300:y0-4][z]=255;Image.fromarray(a).save(sys.argv[2])

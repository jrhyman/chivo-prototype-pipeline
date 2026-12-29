"""For any subject in front of the halftone sun: throws away everything the generator drew under the horizon and prints a new reflection,
the subject in navy and the sun in gold, both true mirrors squeezed to 55 percent, on one square grid. Nothing of the reference picture's
reflection is kept (keeping its gold dots left the bird's outline cut out of them; Jeff, Dec 27, 2026: "wait the shadow is the bird").
Usage: python3 mirror_subject.py UPSCALED.png OUT.png [FADE]   [--floor 0.2] [--fill-to X] [--fill-top Y] [--scale 1]   (4096 x 4096; FADE = where the reflection ends, as a share of the space under the line)
--floor: least tone of the reflection inside the subject's outline, for pale walls and ash that would otherwise leave holes (landscapes, Dec 29, 2026);
--fill-to: the outline is only filled left of this x (palms on the right stay open);
--scale: height of the reflection as a share of the subject; 1 is a true mirror, every slope at its real angle (Jeff, Dec 29, 2026: the squeezed
ones "are incorrect"); the default .55 is what the drawings up to build 855 have;
--fade-power: below .8 the reflection stays visible longer before it fades;
--fill-top: ink above this y does not fill what is under it (palm crowns over a roof)."""
import sys
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
def opt(n,d):
    if n in sys.argv:
        i=sys.argv.index(n);v=float(sys.argv[i+1]);del sys.argv[i:i+2];return v
    return d
FLOOR=opt('--floor',0);FILLTO=int(opt('--fill-to',10**6));FILLTOP=int(opt('--fill-top',0))
C=opt('--scale',.55);POW=opt('--fade-power',.8)
FADE=float(sys.argv[3]) if len(sys.argv)>3 else 0.72
im=Image.open(sys.argv[1]).convert('RGB');W,H=im.size;a=np.asarray(im).astype(np.float32).copy();r,g,b=a[...,0],a[...,1],a[...,2]
gold=(r>b+40)&(r>120);navy=(a.mean(2)<170)&~gold
rows=navy.mean(1);cand=[y for y in range(int(H*.55),H) if rows[y]>0.8];y1=cand[-1];y0=max(cand[0],y1-12);top=y1+6;span=H-top;print('line',y0,y1)
body=np.zeros((y0,W),bool)
if FLOOR:
    import cv2
    top_ink=cv2.morphologyEx(navy[:y0].astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))
    top_ink[:FILLTOP]=0
    body=np.maximum.accumulate(top_ink,0)>0;body[:,FILLTO:]=False
# the sun as a circle: least squares on the outermost gold of each row above the line
ys=[y for y in range(0,y0,8) if gold[y].sum()>60];pts=[]
for y in ys:
    x=np.where(gold[y])[0];pts+=[(x[0],y),(x[-1],y)]
P=np.array(pts,float)
for _ in range(6):
    A=np.c_[2*P,np.ones(len(P))];s=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0];cx,cy=s[:2];R0=(s[2]+cx*cx+cy*cy)**.5
    d=np.hypot(P[:,0]-cx,P[:,1]-cy)-R0;P=P[np.abs(d)<max(25,1.2*d.std())]
print('sun',round(cx),round(cy),round(R0),len(P))
c=C;h=int(y0*c)
flip=lambda m,bl:np.asarray(m.filter(ImageFilter.GaussianBlur(bl)).transpose(Image.FLIP_TOP_BOTTOM).resize((W,h),Image.BILINEAR)).astype(float)/255
navy[y0-22:y0][:,navy[y0-60:y0-22].sum(0)==0]=False  # the soft upper edge of the horizon line is not part of the subject
subj=flip(Image.fromarray((navy[:y0]*255).astype(np.uint8)),16)
fl=flip(Image.fromarray((body*255).astype(np.uint8)),6);subj=np.maximum(subj,np.where(fl>.5,FLOOR,0))
sun=Image.new('L',(W,y0),0);ImageDraw.Draw(sun).ellipse((cx-R0,cy-R0,cx+R0,cy+R0),fill=255);sn=np.asarray(sun).copy()
import cv2
dist=cv2.distanceTransform((~gold[:y0]).astype(np.uint8),cv2.DIST_L2,5);solid=cv2.dilate((dist>58).astype(np.uint8),np.ones((61,61),np.uint8));sn[solid>0]=0  # white parts of the subject (petals, foam) hide the sun in the mirror too
sun=flip(Image.fromarray(sn),4)
p=28.0;U=2;N=Image.new('L',(W*U,span*U),0);G=Image.new('L',(W*U,span*U),0);dn,dg=ImageDraw.Draw(N),ImageDraw.Draw(G);j=0
while True:
    y=14+j*p
    if y>=min(h,span)-20: break
    f=max(0,1-y/(span*FADE))**POW
    for i in range(int(W/p)):
        x=14+i*p;v=subj[int(y),int(x)]
        if v>.12: d,R=dn,min(.41,.46*v**.5)*p*(.02+.86*f)
        elif sun[int(y),int(x)]>.5: d,R=dg,.36*p*(.02+.86*f)
        else: continue
        if R>2.2: d.rounded_rectangle(((x-R)*U,(y-R)*U,(x+R)*U,(y+R)*U),R*U*.55,fill=255)
    j+=1
out=Image.fromarray(a.astype(np.uint8));out.paste((255,255,255),(0,top,W,H))
out.paste((249,174,0),(0,top),G.resize((W,span),Image.LANCZOS));out.paste((16,26,60),(0,top),N.resize((W,span),Image.LANCZOS));out.save(sys.argv[2])

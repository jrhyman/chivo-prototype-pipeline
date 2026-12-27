"""Identity verified (B1): redraw the portrait with clean staggered dots. The generated one had smeared dots on the cheek, chin and shoulder
(Jeff, Dec 27, 2026: "there is some blurring in the face profile fix that"). The silhouette is the generated one, closed, smoothed and made
symmetrical; the top and left card edges get evenly spaced dots. Usage: clean_portrait.py IN_up_snap.png OUT_up_snap.png"""
import sys,cv2,numpy as np
im=cv2.imread(sys.argv[1]);H,W=im.shape[:2];k=W/1232
box=lambda x0,y0,x1,y1:[round(v*k) for v in (x0,y0,x1,y1)]
x0,y0,x1,y1=box(208,256,462,520)            # the portrait only
sub=im[y0:y1,x0:x1].copy();ink=(sub.min(2)<128).astype(np.uint8)*255
n=round(7*k)|1;m=cv2.morphologyEx(cv2.copyMakeBorder(ink,60,60,60,60,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)))
c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);b=max(c,key=cv2.contourArea);m=np.zeros_like(m);cv2.drawContours(m,[b],-1,255,-1)
f=m.astype(np.float32)/255;xs=np.where(f.any(0))[0];cx=(xs[0]+xs[-1])/2
flip=cv2.warpAffine(f,np.float32([[-1,0,2*cx],[0,1,0]]),(f.shape[1],f.shape[0]));f=(f+flip)/2
yb=np.where(f.max(1)>.5)[0][-1]
g=cv2.GaussianBlur(cv2.copyMakeBorder(f[:yb+1],0,200,0,0,cv2.BORDER_REPLICATE),(0,0),4.5*k)[:f.shape[0]];mask=(g>.5);mask[yb+1:]=False
SS=4;P=9.3*k;R=P*.866;hh,ww=mask.shape
big=np.zeros((hh*SS,ww*SS),np.uint8)
rows=round((yb-0)/R)+3
for i in range(rows):
    y=yb-R*.5-i*R
    for j in range(-60,61):
        x=cx+(j+(.5 if i%2 else 0))*P
        if not(-P<x<ww+P and -P<y<hh+P): continue
        t=np.clip(((x-cx)/(ww*.45)+(y-hh*.5)/(hh*.45))/2,-1,1)   # light from the upper left
        r=P*(.425+.035*t);cv2.circle(big,(round(x*SS*16),round(y*SS*16)),round(r*SS*16),255,-1,cv2.LINE_AA,4)
mb=cv2.resize(mask.astype(np.float32),(ww*SS,hh*SS),interpolation=cv2.INTER_LINEAR);mb=cv2.GaussianBlur(mb,(0,0),SS*2)>.5
a=cv2.resize((big*mb).astype(np.uint8),(ww,hh),interpolation=cv2.INTER_AREA).astype(np.float32)/255
a=a[60:-60,60:-60,None];navy=np.float32([60,26,16])
im[y0:y1,x0:x1]=np.clip(255*(1-a)+navy*a,0,255).astype(np.uint8)
# the card's top edge: two rows of even dots, staggered
def wipe(b): X0,Y0,X1,Y1=box(*b);im[Y0:Y1,X0:X1]=255
def dots(pts):
    for x,y,r in pts: cv2.circle(im,(round(x*k*16),round(y*k*16)),round(r*k*16),(60,26,16),-1,cv2.LINE_AA,4)
TX0,TX1=188.,775.
wipe((TX0-3,191,TX1+4,209))
p=8.1;n=int((TX1-TX0)/p)
dots([(TX0+i*p,195.7,1.75) for i in range(n+1)]+[(TX0+(i+.5)*p,202.7,.95) for i in range(n)])
cv2.imwrite(sys.argv[2],im)
# two smudged spots on the bottom edge: copied from the clean dots beside them, a whole number of dots away
im=cv2.imread(sys.argv[2]);row=(im[round(549*k),round(350*k):round(440*k)].min(1)<128).astype(float);row-=row.mean()
ac=np.correlate(row,row,'full')[len(row)-1:];lo=round(6*k);pp=lo+int(ac[lo:round(11*k)].argmax())
for u0,u1,s in ((296,328,5),(446,464,3)):
    X0,X1,Y0,Y1=round(u0*k),round(u1*k),round(540*k),round(560*k);im[Y0:Y1,X0:X1]=im[Y0:Y1,X0+s*pp:X1+s*pp].copy()
cv2.imwrite(sys.argv[2],im)

"""Reprints the cone and the sun of the Izalco drawing with perfect circles (Jeff, Dec 29, 2026: "some of the circles in the volcano are squished").
The tone comes from the drawing; every dot of the slope is a true circle on one staggered grid, never cut by the outline and never touching its neighbour.
The treetops are left as they are, inside a hand-traced outline. Usage: python3 round_dots.py IN.png OUT.png   (4096 px, before mirror_subject.py)"""
import sys,math
import numpy as np,cv2
from PIL import Image,ImageDraw
a=np.asarray(Image.open(sys.argv[1]).convert('RGB'));H,W,_=a.shape;y0=2896;NV=(16,26,60);GD=(249,174,0)
r,b=a[...,0].astype(int),a[...,2].astype(int);gold=(r>b+40)&(r>120);navy=(a.astype(int).mean(2)<170)&~gold;navy[y0:]=False
T=[(50,360),(66,260),(80,232),(100,220),(116,198),(135,180),(160,184),(190,180),(212,180),(225,164),(255,153),(285,153),(300,164),(318,176),(335,194),(355,188),(358,150),(362,116),(385,106),(405,110),(420,98),(450,88),(475,82),(500,92),(518,108),(518,150),(526,168),(543,143),(560,132),(585,128),(605,138),(640,144),(658,158),(662,183),(685,178),(705,193),(713,168),(735,153),(760,146),(800,146),(850,143),(892,158),(912,178),(920,206),(950,200),(985,210),(1010,203),(1045,198),(1072,213),(1087,238),(1110,238),(1135,230),(1165,238),(1180,223),(1198,210),(1223,193),(1228,176),(1253,153),(1280,138),(1310,136),(1337,153),(1362,178),(1400,176),(1432,178),(1462,198),(1482,220),(1500,208),(1525,196),(1550,193),(1568,173),(1588,153),(1615,146),(1652,158),(1682,193),(1700,183),(1740,180),(1772,188),(1797,203),(1832,208),(1862,223),(1892,243),(1922,238),(1947,253),(1962,290),(1990,360)]
m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([(x*2,2200+y*2) for x,y in T],fill=255);tree=np.asarray(m)>0
# dots of the old slope that the traced outline cuts through go too
ring=tree&~(cv2.erode(tree.astype(np.uint8),np.ones((5,5),np.uint8))>0);ring[y0-40:]=False;_n,_l,_s,_c=cv2.connectedComponentsWithStats((navy&tree).astype(np.uint8))
bad=[i for i in np.unique(_l[ring]) if i and _s[i,4]<1500];a=a.copy();a[np.isin(_l,bad)]=255;a[cv2.dilate(np.isin(_l,bad).astype(np.uint8),np.ones((5,5),np.uint8))>0]=255
cl=cv2.morphologyEx(navy.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));has=cl.any(0);env=np.where(has,cl.argmax(0),y0).astype(np.float32)
yy=np.arange(H)[:,None]
# straight flanks by a wide median, the crater rim kept as drawn
flank=cv2.GaussianBlur(cv2.medianBlur(env[None].astype(np.float32),5),(0,0),6)[0]
import scipy.ndimage as nd
fl=nd.gaussian_filter1d(nd.median_filter(env,121),70)
rim=nd.gaussian_filter1d(env,9);xs=np.where(env<1475)[0];xl,xr=xs[0],xs[-1];print('rim',xl,xr)
t=np.clip(np.minimum(np.arange(W)-xl,xr-np.arange(W))/60,0,1);u=np.clip(np.minimum(np.arange(W)-xl+260,xr+260-np.arange(W))/260,0,1);u=u*u*(3-2*u);out_e=nd.gaussian_filter1d(fl*(1-u)+rim*u,5)
cone=(yy>=out_e[None])&(yy<y0)&~tree
# tone inside the cone, evened out
M=cone.astype(np.float32);num=cv2.GaussianBlur(navy.astype(np.float32)*M,(0,0),40);den=cv2.GaussianBlur(M,(0,0),40);v=num/np.maximum(den,1e-3)
U=2;img=Image.fromarray(np.where((cone|(yy<y0)&~tree)[...,None],255,a).astype(np.uint8)).resize((W*U,H*U),Image.LANCZOS);d=ImageDraw.Draw(img)
circ=lambda x,y,R,c:d.ellipse(((x-R)*U,(y-R)*U,(x+R)*U,(y+R)*U),fill=c)
# sun: regular staggered grid, radius falling from top to bottom as drawn
n,lab,st,ce=cv2.connectedComponentsWithStats(gold[:y0].astype(np.uint8))
G=[(ce[i][1],(st[i,4]/math.pi)**.5) for i in range(1,n) if st[i,4]>600];G=[g for g in G];ys=np.array([g[0] for g in G]);rs=np.array([g[1] for g in G]);k=np.polyfit(ys[rs>np.median(rs)*.8],rs[rs>np.median(rs)*.8],2)
cx,cy,R0=2040,1695,1200;P=69.;Q=P*.866;j=0;dc=cv2.distanceTransform((~(cone|tree)).astype(np.uint8),cv2.DIST_L2,5)
y=cy-R0-6
while y<cy+R0:
    for i in range(-20,21):
        x=cx+(i+(j%2)*.5)*P;R=min(float(np.polyval(k,y)),P*.45)
        if math.hypot(x-cx,y-cy)>R0+R*.8 or not 0<=int(y)<y0: continue
        if y<out_e[int(x)]+R*1.6: circ(x,y,R,GD)   # the white collar below cuts it, so the gap along the slope is even
    y+=Q;j+=1
_a=np.asarray(img).copy();_y,_x=np.mgrid[0:y0*U,0:W*U];_g=(_a[:y0*U,:,0].astype(int)>_a[:y0*U,:,2].astype(int)+20)&(np.hypot(_x-cx*U,_y-cy*U)>R0*U);_a[:y0*U][_g]=255;img=Image.fromarray(_a)
# white collar, then the cone
poly=[(x*U,out_e[x]*U) for x in range(W) if has[x]]+[(W*U,y0*U),(0,y0*U)]
sun=np.asarray(img);collar=cv2.resize(np.clip((11.5-dc)*127+127,0,255).astype(np.uint8),(W*U,H*U),interpolation=cv2.INTER_LINEAR)>127;collar[y0*U:]=False
tr=cv2.resize(tree.astype(np.uint8),(W*U,H*U))>0;sun=sun.copy();sun[collar&~tr]=255;base=sun.copy();img=Image.fromarray(sun);d=ImageDraw.Draw(img)
dt=cv2.distanceTransform((~tree).astype(np.uint8),cv2.DIST_L2,5)
p=25.;q=p*.866;j=0;y=1300.
while y<y0:
    for i in range(int(W/p)+1):
        x=(i+(j%2)*.5)*p;xi,yi=int(x),int(y)
        if xi>=W: continue
        # a dot that the slope's edge cuts through is printed up to the edge, so the edge reads as one straight line; at the trees only whole dots
        ex=float(out_e[xi]);tone=v[min(max(yi,int(ex)+24),y0-1),xi]
        R=min(11.6,max(3.2,(float(tone)*p*q/math.pi)**.5))
        if tree[yi,xi] or dt[yi,xi]<R*.8 or yi>=y0 or yi<ex-R or not has[xi]: continue
        circ(x,y,R,NV)
    y+=q;j+=1
# cut the dots along the edge
_a=np.asarray(img).copy();ed=np.interp((np.arange(W*U)+.5)/U-.5,np.arange(W),out_e)*U;_y=np.arange(H*U)[:,None];_n=(_y<ed[None])&~tr;_a[_n]=base[_n];img=Image.fromarray(_a);d=ImageDraw.Draw(img)
# the crater rim
for x in range(1,W):
    if t[x]>0:
        w=18*min(1,t[x]*1.6)*(1+.35*math.sin(x*.045)+.25*math.sin(x*.11+1));d.polygon([((x-1)*U,out_e[x-1]*U),(x*U,out_e[x]*U),(x*U,(out_e[x]+w)*U),((x-1)*U,(out_e[x-1]+w)*U)],fill=NV)
img.resize((W,H),Image.LANCZOS).save(sys.argv[2])

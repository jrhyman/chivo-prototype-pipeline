"""Surfer, second version: redraws only the damaged gold dots of the sun as whole circles. Each new dot sits midway between its two neighbours in the
intact row next to it, so the drawing's own uneven spacing is kept (Dec 29, 2026). python3 round_gold.py IN OUT"""
import sys,numpy as np,cv2
from PIL import Image
a=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(np.float32).copy();H,W=a.shape[:2];r,g,b=a[...,0],a[...,1],a[...,2]
gold=(r>b+30)&(r>90);gold[2780:]=False;navy=(a.mean(2)<170)&~gold
cx,cy,R=1850,1868,1035
out=a.copy();GOLD=np.array((249,174,0),float)
# 1. pinholes inside a single dot
n,l,s,c=cv2.connectedComponentsWithStats(gold.astype(np.uint8),connectivity=4);sol={}
for i in range(1,n):
    x,y,w,h,A=s[i]
    if A<120 or w>80 or h>80: continue
    m=(l[y:y+h,x:x+w]==i).astype(np.uint8);pad=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT);ff=pad.copy();cv2.floodFill(ff,None,(0,0),1)
    hole=(ff==0)[1:-1,1:-1]
    if .85<w/h<1.18 and A+hole.sum()>.73*w*h:
        sol[i]=(c[i][0],c[i][1],((A+hole.sum())/np.pi)**.5,hole.sum()/A)
        if hole.any():
            z=out[y:y+h,x:x+w];z[cv2.dilate(hole.astype(np.uint8),np.ones((5,5)))>0]=GOLD
S=np.array(list(sol.values()));yy,xx=np.mgrid[0:H,0:W]
nn,nl,ns,nc=cv2.connectedComponentsWithStats(navy.astype(np.uint8),connectivity=4)
def row(yc,rad,prev,mode):
    """centres of the row at yc, from the neighbouring row"""
    prev=np.sort(prev);cand=list((prev[1:]+prev[:-1])/2);p=np.median(np.diff(prev));cand=([] if mode else [cand[0]-3*p,cand[0]-2*p])+[cand[0]-p]+cand+[cand[-1]+p];res=[]
    for x in cand:
        q=S[(np.abs(S[:,0]-x)<20)&(np.abs(S[:,1]-yc)<8)]
        if len(q): x,y=q[0,:2]
        else: y=yc
        res.append(x)
        if mode and not(ZONE[yc][0]<x<ZONE[yc][1]): continue
        if len(q) and abs(q[0,2]-rad)<4 and q[0,3]<.02: continue
        if np.hypot(x-cx,y-cy)>R+rad*.4: continue
        ya,yb,xa,xb=[int(v) for v in (y-rad-6,y+rad+7,x-rad-6,x+rad+7)];D=np.hypot(xx[ya:yb,xa:xb]-x,yy[ya:yb,xa:xb]-y);M=D<rad+5
        gf=(gold[ya:yb,xa:xb]&M).sum()/M.sum();nf=(navy[ya:yb,xa:xb]&M).sum()/M.sum()
        if gf<.14 or nf>.4: 
            if mode and gf<.14: out[ya:yb,xa:xb][M&gold[ya:yb,xa:xb]]=255
            continue
        sub=nl[ya:yb,xa:xb];blk=out[ya:yb,xa:xb];keep=np.zeros_like(M)
        for t in np.unique(sub[M]):
            if t and int(t) not in dead:
                inside=((sub==t)&M).sum()
                if inside<.5*ns[t,4]: keep|=sub==t
        old=blk.copy();blk[M]=255
        k=np.clip(rad+.5-D,0,1)*np.clip(R+.5-np.hypot(xx[ya:yb,xa:xb]-cx,yy[ya:yb,xa:xb]-cy),0,1)
        blk[:]=blk*(1-k[...,None])+GOLD*k[...,None];blk[keep]=old[keep];cnt[0]+=1
    return np.array(res)
dead=set()
# loose gold crumbs above the rim, and the navy crumbs stuck to them
cr=gold&(np.hypot(xx-cx,yy-cy)>R+10)&(yy<960)&(xx>1430)&(xx<2150);big=cv2.dilate(cr.astype(np.uint8),np.ones((9,9)))>0
for t in np.unique(nl[big]):
    if t and (ns[t,4]<160 or ((nl==t)&big).sum()>.5*ns[t,4]): dead.add(int(t));out[cv2.dilate((nl==t).astype(np.uint8),np.ones((5,5)))>0]=255
z=big&~navy&(np.hypot(xx-cx,yy-cy)>R+1);out[z]=255
cnt=[0];ZONE={1165:(0,0),1115:(0,0),1062:(1600,2000),1010:(1580,2010),961:(1540,2040),911:(1380,2160),861:(1380,2160)}  # the damaged patch, row by row
base=lambda y:np.sort(S[np.abs(S[:,1]-y)<14][:,0])
pr=base(1220);pr=pr[(pr>1000)&(pr<2700)]
# the longest unbroken run
def run(p):
    d=np.diff(p);cut=np.where(d>1.5*np.median(d))[0];seg=np.split(p,cut+1);return max(seg,key=len)
pr=run(pr);print('start',len(pr))
for y,rad in ((1165,28.7),(1115,28.6),(1062,28.5),(1010,28.3),(961,28),(911,28),(861,28)): pr=row(y,rad,pr,1)
pr=run(base(2329));print('start',len(pr),pr.min(),pr.max())
for y,rad in ((2379,17.1),(2427,15.8),(2474,13.5),(2519,11)): pr=row(y,rad,pr,0)
for x,y,rad in ((924,2379,17.1),(954,2427,15.8),(1017,2427,15.8),(990,2474,13)):   # the ringed dots at the lower left
    D=np.hypot(xx-x,yy-y);out[D<rad+4]=255;k=np.clip(rad+.5-D,0,1)[...,None];out=out*(1-k)+GOLD*k
o=out;g2=(o[...,0]>o[...,2]+30)&(o[...,0]>90);n2,l2,s2,c2=cv2.connectedComponentsWithStats(g2.astype(np.uint8))
for i in range(1,n2):   # slivers left between redrawn dots
    X,Y_=c2[i]
    if s2[i,4]<230 and ((Y_<1100 and 1500<X<2100 and np.hypot(X-cx,Y_-cy)<R-14) or (2490<Y_<2650 and X<1750)): out[cv2.dilate((l2==i).astype(np.uint8),np.ones((5,5)))>0]=255
print('redrawn',cnt[0]);Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(sys.argv[2])

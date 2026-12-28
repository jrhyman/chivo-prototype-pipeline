# The Error illustration with the cloud behind the umbrella (build 845). Run umbrella_layers.py first (writes layers.npz in the current folder), then this.
# Writes oC2.png, kept as illustrations/masters/ERROR_UMBRELLA_C1_cloud_behind_up_alpha.png; resized to 990 px tall it is error_illus_cloud_behind_alpha@3x.png.
import numpy as np, sys
from PIL import Image
from scipy import ndimage as nd
Z=np.load('layers.npz'); fg,bg,sil=Z['fg'],Z['bg'],Z['sil']; H,W=sil.shape; K=3.19; G=2150; X=lambda x:int(107+K*x); Y=lambda y:int(42+K*y)
NAVY=(16,26,60)
bi=bg[...,3]>40; lab,n=nd.label(nd.distance_transform_edt(~bi)<=13); ob=nd.find_objects(lab); size=nd.sum(bi,lab,range(1,n+1)); C=int(np.argmax(size))+1
halo=nd.distance_transform_edt(~sil)<=5
def make(name,dx,dy,cx):
    DX,DY=int(dx*K),int(dy*K); out=np.zeros((H,W+1200,4),np.uint8); ox=600; drop=[]
    keep=np.zeros(n+1,bool)
    for i,o in enumerate(ob,1):
        if i==C: keep[i]=True; continue
        y0,y1,x0,x1=o[0].start+DY,o[0].stop+DY,o[1].start+DX,o[1].stop+DX
        small_near_cloud=False
        dry=x1>X(424) and x0<X(738) and y1>Y(232)          # nothing falls under the umbrella
        keep[i]=not(dry or y1>Y(636) or x1>X(918))
        if keep[i] and halo[max(0,y0):min(H,y1),max(0,x0):min(W,x1)].any(): keep[i]=False
    L=np.where(keep[lab][...,None],bg,0).astype(np.uint8); s=np.zeros((H,W,4),np.uint8); s[DY:,DX:]=L[:H-DY,:W-DX]; s[halo]=0; s[Y(272):,X(478):X(738)]=0
    # a dot cut by the outline looks like dirt: drop the slivers it leaves
    a=s[...,3]>60; l2,m=nd.label(a); before=nd.sum(a,l2,range(1,m+1)); edge=np.unique(l2[(nd.binary_dilation(halo,iterations=2))&a]); med=np.median(before)
    kill=[e for e in edge if e and before[e-1]<med*.45]; s[np.isin(l2,kill)]=0
    base=Image.fromarray(s); base.alpha_composite(Image.fromarray(fg)); out[:,ox:ox+W]=np.asarray(base)
    r=np.where(fg[G,:,3]>128)[0]; th=np.where(fg[:,r.min()+40,3]>128)[0]; prof=fg[th.min()-2:th.max()+3,r.min()+40].copy(); out[th.min()-2:th.max()+3,:ox+r.min()+30]=prof[:,None]; out[th.min()-2:th.max()+3,ox+r.max()-30:]=prof[:,None]
    al=out[...,3]; top=np.where((al>40).any(1))[0].min()-6; bot=Y(832); c=ox+X(cx); hw=int(560*K); im=Image.fromarray(out[top:bot,max(0,c-hw):c+hw]); im.save(name+'.png'); print(name,im.size,'units high',round((bot-top)/K),'kept rain',int(keep.sum()))
make('oC2',118,108,508)  # cloud moved right and down, centre of the picture (units of the first placed file)

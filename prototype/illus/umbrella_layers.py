import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
M=Image.open('/home/claude/chivo-prototype-pipeline/illustrations/masters/ERROR_UMBRELLA_C1_up_alpha.png'); A=np.asarray(M).copy(); al=A[...,3]; H,W=al.shape
K=3.19; X=lambda x:107+K*x; Y=lambda y:42+K*y; G=2150
# region that holds the man and the umbrella (placed-file units)
poly=[(417,248),(432,226),(450,206),(475,186),(505,168),(540,155),(566,150),(570,143),(584,143),(588,150),(618,152),(650,160),(680,175),(704,196),(722,226),(735,254),(735,262),(700,270),(735,330),(735,662),(545,662),(545,420),(530,400),(530,330),(556,318),(540,282),(470,274),(462,262)]
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon([(X(a),Y(b)) for a,b in poly],fill=255); R=np.asarray(m)>0
ink=al>60; man=R&ink; man[G-8:]=False
# silhouette: close the gaps between dots, fill holes, drop specks
r=26; pad=60; q=np.pad(man,pad)
dist=nd.distance_transform_edt(~q); big=dist<=r; big=nd.binary_fill_holes(big) if False else big
sil=nd.distance_transform_edt(big)>r-1; sil=sil[pad:-pad,pad:-pad]
lab,n=nd.label(sil); sz=nd.sum(sil,lab,range(1,n+1)); keep=np.zeros(n+1,bool); keep[1:]=sz>4000; sil=keep[lab]
# fill only small holes (light areas of the shirt), keep the opening under the umbrella
hol,n=nd.label(~sil); sz=nd.sum(~sil,hol,range(1,n+1)); print('holes',sorted(sz)[-6:]); f=np.zeros(n+1,bool); f[1:]=sz<30000; sil|=f[hol]
fg=A.copy(); fg[...,3]=np.where((R|(np.arange(H)[:,None]>=G-8)),al,0)
bg=A.copy(); bg[...,3]=np.where(R|(np.arange(H)[:,None]>=G-8),0,al)
np.savez_compressed('layers.npz',fg=fg,bg=bg,sil=sil)
v=np.zeros((H,W,3),np.uint8)+255; v[sil]=(255,205,205); 
o=Image.fromarray(v).convert('RGBA'); o.alpha_composite(Image.fromarray(fg)); b=Image.new('RGBA',(W,H),'white'); b.alpha_composite(Image.fromarray(bg))
S=Image.new('RGB',(2000,680),'white'); S.paste(o.resize((1000,675)).convert('RGB'),(0,0)); S.paste(b.resize((1000,675)).convert('RGB'),(1000,0)); S.save('lay.png')

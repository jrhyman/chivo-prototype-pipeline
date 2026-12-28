"""The ID card with the magnifying glass, centred left to right by visual weight (Jeff, Dec 27, 2026: "this illustration does not feel optically
centered"). The picture was centred by its ground line, so the card sat 7.6% of the width right of the middle. Room is added on the right until
the ink above the line is centred, and the ground line is carried across it. Usage: recentre.py IN_tight.png OUT.png"""
import sys,numpy as np
from PIL import Image
im=Image.open(sys.argv[1]).convert('RGBA');a=np.asarray(im).copy();H,W=a.shape[:2]
rgb=a[:,:,:3].astype(float);al=a[:,:,3:]/255.;d=(765-(rgb*al+255*(1-al)).sum(2))/765
g=int((d>.5).mean(1).argmax());o=d[:g-3];c=(o.sum(0)*np.arange(W)).sum()/o.sum();add=int(round(2*(c-W/2)))
out=np.zeros((H,W+add,4),np.uint8);out[:,:W]=a
# the bare line, taken left of its right end, continued to the new edge
col=a[:,W-30].copy();rows=np.where(col[:,3]>0)[0];rows=rows[abs(rows-g)<8]
for y in rows: out[y,W-30:]=col[y]
Image.fromarray(out).save(sys.argv[2]);print('width',W,'->',W+add,'height',H)

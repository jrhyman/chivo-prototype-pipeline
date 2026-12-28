"""Verified businessman, pose "putting it away" (Jeff, Dec 27, 2026: "agree lets do it"): the generated card was a lump with a broken edge. It is redrawn as a
real ID card: straight edges, rounded corners, tilted 10 degrees, held by the fingertips (they stay in front), its far end behind the lapel, with two navy lines unless --plain (Jeff, build 847: "i dont like the lines on the card lets remove them"; the placed file is --plain).
Usage: redraw_card.py IN_up_snap.png OUT_up_snap.png [--plain]   Works on the 4096 px master only."""
import sys,math
from PIL import Image,ImageDraw,ImageFilter,ImageChops
N=(16,26,60);G=(249,174,0);K=4;X,Y,W,H=2200,1500,340,400          # work window in the master, drawn at K times
im=Image.open(sys.argv[1]).convert('RGB');assert im.size==(4096,4096)
ox,oy=1600,1350                                                   # the coordinates below are in the 1350 x 1000 crop that starts here
P=lambda x,y:((x+ox-X)*K,(y+oy-Y)*K)
def mask(draw):
    m=Image.new('L',(W*K,H*K),0);draw(ImageDraw.Draw(m));return m
A=math.radians(10);TL=(709,226);L,HT=310,194;ux,uy=math.cos(A),math.sin(A)
pt=lambda a,b:P(TL[0]+a*ux-b*uy,TL[1]+a*uy+b*ux)                  # a along the card, b down the card
def rrect(d,a0,b0,a1,b1,r,f=255):
    pts=[]
    for cx,cy,s in((a1-r,b0+r,-90),(a1-r,b1-r,0),(a0+r,b1-r,90),(a0+r,b0+r,180)):
        pts+=[pt(cx+r*math.cos(math.radians(s+t)),cy+r*math.sin(math.radians(s+t))) for t in range(0,91,6)]
    d.polygon(pts,fill=f)
card=mask(lambda d:rrect(d,0,0,L,HT,20))
lapel=mask(lambda d:d.polygon([P(*q) for q in((600,150),(812,150),(846,232),(866,300),(878,370),(884,440),(886,520),(600,520))],fill=255))
hand=mask(lambda d:d.polygon([P(*q) for q in((560,150),(640,215),(672,240),(697,262),(714,284),(726,308),(728,326),(722,340),(708,349),(692,350),(677,344),(675,372),(678,408),(690,428),(690,520),(560,520))],fill=255))
vis=ImageChops.multiply(ImageChops.multiply(card,lapel),ImageChops.invert(hand))
win=im.crop((X,Y,X+W,Y+H)).resize((W*K,H*K),Image.LANCZOS)
# take the old card out: its gold becomes the lapel's shadow, solid navy
px=win.load();old=Image.new('L',win.size,0);o=old.load()
for y in range(win.height):
    for x in range(win.width):
        r,g,b=px[x,y]
        if r-b>60:o[x,y]=255
old=old.filter(ImageFilter.MaxFilter(9));win.paste(N,(0,0),old)
win.paste(G,(0,0),vis)
if '--plain' not in sys.argv:
    for b0,a0,a1 in((62,62,136),(104,62,114)):win.paste(N,(0,0),ImageChops.multiply(mask(lambda d:rrect(d,a0,b0,a1,b0+19,9)),vis))
im.paste(win.resize((W,H),Image.LANCZOS),(X,Y));im.save(sys.argv[2])

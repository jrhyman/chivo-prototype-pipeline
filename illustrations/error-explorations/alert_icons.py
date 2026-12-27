"""Alert icon options in the halftone style, drawn as dots. svg(kind, size): kind 1 navy disc, 2 gold disc with a dotted halo, 3 navy triangle."""
import math
N='#101A3C';G='#F9AE00'
def seg(px,py,ax,ay,bx,by):
    t=max(0,min(1,((px-ax)*(bx-ax)+(py-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2)));return math.hypot(px-ax-t*(bx-ax),py-ay-t*(by-ay))
def tri(x,y,r):   # signed distance to a rounded triangle, <0 inside
    c=0.17*r;P=[(0,-r+c),(0.95*r-c,0.72*r-c),(-0.95*r+c,0.72*r-c)]
    d=min(seg(x,y,*P[i],*P[(i+1)%3]) for i in range(3))
    s=[(P[(i+1)%3][0]-P[i][0])*(y-P[i][1])-(P[(i+1)%3][1]-P[i][1])*(x-P[i][0]) for i in range(3)]
    return (-d if min(s)>=0 else d)-c
def svg(kind,S,pitch=2.6):
    R=S/2;o=[];r={1:R*.94,2:R*.70,3:R*.98}[kind];oy={1:0,2:0,3:R*.12}[kind]
    k=r*(.80 if kind==3 else 1);w=.17*k;top,bot,dot=(-.44*k,.10*k,.42*k) if kind!=3 else (-.36*k,.20*k,.50*k)
    gl=lambda x,y:min(seg(x,y,0,top,0,bot)-w/2,math.hypot(x,y-dot)-w*.60)
    n=int(R/pitch)+2
    for j in range(-n,n+1):
        for i in range(-n,n+1):
            x,y=i*pitch,j*pitch;yy=y-oy
            if kind==2:
                d=math.hypot(x,y)
                if d<r+pitch*.55 or d>R: continue
                t=.55*(1-(d-r)/(R-r))**1.1+.03
            else:
                d=math.hypot(x,y)-r if kind==1 else tri(x,yy,r)
                if d>-pitch*.35 or gl(x,yy)<pitch*.62: continue
                l=(-x*.6-yy*.8)/r;t=max(.16,min(.86,.60-.42*l))
            o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>'%(x,y,min(pitch*.6,pitch*math.sqrt(t/math.pi)),N))
    if kind==2:o.append('<circle r="%.2f" fill="%s"/>'%(r,G))
    c=N if kind==2 else G
    o.append('<g transform="translate(0 %.2f)"><path d="M0 %.2fV%.2f" stroke="%s" stroke-width="%.2f" stroke-linecap="round"/><circle cy="%.2f" r="%.2f" fill="%s"/></g>'%(oy,top,bot,c,w,dot,w*.60,c))
    return '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="%g %g %g %g">%s</svg>'%(S,S,-R,-R,S,S,''.join(o))
if __name__=='__main__':
    for k in (1,2,3):
        for S in (84,152): open('icon%d_%d.svg'%(k,S),'w').write(svg(k,S))

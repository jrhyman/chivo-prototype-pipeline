"""Alert icon options without dots. Each fills a 100 x 100 box; svg(kind, size)."""
N='#101A3C';G='#F9AE00';P='#FDEBC4';B='#E8EBF4'
def bang(c,k=1.0,cx=50,cy=50):   # the exclamation mark, centred at cx, cy; k = 1 is 44 high
    return '<g transform="translate(%g %g) scale(%g)"><path d="M0 -17.5V6" stroke="%s" stroke-width="8.4" stroke-linecap="round"/><circle cy="19.4" r="5" fill="%s"/></g>'%(cx,cy,k,c,c)
CLOUD='M29 73a17.500 17.500 0 0 1-2.600-34.800A24 24 0 0 1 72 33.600 20 20 0 0 1 72.500 73Z'
K={
 1:('Gold disc','<circle cx="50" cy="50" r="42" fill="%s"/>'%G+bang(N,1.12)),
 2:('Gold disc, soft ring','<circle cx="50" cy="50" r="50" fill="%s"/><circle cx="50" cy="50" r="35" fill="%s"/>'%(P,G)+bang(N,.94)),
 3:('Navy disc','<circle cx="50" cy="50" r="42" fill="%s"/>'%N+bang(G,1.12)),
 4:('Line','<circle cx="50" cy="50" r="40" fill="none" stroke="%s" stroke-width="5"/>'%N+bang(G,1.05)),
 5:('Gold tile','<rect x="10" y="10" width="80" height="80" rx="22" fill="%s"/>'%G+bang(N,1.12)),
 6:('Cloud','<path d="%s" fill="%s"/>'%(CLOUD,N)+bang(G,.72,49,51)),
}
def svg(k,S): return '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 100 100" fill="none">%s</svg>'%(S,S,K[k][1])
if __name__=='__main__':
    for k in K: open('solid%d.svg'%k,'w').write(svg(k,100))

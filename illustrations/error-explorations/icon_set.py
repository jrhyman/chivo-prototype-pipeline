"""The icon set in Jeff's pick (gold disc, soft ring, Dec 27, 2026). 100 x 100 box: ring r 50 #FDEBC4, disc r 35 #F9AE00, navy glyph."""
N='#101A3C';G='#F9AE00';P='#FDEBC4'
L='stroke="%s" stroke-linecap="round" stroke-linejoin="round" fill="none"'%N
def g24(paths,w=1.9,size=38): # a 24-box line glyph centred
    k=size/24;return '<g transform="translate(%g %g) scale(%g)" stroke-width="%g" %s>%s</g>'%(50-size/2,50-size/2,k,w,L,''.join('<path d="%s"/>'%p for p in paths))
FACE=['M3 8V5.5A2.5 2.5 0 0 1 5.5 3H8','M16 3h2.5A2.5 2.5 0 0 1 21 5.5V8','M21 16v2.5a2.5 2.5 0 0 1-2.5 2.5H16','M8 21H5.5A2.5 2.5 0 0 1 3 18.5V16','M8.5 9.5v1.5','M15.5 9.5v1.5','M12 9.5v3.2a0.8 0.8 0 0 1-0.9 0.8','M8.6 16a4.8 4.8 0 0 0 6.8 0']
FING=['M6.5 5.2A8 8 0 0 1 12 3a8 8 0 0 1 8 8v2.5','M4 9.5A8 8 0 0 0 4 11v3a8 8 0 0 0 .6 3','M12 6.5A4.5 4.5 0 0 0 7.5 11v3a4.5 4.5 0 0 0 1 2.9','M16.5 11a4.5 4.5 0 0 0-1.3-3.2','M16.5 14.5a4.5 4.5 0 0 1-1.8 3.6','M12 10a1 1 0 0 1 1 1v4a6 6 0 0 1-1.6 4.1','M11 13.5v1a6.5 6.5 0 0 1-.9 3.3']
ICONS={
 'alert':'<path d="M50 33.6V55.600" stroke="%s" stroke-width="7.9" stroke-linecap="round"/><circle cx="50" cy="68.2" r="4.7" fill="%s"/>'%(N,N),
 'review':'<circle cx="50" cy="50" r="18.500" stroke-width="5" %s/><path d="M50 40V50.500L57 55" stroke-width="5" %s/>'%(L,L),
 'success':'<path d="M36 51.500L46 61.500L65 40" stroke-width="7.4" %s/>'%L,
 'progress':'<circle cx="50" cy="50" r="17.500" stroke="%s" stroke-opacity=".22" stroke-width="5.6" fill="none"/><path d="M50 32.500A17.500 17.500 0 0 1 67.500 50" stroke-width="5.6" %s/>'%(N,L),
 'idcheck':'<circle cx="47" cy="47" r="15.500" stroke-width="4.6" %s/><path d="M58.500 58.500L67.500 67.500" stroke-width="6" %s/><circle cx="47" cy="42.800" r="4.300" fill="%s"/><path d="M39 54.500c0-4.300 3.500-6.800 8-6.800s8 2.500 8 6.800z" fill="%s"/>'%(L,L,N,N),
 'faceid':g24(FACE),'fingerprint':g24(FING),
 'phone':'<rect x="38.500" y="29.500" width="23" height="41" rx="5" stroke-width="4.600" %s/><path d="M47.500 63h5" stroke-width="3.800" %s/>'%(L,L),
}
def svg(k,S=100,ring=True): return '<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="0 0 100 100" fill="none">%s<circle cx="50" cy="50" r="35" fill="%s"/>%s</svg>'%(S,S,'<circle cx="50" cy="50" r="50" fill="%s"/>'%P if ring else '',G,ICONS[k])
if __name__=='__main__':
    import os;os.makedirs('icon-set',exist_ok=True)
    for k in ICONS: open('icon-set/%s.svg'%k,'w').write(svg(k))

import json,re,os
L='live12/'; O='pub12/'
def rd(f): return open(L+f,encoding='utf8').read()
def wr(f,t): open(O+f,'w',encoding='utf8').write(t)
def rep(t,a,b,n=1):
    assert t.count(a)==n,(a[:70],t.count(a)); return t.replace(a,b)
pos=json.load(open('iconpos.json')) if os.path.exists('iconpos.json') else {}
IC={'A07':'spin','A08':'ok','A09':'alert','A25':'ok','A26':'ok','A15':'face','A16':'finger','C01':'idc','C02':'ok'}
NM={'spin':('In-progress icon','Ícono de progreso'),'ok':('Success icon','Ícono de éxito'),'alert':('Alert icon','Ícono de alerta'),'face':('Face ID icon','Ícono de Face ID'),'finger':('Fingerprint icon','Ícono de huella'),'idc':('ID check icon','Ícono de verificación')}
def call(x,y,d,name,es):
    s="position: absolute; box-sizing: border-box; pointer-events: none; z-index: 50; "; m=8 if y<125 else 10; lt=max(88,y-m-28)
    txt=('%s · en el estilo de la ilustración · %d px' if es else '%s · in the style of the illustration · %d px here')%(name,d)
    return (f'<div aria-hidden="true" style="{s}left: {x-m}px; top: {y-m}px; width: {d+2*m}px; height: {d+2*m}px; border: 2px dashed #B07A00; border-radius: 999px"></div>'
     f'<div aria-hidden="true" style="{s}left: 16px; right: 16px; top: {lt}px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: #B07A00; letter-spacing: 0.02em">{txt}</div>')
SK=open('make.py').read(); SK=SK[SK.index("SK='''")+6:SK.index("'''\nboards")]
r14={s['f']:s for s in json.load(open('states_r14.json'))}
NEW={'C01_IDcheckinprogress.dc.html':('R14a','ID check in progress','Verificación en curso'),'C02_Identityverified.dc.html':('R14b','Identity verified','Identidad verificada')}
files={}  # name -> (text, key, es)
for f in sorted(os.listdir(L)):
    if f.endswith('.html') and re.match(r'(ES_)?A\d\d_',f): files[f]=(rd(f),f.replace('ES_','')[:3],f.startswith('ES_'))
for fn,(sk,en,es) in NEW.items():
    for isES in (False,True):
        h=r14[sk]['html' if isES else 'enhtml']; assert '{{' not in h and '/_blob/' not in h
        t=(SK if not isES else SK.replace('<html lang="en">','<html lang="es">'))%(es if isES else en,h)
        files[('ES_' if isES else '')+fn]=(t,fn[:3],isES)
json.dump({k:v[0][v[0].index('</helmet>')+9:v[0].rindex('</x-dc>')] for k,v in files.items()},open('bodies12.json','w'))
if not pos: raise SystemExit('run iconpos first')
for f,(t,k,es) in files.items():
    p=pos[f]; assert p['box'] in (84,96,112,180),(f,p)
    assert 'in the style of' not in t and 'en el estilo de' not in t
    i=t.rindex('</x-dc>'); j=t.rstrip()[:i].rindex('</div>')
    wr(f,t[:j]+call(p['x'],p['y'],p['box'],NM[IC[k]][1 if es else 0],es)+t[j:])
# ---------- panel
H='<div style="font-size: 16px; font-weight: 900; letter-spacing: 0.14em; text-transform: uppercase; color: #9A6B00; margin: 0 0 12px">%s</div>'
P='<p style="margin: 0 0 14px; font-size: 20px; line-height: 1.45; color: #101A3C">%s</p>'
def row(a,b,c_): return '<div style="display: flex; gap: 14px; padding: 9px 0; border-bottom: 1px solid #E4DECF; align-items: baseline"><span style="flex: none; width: 150px; font-size: 20px; font-weight: 900; color: #101A3C">%s</span><span style="flex: none; width: 118px; font-size: 18px; font-weight: 700; color: #101A3C">%s</span><span style="flex: 1; font-size: 18px; line-height: 1.35; color: #5B6078">%s</span></div>'%(a,b,c_)
def panel(src,es):
    t=rd(src); a=t.index('<div style="flex: 1; padding: 40px 48px; box-sizing: border-box">'); b=t.index('</x-dc>')
    if es:
        body=H%'Sobre estos íconos'+P%'Muchas pantallas muestran un ícono redondo grande sobre el título. Necesitamos estos seis íconos dibujados en el mismo estilo que las ilustraciones. Un círculo punteado marca cada uno en las pantallas.'
        body+=row('Alerta','84, 96, 180 px','R11, P4, R20 en revisión y las demás pantallas de error y de espera')+row('Éxito','84, 96, 180 px','R20 cuenta lista, P6, C5, R14 identidad verificada')+row('Progreso','84 px','R20 enviando. Gira en la app.')+row('Verificación','180 px','R14 verificación en curso')+row('Face ID','112 px','L5 iPhone')+row('Huella','112 px','L5 Android')
        body+='<div style="height: 16px"></div>'+H%'Ten en cuenta'+P%'Cada ícono se usa en más de un tamaño: entrégalo en SVG.'+P%'El ícono de alerta es el mismo que se pide con la ilustración 3.'
        t=t[:a]+'<div style="flex: 1; padding: 32px 48px; box-sizing: border-box">'+body+'</div>\n</div>\n'+t[b:]
        t=rep(t,'>Ilustraciones únicas</h2>','>Íconos</h2>'); t=rep(t,'<title>Ilustraciones únicas</title>','<title>Íconos</title>')
    else:
        body=H%'About these icons'+P%'Many screens show a large round icon above the heading. We need these six icons drawn in the same style as the illustrations. A dashed circle marks each one on the screens.'
        body+=row('Alert','84, 96, 180 px','R11, P4, R20 under review, and the other error and waiting screens')+row('Success','84, 96, 180 px','R20 account ready, P6, C5, R14 identity verified')+row('In progress','84 px','R20 submitting. It spins in the app.')+row('ID check','180 px','R14 ID check in progress')+row('Face ID','112 px','L5 iPhone')+row('Fingerprint','112 px','L5 Android')
        body+='<div style="height: 16px"></div>'+H%'Watch for'+P%'Each icon is used at more than one size: deliver it as SVG.'+P%'The alert icon is the same one asked for with illustration 3.'
        t=t[:a]+'<div style="flex: 1; padding: 32px 48px; box-sizing: border-box">'+body+'</div>\n</div>\n'+t[b:]
        t=rep(t,'>One-off illustrations</h2>','>Icons</h2>'); t=rep(t,'<title>One-off illustrations</title>','<title>Icons</title>')
    return t
wr('P9_Icons.dc.html',panel('P6_Other.dc.html',False)); wr('ES_P9_Icons.dc.html',panel('ES_P6_Other.dc.html',True))
# ---------- header
p=rd('P0_Brief.dc.html')
p=rep(p,'Plus five one-off illustrations, each for a single screen.','Plus five one-off illustrations, each for a single screen, and six icons.')
p=rep(p,'The five one-off illustrations are in the last row, each with its own size.','The five one-off illustrations and the six icons are in the last two rows.'); wr('P0_Brief.dc.html',p)
p=rd('ES_P0_Brief.dc.html')
p=rep(p,'Además, cinco ilustraciones únicas, cada una para una sola pantalla.','Además, cinco ilustraciones únicas, cada una para una sola pantalla, y seis íconos.')
p=rep(p,'Las cinco ilustraciones únicas están en la última fila, cada una con su propio tamaño.','Las cinco ilustraciones únicas y los seis íconos están en las dos últimas filas.'); wr('ES_P0_Brief.dc.html',p)
# ---------- canvas
c=json.load(open(L+'canvas.json'))
for pg,pre in [('en',''),('es','ES_')]:
    es=pg=='es'; y=max(b['y']+b['h'] for b in c['boards'].values() if b.get('page')==pg)+140
    def put(k,x,w,r,title):
        assert k not in c['boards']; c['boards'][k]={'x':x,'y':y,'w':w,'h':844,'radius':r,'title':title,'page':pg}; c['order'].append(k)
    put(pre+'P9_Icons.dc.html',0,640,20,'Íconos' if es else 'Icons')
    put(pre+'C01_IDcheckinprogress.dc.html',720,390,28,'R14 · Verificación en curso · Ícono de verificación' if es else 'R14 · ID check in progress · ID check icon')
    put(pre+'C02_Identityverified.dc.html',1190,390,28,'R14 · Identidad verificada · Ícono de éxito' if es else 'R14 · Identity verified · Success icon')
    print(pg,'icons row at y',y)
json.dump(c,open(O+'canvas.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(sorted(os.listdir(O)),len(os.listdir(O)))

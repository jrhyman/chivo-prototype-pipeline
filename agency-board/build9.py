import json,re,os
L='live9/'; O='pub9/'
def rd(f): return open(L+f,encoding='utf8').read()
def wr(f,t): open(O+f,'w',encoding='utf8').write(t)
def rep(t,a,b,n=1):
    assert t.count(a)==n,(a[:60],t.count(a)); return t.replace(a,b)
c=json.load(open(L+'canvas.json'))
# ---------- English: three sizes reduced so they also fit the Spanish screens
EN={}
def ov_fix(f,oldtop,oldh,newtop,newh,osz,nsz):
    t=EN.get(f) or rd(f); t=rep(t,'top: %dpx; height: %dpx; box-sizing: border-box; border: 2px dashed'%(oldtop,oldh),'top: %dpx; height: %dpx; box-sizing: border-box; border: 2px dashed'%(newtop,newh)); t=rep(t,osz,nsz); EN[f]=t
ov_fix('A03_Politicallyexposedperson.dc.html',425,263,475,213,'358 × 263 px','358 × 213 px')
ov_fix('A17_Updatedterms.dc.html',423,263,473,213,'358 × 263 px','358 × 213 px')
ov_fix('A05_Identitycheckunavailableouta.dc.html',412,276,436,252,'358 × 276 px','358 × 252 px')
ov_fix('A06_IDcheckdocumentexpired.dc.html',464,276,488,252,'358 × 276 px','358 × 252 px')
ov_fix('B05_ContactandaddressPersonal.dc.html',422,264,422,246,'358 × 264 px','358 × 246 px')
ov_fix('B06_ContactandaddressBusiness.dc.html',403,264,403,246,'358 × 264 px','358 × 246 px')
for f,a,b in [('P2_General.dc.html','358 × 263 px','358 × 213 px'),('P3_Error.dc.html','358 × 276 px','358 × 252 px'),('P5_Contact.dc.html','358 × 264 px','358 × 246 px')]:
    EN[f]=rep(rd(f),a,b)
p0=rd('P0_Brief.dc.html')
for a,b in [('358 × 263 px','358 × 213 px'),('358 × 276 px','358 × 252 px'),('358 × 264 px','358 × 246 px'),
 ('Each size is the largest that fits every screen in its group. The','Each size is the largest that fits every screen in its group, in Spanish and in English. The')]: p0=rep(p0,a,b)
Pst='<p style="margin: 0 0 14px; font-size: 21px; line-height: 1.5; color: #101A3C">'
a=Pst+'The wording on the screens is unlikely&nbsp;to change.</p>'
p0=rep(p0,a,a+Pst+'This board has two pages: English and Español. Both show the same screens.</p>')
EN['P0_Brief.dc.html']=p0
for f in ['P1_Accounts.dc.html','P4_Phone.dc.html','P6_Other.dc.html']: EN[f]=rd(f)
for f,t in EN.items():
    if t!=rd(f): wr(f,t)
# ---------- Spanish panels
TR={'Illustration brief':'Brief de ilustraciones','Chivo 4.0 app: illustrations needed':'App Chivo 4.0: ilustraciones que necesitamos',
'Five illustrations. Each is one image at one size, used on more than one screen.':'Cinco ilustraciones. Cada una es una sola imagen, de un solo tamaño, que se usa en más de una pantalla.',
'Screens captured Dec 15, 2026 · phone size 390 × 844 px':'Pantallas capturadas el 15 dic 2026 · tamaño de teléfono 390 × 844 px',
'About this board':'Sobre este tablero','These are screens from the Chivo 4.0 app (registration and log in).':'Estas son pantallas de la app Chivo 4.0 (registro e inicio de sesión).',
'A dashed box marks where an illustration goes and gives its size. The dashed boxes are placeholders, not artwork.':'Un recuadro punteado marca dónde va una ilustración e indica su tamaño. Los recuadros punteados son marcadores, no ilustraciones.',
'The code at the start of each screen’s name (L3, R18, P4 …) is its reference in our prototype. Quote it when you have a question about a screen.':'El código al inicio del nombre de cada pantalla (L3, R18, P4 …) es su referencia en nuestro prototipo. Cítalo cuando tengas una pregunta sobre una pantalla.',
'The wording on the screens is unlikely&nbsp;to change.':'Es poco probable que el texto de las pantallas cambie.',
'This board has two pages: English and Español. Both show the same screens.':'Este tablero tiene dos páginas: English y Español. Las dos muestran las mismas pantallas.',
'What we need':'Lo que necesitamos','Accounts':'Cuentas','General':'General','Error + alert icon':'Error + ícono de alerta','Phone number':'Número de celular','Contact':'Contacto','R7 Personal, R7 Business':'R7 Personal, R7 Negocio',
'Each size is the largest that fits every screen in its group, in Spanish and in English. The image has to work at exactly that size, with no cropping.':'Cada tamaño es el más grande que cabe en todas las pantallas de su grupo, en español y en inglés. La imagen tiene que funcionar exactamente en ese tamaño, sin recortes.',
'Guidelines':'Lineamientos','One image per group, identical on every screen in the group.':'Una imagen por grupo, idéntica en todas las pantallas del grupo.',
'No words in the artwork. The app runs in Spanish and English.':'Sin palabras en la ilustración. La app funciona en español y en inglés.',
'The artwork sits directly on the screen’s background so it needs a transparent background.':'La ilustración va directamente sobre el fondo de la pantalla, así que necesita fondo transparente.',
'Brand colours: navy #101A3C and yellow #F9AE00. See the Chivo brand guide for the full palette.':'Colores de marca: azul #101A3C y amarillo #F9AE00. Consulta la guía de marca de Chivo para la paleta completa.',
'Sizes are in pixels on a 390 px wide screen. Deliver each illustration as SVG, or as PNG at three times the size shown (358 × 340 becomes 1074 × 1020).':'Los tamaños están en píxeles, en una pantalla de 390 px de ancho. Entrega cada ilustración en SVG, o en PNG al triple del tamaño indicado (358 × 340 pasa a ser 1074 × 1020).',
'Accounts illustration':'Ilustración de cuentas','Used on':'Se usa en','Where it shows':'Dónde aparece','Watch for':'Ten en cuenta',
'On the screens where a user picks one of several accounts on the same phone number.':'En las pantallas donde el usuario elige una de varias cuentas con el mismo número de celular.',
'The image sits at the bottom of the screen. The space above it changes with the number of accounts listed, so nothing in the image should depend on what is above it.':'La imagen va en la parte de abajo de la pantalla. El espacio de arriba cambia según cuántas cuentas se muestran, así que nada en la imagen debe depender de lo que hay arriba.',
'General illustration':'Ilustración general','On screens that have nothing in common: updated terms, and a compliance question.':'En pantallas que no tienen nada en común: términos actualizados y una pregunta de cumplimiento.',
'An all-purpose image in the same style as the others. Illustration should not refer to the content of the screen.':'Una imagen de uso general, en el mismo estilo que las demás. La ilustración no debe hacer referencia al contenido de la pantalla.',
'Error illustration':'Ilustración de error','On error and problem screens. This is the one default image for all of them.':'En pantallas de error y de problemas. Es la única imagen para todas ellas.',
'Also needed: alert icon':'También necesitamos: ícono de alerta',
'One alert icon in the style of the illustration, to replace the amber badge above the heading (dashed circle on the screens). It shows at 96 px on R11 and 180 px on P4.':'Un ícono de alerta en el estilo de la ilustración, para reemplazar el círculo ámbar que está sobre el título (círculo punteado en las pantallas). Se muestra a 96 px en R11 y a 180 px en P4.',
'The icon and the illustration show together: one family, not a repeat.':'El ícono y la ilustración se muestran juntos: una misma familia, sin repetirse.',
'The image should say “something did not work”, calmly. The user can always try again or get help.':'La imagen debe decir “algo no funcionó”, con calma. El usuario siempre puede volver a intentar o pedir ayuda.',
'Phone number illustration':'Ilustración de número de celular','Under the phone number field, when registering and when logging in.':'Debajo del campo del número de celular, al registrarse y al iniciar sesión.',
'The phone keyboard covers the lower part of the screen while the user types, so the lower part of this box is hidden then.':'El teclado del teléfono cubre la parte de abajo de la pantalla mientras el usuario escribe, así que la parte de abajo de este recuadro queda oculta.',
'Keep what matters in the upper half of the image.':'Mantén lo importante en la mitad de arriba de la imagen.',
'Contact illustration':'Ilustración de contacto','R7 Personal':'R7 Personal','R7 Business':'R7 Negocio',
'Under the contact form, for a personal account and for a business account.':'Debajo del formulario de contacto, para una cuenta personal y para una cuenta de negocio.',
'Other screens with open space':'Otras pantallas con espacio libre','About these screens':'Sobre estas pantallas',
'These screens also have open space. Each dashed box shows its height.':'Estas pantallas también tienen espacio libre. Cada recuadro punteado muestra su altura.',
'No illustration is assigned to them yet. They are here for reference only.':'Todavía no tienen ilustración asignada. Están aquí solo como referencia.'}
PT={'P0_Brief.dc.html':'Brief de ilustraciones','P1_Accounts.dc.html':'1 · Ilustración de cuentas','P2_General.dc.html':'2 · Ilustración general','P3_Error.dc.html':'3 · Ilustración de error','P4_Phone.dc.html':'4 · Ilustración de número de celular','P5_Contact.dc.html':'5 · Ilustración de contacto','P6_Other.dc.html':'Otras pantallas con espacio libre'}
keep=re.compile(r'^(\d|[LRPC]\d+|358 × \d+ px|L3, L13, L9|L15, R18|R11, P4|R2, L2)$')
for f,title in PT.items():
    t=EN[f]; a=t.index('</helmet>'); b=t.index('</x-dc>')
    def sub(m):
        s=m.group(1)
        if not s.strip() or keep.match(s.strip()): return m.group(0)
        assert s in TR,(f,s); return '>'+TR[s]+'<'
    body=re.sub(r'>([^<>]+)<',sub,t[a:b])
    head=re.sub(r'<title>.*?</title>','<title>'+title+'</title>',t[:a]).replace('<html lang="en">','<html lang="es">')
    assert 'lang="es"' in head
    wr('ES_'+f,head+body+t[b:])
# ---------- Spanish screens
st={s['f']:s for s in json.load(open('states_es.json'))}; ms={m['f']:m for m in json.load(open('measure_es.json'))}
SK=open('make.py').read(); SK=SK[SK.index("SK='''")+6:SK.index("'''\nboards")].replace('<html lang="en">','<html lang="es">')
G={'A12':(1,'L3','Elige una cuenta (2 cuentas)'),'A13':(1,'L13','Elige una cuenta (algunas verificadas)'),'A14':(1,'L9','Qué cuenta verificar'),
 'A17':(2,'L15','Términos actualizados'),'A03':(2,'R18','Persona expuesta políticamente'),
 'A05':(3,'R11','Verificación de identidad no disponible'),'A06':(3,'P4','Verificación: documento vencido'),
 'B01':(4,'R2','Número de celular (Registro)'),'B02':(4,'L2','Número de celular (Inicio de sesión)'),
 'B05':(5,'R7','Contacto y dirección (Personal)'),'B06':(5,'R7','Contacto y dirección (Negocio)'),
 'A02':(0,'R3','Tipo de registro'),'A07':(0,'R20','Resultado: enviando'),'A08':(0,'R20','Resultado: cuenta lista'),'A09':(0,'R20','Resultado: en revisión'),
 'A15':(0,'L5','Biometría (iPhone)'),'A16':(0,'L5','Biometría (Android)'),'A23':(0,'P2','Restablecer PIN: verificación de identidad'),'A24':(0,'C1','Cambiar número: verificación de identidad'),'A25':(0,'P6','PIN restablecido'),'A26':(0,'C5','Número actualizado')}
GR={1:(340,'bottom','Ilustración de cuentas · 358 × 340 px · la misma imagen en L3, L13 y L9','Ilustración de cuentas'),
 2:(213,'bottom','Ilustración general · 358 × 213 px · la misma imagen en L15 y R18','Ilustración general'),
 3:(252,'bottom','Ilustración de error · 358 × 252 px · la misma imagen en R11 y P4','Ilustración de error'),
 4:(340,'top','Ilustración de número de celular · 358 × 340 px · la misma imagen en R2 y L2 · el teclado cubre la parte de abajo al escribir','Ilustración de número de celular'),
 5:(246,'top','Ilustración de contacto · 358 × 246 px · la misma imagen en las dos pantallas R7 (Personal y Negocio) · el teclado cubre la parte de abajo al escribir','Ilustración de contacto')}
def call(ringl,ringt,d,lblt,px):
    s="position: absolute; box-sizing: border-box; pointer-events: none; z-index: 50; "
    return (f'<div aria-hidden="true" style="{s}left: {ringl}px; top: {ringt}px; width: {d}px; height: {d}px; border: 2px dashed #B07A00; border-radius: 999px"></div>'
     f'<div aria-hidden="true" style="{s}left: 16px; right: 16px; top: {lblt}px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: #B07A00; letter-spacing: 0.02em">Ícono de alerta · en el estilo de la ilustración · {px} px aquí</div>')
ES={}; report=[]
for fn in c['order']:
    k=fn[:3]
    if k not in G: continue
    g,rid,name=G[k]; h=st[k]['html']; t,b=ms[k]['at']; gap=b-t
    assert '{{' not in h and '}}' not in h
    h=h.replace('/_blob/5a99ecce35b1e2e129a9ca838c8c6c8a','/_blob/3f835c326f32be271e77c94c36813f76'); assert '/_blob/' not in h.replace('/_blob/3f835c326f32be271e77c94c36813f76','')
    if g:
        hh,anc,lab,gname=GR[g]; assert gap-16>=hh,(k,gap,hh)
        top=b-8-hh if anc=='bottom' else t+8; title='%s · %s · %s'%(rid,name,gname)
    else:
        hh=gap-16; top=t+8; lab='Espacio libre · %d px'%gap; title='%s · %s · %d px libres'%(rid,name,gap)
    ov='<div aria-hidden="true" style="position: absolute; left: 16px; right: 16px; top: %dpx; height: %dpx; box-sizing: border-box; border: 2px dashed #B07A00; border-radius: 16px; background: rgba(249,174,0,0.07); display: flex; align-items: center; justify-content: center; padding: 0 20px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: #B07A00; letter-spacing: 0.02em; pointer-events: none; z-index: 50">%s</div>'%(top,hh,lab)
    if k=='A05': ov+=call(137,130,116,102,96)
    if k=='A06': ov+=call(95,134,200,104,180)
    assert h.rstrip().endswith('</div>'); i=h.rstrip().rfind('</div>'); h=h[:i]+ov+'</div>'
    wr('ES_'+fn,SK%(name,h)); ES[fn]=title; report.append((k,rid,gap,top,hh))
for r in report: print(*r)
# ---------- canvas
c['pages']=[{'id':'en','name':'English'},{'id':'es','name':'Español'}]; c['launch']={'view':'canvas','page':'en'}
order=list(c['order'])
for fn in order:
    e=dict(c['boards'][fn]); c['boards'][fn]['page']='en'; e['page']='es'
    e['title']=PT.get(fn) or ES[fn]; c['boards']['ES_'+fn]=e; c['order'].append('ES_'+fn)
assert len(c['boards'])==56==len(c['order'])
json.dump(c,open(O+'canvas.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(sorted(os.listdir(O)),len(os.listdir(O)))

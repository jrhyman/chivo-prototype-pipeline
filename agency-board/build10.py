import json,re,os
L='live9/'; O='pub10/'
def rd(f): return open(L+f,encoding='utf8').read()
def wr(f,t): open(O+f,'w',encoding='utf8').write(t)
def rep(t,a,b,n=1):
    assert t.count(a)==n,(a[:70],t.count(a)); return t.replace(a,b)
c=json.load(open(L+'canvas.json'))
men={m['f']:m for m in json.load(open('measure_en2.json'))}; mes={m['f']:m for m in json.load(open('measure_es.json'))}
st={s['f']:s for s in json.load(open('states_es.json'))}
# groups: key -> (number, EN name, ES name, anchor, members, EN where-label, ES where-label, keyboard)
GR={1:('Accounts','cuentas','bottom',['A12','A13','A14','A02'],'L3, L13, L9 and R3','L3, L13, L9 y R3',False),
 2:('General','general','bottom',['A17','A03'],'L15 and R18','L15 y R18',False),
 3:('Error','error','bottom',['A05','A06'],'R11 and P4','R11 y P4',False),
 4:('Phone number','número de celular','top',['B01','B02'],'R2 and L2','R2 y L2',True),
 5:('Contact','contacto','top',['B05','B06'],'both R7 screens (Personal and Business)','las dos pantallas R7 (Personal y Negocio)',True),
 6:('Biometric','biometría','bottom',['A15','A16'],'both L5 screens (iPhone and Android)','las dos pantallas L5 (iPhone y Android)',False),
 7:('Identity check','verificación de identidad','bottom',['A23','A24'],'P2 and C1','P2 y C1',False)}
FIX={1:340,5:264}
SZ={}
for g,v in GR.items():
    m=min(min(men[k]['gap'],mes[k]['gap']) for k in v[3])-16; SZ[g]=min(m,FIX.get(g,m)); print('group',g,v[0],'min band-16 =',m,'-> size',SZ[g])
ONE={}
of={k:g for g,v in GR.items() for k in v[3]}
N={'A12':('L3','Choose an account (2 accounts)','Elige una cuenta (2 cuentas)'),'A13':('L13','Choose an account (some verified)','Elige una cuenta (algunas verificadas)'),'A14':('L9','Which account to verify','Qué cuenta verificar'),
 'A17':('L15','Updated terms','Términos actualizados'),'A03':('R18','Politically exposed person','Persona expuesta políticamente'),
 'A05':('R11','Identity check unavailable (outage)','Verificación de identidad no disponible'),'A06':('P4','ID check: document expired','Verificación: documento vencido'),
 'B01':('R2','Phone number (Register)','Número de celular (Registro)'),'B02':('L2','Phone number (Log in)','Número de celular (Inicio de sesión)'),
 'B05':('R7','Contact and address (Personal)','Contacto y dirección (Personal)'),'B06':('R7','Contact and address (Business)','Contacto y dirección (Negocio)'),
 'A02':('R3','Registration type','Tipo de registro'),'A07':('R20','Results: submitting','Resultado: enviando'),'A08':('R20','Results: account ready','Resultado: cuenta lista'),'A09':('R20','Results: under review','Resultado: en revisión'),
 'A15':('L5','Biometric offer (iPhone)','Biometría (iPhone)'),'A16':('L5','Biometric offer (Android)','Biometría (Android)'),'A23':('P2','PIN reset: identity check intro','Restablecer PIN: verificación de identidad'),'A24':('C1','Change phone: identity check intro','Cambiar número: verificación de identidad'),'A25':('P6','PIN reset done','PIN restablecido'),'A26':('C5','Phone number updated','Número actualizado')}
def box(k,es):
    m=(mes if es else men)[k]; t,b=m['at']; gap=b-t; g=of.get(k)
    if g:
        v=GR[g]; h=SZ[g]; assert gap-16>=h,(k,es,gap,h); top=b-8-h if v[2]=='bottom' else t+8
        if es: lab='Ilustración de %s · 358 × %d px · la misma imagen en %s'%(v[1],h,v[5])+(' · el teclado cubre la parte de abajo al escribir' if v[6] else ''); ti='%s · %s · Ilustración de %s'%(N[k][0],N[k][2],v[1])
        else: lab='%s illustration · 358 × %d px · same image on %s'%(v[0],h,v[4])+(' · the keyboard covers the lower part while typing' if v[6] else ''); ti='%s · %s · %s illustration'%(N[k][0],N[k][1],v[0])
    else:
        h=min(men[k]['gap'],mes[k]['gap'])-16; top=b-8-h; ONE[k]=h
        if es: lab='Ilustración única · 358 × %d px · solo en esta pantalla'%h; ti='%s · %s · Ilustración única'%(N[k][0],N[k][2])
        else: lab='One-off illustration · 358 × %d px · only on this screen'%h; ti='%s · %s · One-off illustration'%(N[k][0],N[k][1])
    lab=lab.replace('Ilustración de general','Ilustración general'); ti=ti.replace('Ilustración de general','Ilustración general')
    return top,h,lab,ti
OVS='box-sizing: border-box; border: 2px dashed #B07A00; border-radius: 16px; background: rgba(249,174,0,0.07); display: flex; align-items: center; justify-content: center; padding: 0 20px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: #B07A00; letter-spacing: 0.02em; pointer-events: none; z-index: 50">'
def call(ringl,ringt,d,lblt,txt):
    s="position: absolute; box-sizing: border-box; pointer-events: none; z-index: 50; "
    return (f'<div aria-hidden="true" style="{s}left: {ringl}px; top: {ringt}px; width: {d}px; height: {d}px; border: 2px dashed #B07A00; border-radius: 999px"></div>'
     f'<div aria-hidden="true" style="{s}left: 16px; right: 16px; top: {lblt}px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: #B07A00; letter-spacing: 0.02em">{txt}</div>')
SK=open('make.py').read(); SK=SK[SK.index("SK='''")+6:SK.index("'''\nboards")].replace('<html lang="en">','<html lang="es">')
TIT={}
screens=[fn for fn in c['order'] if fn[:3] in N]; assert len(screens)==21
for fn in screens:
    k=fn[:3]
    # English: move and relabel the existing dashed box
    t=rd(fn); top,h,lab,ti=box(k,False)
    t2,n=re.subn(r'top: \d+px; height: \d+px; '+re.escape(OVS)+r'[^<]*','top: %dpx; height: %dpx; %s%s'%(top,h,OVS,lab),t); assert n==1,fn
    wr(fn,t2); TIT[fn]=ti
    # Spanish
    hh=st[k]['html']; assert '{{' not in hh and '}}' not in hh
    hh=hh.replace('/_blob/5a99ecce35b1e2e129a9ca838c8c6c8a','/_blob/3f835c326f32be271e77c94c36813f76'); assert '/_blob/' not in hh.replace('/_blob/3f835c326f32be271e77c94c36813f76','')
    top,h,lab,ti=box(k,True)
    ov='<div aria-hidden="true" style="position: absolute; left: 16px; right: 16px; top: %dpx; height: %dpx; %s%s</div>'%(top,h,OVS,lab)
    if k=='A05': ov+=call(137,130,116,102,'Ícono de alerta · en el estilo de la ilustración · 96 px aquí')
    if k=='A06': ov+=call(95,134,200,104,'Ícono de alerta · en el estilo de la ilustración · 180 px aquí')
    i=hh.rstrip().rfind('</div>'); wr('ES_'+fn,SK%(N[k][2],hh[:i]+ov+'</div>')); TIT['ES_'+fn]=ti
# ---------- English panels
EN={}
def size(g): return '358 × %d px'%SZ[g]
p=rd('P1_Accounts.dc.html')
chip=re.search(r'<span style="[^"]*">L9</span>',p).group(0)
p=rep(p,chip,chip+chip.replace('>L9<','>R3<'))
p=rep(p,'On the screens where a user picks one of several accounts on the same phone number.','Where a user picks one of several accounts on the same phone number, and where a new user picks the type of account to register.')
p=rep(p,'The image sits at the bottom of the screen. The space above it','The image sits at the very bottom on L3, L13 and L9, and above the button on R3. The space above it')
p=rep(p,'358 × 340 px',size(1)); EN['P1_Accounts.dc.html']=p
EN['P2_General.dc.html']=rep(rd('P2_General.dc.html'),'358 × 263 px',size(2))
EN['P3_Error.dc.html']=rep(rd('P3_Error.dc.html'),'358 × 276 px',size(3))
EN['P4_Phone.dc.html']=rep(rd('P4_Phone.dc.html'),'358 × 340 px',size(4))
EN['P5_Contact.dc.html']=rep(rd('P5_Contact.dc.html'),'358 × 264 px',size(5))
p6=rd('P6_Other.dc.html')
p6=rep(p6,'<title>Other screens with open space</title>','<title>One-off illustrations</title>'); p6=rep(p6,'>Other screens with open space<','>One-off illustrations<')
p6=rep(p6,'These screens also have open space. Each dashed box shows its height.','Each of these five screens gets its own illustration, used only on that screen. The dashed box on each screen gives its size.')
p6=rep(p6,'No illustration is assigned to them yet. They are here for reference only.','Each illustration should make sense with what its screen says. Read the heading and the text on the screen before you draw.')
EN['P6_Other.dc.html']=p6
def newpanel(num,name,sz,chips,where,watch):
    t=rd('P2_General.dc.html')
    t=rep(t,'<title>2 · General illustration</title>','<title>%s · %s</title>'%(num,name)); t=rep(t,'>2</div>','>%s</div>'%num); t=rep(t,'>General illustration<','>%s<'%name); t=rep(t,'358 × 263 px',sz)
    c1=re.search(r'<span style="[^"]*">L15</span>',t).group(0); c2=re.search(r'<span style="[^"]*">R18</span>',t).group(0)
    t=rep(t,c1+c2,''.join(c1.replace('>L15<','>%s<'%x) for x in chips))
    t=rep(t,'On screens that have nothing in common: updated terms, and a compliance question.',where)
    t=rep(t,'An all-purpose image in the same style as the others. Illustration should not refer to the content of the screen.',watch); return t
EN['P7_Biometric.dc.html']=newpanel('6','Biometric illustration',size(6),['L5 iPhone','L5 Android'],'On the screen that offers log in with Face ID or fingerprint, on iPhone and on Android.','The same image has to work for Face ID (iPhone) and for fingerprint (Android), so it should not show only one of the two.')
EN['P8_IdCheck.dc.html']=newpanel('7','Identity check illustration',size(7),['P2','C1'],'On the screen that tells the user an identity check comes next, before a PIN reset and before a phone number change.','This is not an error or a warning. It is a normal security step.')
p0=rd('P0_Brief.dc.html')
for a,b in [('358 × 263 px',size(2)),('358 × 276 px',size(3)),('358 × 264 px',size(5)),('L3, L13, L9','L3, L13, L9, R3'),('Five illustrations. Each is one image at one size, used on more than one screen.','Seven shared illustrations, each one image at one size used on more than one screen. Plus five one-off illustrations, each for a single screen.'),
 ('Each size is the largest that fits every screen in its group. The','Each size is the largest that fits every screen in its group, in Spanish and in English. The'),('with no cropping.','with no cropping. The five one-off illustrations are in the last row, each with its own size.')]: p0=rep(p0,a,b)
p0=rep(p0,'358 × 340 px</span>','358 × %d px</span>'%SZ[4],2) if SZ[4]==SZ[1] else p0
rows=re.findall(r'<div style="display: flex; align-items: center; gap: 16px; padding: 13px 0; border-bottom: 1px solid #E4DECF">.*?</div>',p0); assert len(rows)==5
r4=rows[3]; r4n=rep(r4,'358 × 340 px',size(4)); p0=rep(p0,r4,r4n)
r5=rows[4]
def row(n,name,sz,where): return rep(rep(rep(rep(r5,'>5<','>%s<'%n),'>Contact<','>%s<'%name),'358 × 264 px',sz),'R7 Personal, R7 Business',where)
p0=rep(p0,r5,r5+row('6','Biometrics',size(6),'L5 iPhone, L5 Android')+row('7','Identity check',size(7),'P2, C1'))
Pst='<p style="margin: 0 0 14px; font-size: 21px; line-height: 1.5; color: #101A3C">'
a=Pst+'The wording on the screens is unlikely&nbsp;to change.</p>'
p0=rep(p0,a,a+Pst+'This board has two pages: English and Español. Both show the same screens.</p>')
p0=rep(p0,'height: 700px','height: 840px'); p0=rep(p0,'"height":700','"height":840')
EN['P0_Brief.dc.html']=p0
for f,t in EN.items(): wr(f,t)
# ---------- Spanish panels
exec(open('tr9.py').read())
TR.update({'Seven shared illustrations, each one image at one size used on more than one screen. Plus five one-off illustrations, each for a single screen.':'Siete ilustraciones compartidas: cada una es una sola imagen, de un solo tamaño, que se usa en más de una pantalla. Además, cinco ilustraciones únicas, cada una para una sola pantalla.',
'Each size is the largest that fits every screen in its group, in Spanish and in English. The image has to work at exactly that size, with no cropping. The five one-off illustrations are in the last row, each with its own size.':'Cada tamaño es el más grande que cabe en todas las pantallas de su grupo, en español y en inglés. La imagen tiene que funcionar exactamente en ese tamaño, sin recortes. Las cinco ilustraciones únicas están en la última fila, cada una con su propio tamaño.',
'One-off illustrations':'Ilustraciones únicas',
'Each of these five screens gets its own illustration, used only on that screen. The dashed box on each screen gives its size.':'Cada una de estas cinco pantallas tiene su propia ilustración, que se usa solo en esa pantalla. El recuadro punteado de cada pantalla indica su tamaño.',
'Each illustration should make sense with what its screen says. Read the heading and the text on the screen before you draw.':'Cada ilustración debe tener sentido con lo que dice su pantalla. Lee el título y el texto de la pantalla antes de dibujar.',
'Biometrics':'Biometría','Identity check':'Verificación de identidad','Biometric illustration':'Ilustración de biometría','Identity check illustration':'Ilustración de verificación de identidad',
'Where a user picks one of several accounts on the same phone number, and where a new user picks the type of account to register.':'Donde el usuario elige una de varias cuentas con el mismo número de celular, y donde un usuario nuevo elige el tipo de cuenta que va a registrar.',
'The image sits at the very bottom on L3, L13 and L9, and above the button on R3. The space above it changes with the number of accounts listed, so nothing in the image should depend on what is above it.':'La imagen va hasta abajo en L3, L13 y L9, y arriba del botón en R3. El espacio de arriba cambia según cuántas cuentas se muestran, así que nada en la imagen debe depender de lo que hay arriba.',
'On the screen that offers log in with Face ID or fingerprint, on iPhone and on Android.':'En la pantalla que ofrece iniciar sesión con Face ID o con huella, en iPhone y en Android.',
'The same image has to work for Face ID (iPhone) and for fingerprint (Android), so it should not show only one of the two.':'La misma imagen tiene que servir para Face ID (iPhone) y para huella (Android), así que no debe mostrar solo una de las dos.',
'On the screen that tells the user an identity check comes next, before a PIN reset and before a phone number change.':'En la pantalla que avisa al usuario que sigue una verificación de identidad, antes de restablecer el PIN y antes de cambiar el número de celular.',
'This is not an error or a warning. It is a normal security step.':'No es un error ni una advertencia. Es un paso de seguridad normal.'})
PT={'P0_Brief.dc.html':('Illustration brief','Brief de ilustraciones'),'P1_Accounts.dc.html':('1 · Accounts illustration','1 · Ilustración de cuentas'),'P2_General.dc.html':('2 · General illustration','2 · Ilustración general'),'P3_Error.dc.html':('3 · Error illustration','3 · Ilustración de error'),'P4_Phone.dc.html':('4 · Phone number illustration','4 · Ilustración de número de celular'),'P5_Contact.dc.html':('5 · Contact illustration','5 · Ilustración de contacto'),'P7_Biometric.dc.html':('6 · Biometric illustration','6 · Ilustración de biometría'),'P8_IdCheck.dc.html':('7 · Identity check illustration','7 · Ilustración de verificación de identidad'),'P6_Other.dc.html':('One-off illustrations','Ilustraciones únicas')}
keep=re.compile(r'^(\d|[LRPC]\d+|358 × \d+ px|L3, L13, L9, R3|L15, R18|R11, P4|R2, L2|P2, C1|L5 iPhone, L5 Android|L5 iPhone|L5 Android)$')
for f,(te,ts) in PT.items():
    t=EN[f]; a=t.index('</helmet>'); b=t.index('</x-dc>')
    def sub(m):
        s=m.group(1)
        if not s.strip() or keep.match(s.strip()): return m.group(0)
        assert s in TR,(f,s); return '>'+TR[s]+'<'
    body=re.sub(r'>([^<>]+)<',sub,t[a:b])
    head=re.sub(r'<title>.*?</title>','<title>'+ts+'</title>',t[:a]).replace('<html lang="en">','<html lang="es">'); assert 'lang="es"' in head
    wr('ES_'+f,head+body+t[b:]); TIT[f]=te; TIT['ES_'+f]=ts
# ---------- canvas: rows
by={fn[:3]:fn for fn in screens}
rowsL=[('P1_Accounts.dc.html',GR[1][3]),('P2_General.dc.html',GR[2][3]),('P3_Error.dc.html',GR[3][3]),('P4_Phone.dc.html',GR[4][3]),('P5_Contact.dc.html',GR[5][3]),('P7_Biometric.dc.html',GR[6][3]),('P8_IdCheck.dc.html',GR[7][3]),('P6_Other.dc.html',['A07','A08','A09','A25','A26'])]
old=c['boards']; nb={}; order=[]
def put(fn,x,y,w,h,r,page):
    key=('ES_' if page=='es' else '')+fn; e=dict(old.get(fn,{})); e.update({'x':x,'y':y,'w':w,'h':h,'radius':r,'title':TIT[key],'page':page}); nb[key]=e; order.append(key)
for page in ['en','es']:
    put('P0_Brief.dc.html',0,-960,2990,840,20,page)
    for i,(pf,ks) in enumerate(rowsL):
        y=i*984; put(pf,0,y,640,844,20,page)
        for j,k in enumerate(ks): put(by[k],720+j*470,y,390,844,28,page)
assert len(nb)==2*(1+8+21)==len(set(order)); assert all(k in nb for k in old)
c['boards']=nb; c['order']=order; c['pages']=[{'id':'en','name':'English'},{'id':'es','name':'Español'}]; c['launch']={'view':'canvas','page':'en'}
json.dump(c,open(O+'canvas.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(os.listdir(O)),'files',ONE); print(old['A02_Registrationtype.dc.html'])

import json,re,sys
STY=[('Display/PIN digit',56,400,114),('Heading/XL',26,900,120),('Heading/L',24,700,120),('Heading/M',22,900,120),('Heading/M bold',22,700,120),('Heading/S',20,700,120),('Title/L',18,700,120),('Title/M',17,700,120),('Title/S',16,700,120),('Body/L',17,400,145),('Body/M',16,400,150),('Body/M tight',16,400,120),('Body/S',15,400,150),('Body/XS',14,400,145),('Label/M',14,700,143),('Label/S',12,700,133),('Micro/Regular',13,400,140),('Micro/Bold',13,700,140),('Caption',12,400,125),('Caption/S',11,400,127)]
def hx(c): return None if not c else '%02X%02X%02X'%tuple(int(round(v)) for v in c[:3])+('' if c[3]>=0.995 else '/%d'%round(c[3]*100))
NAVY='0A0658'
def pack(screens,positions):
    pal=[];svgs=[]
    def P(h):
        if h is None: return -1
        if h not in pal: pal.append(h)
        return pal.index(h)
    def S(s):
        s=re.sub(r' (aria-hidden|style|class|role|aria-label)="[^"]*"','',s).replace('></path>','/>').replace('></circle>','/>')
        if s not in svgs: svgs.append(s)
        return svgs.index(s)
    out=[]
    for sc,(name,x,y) in zip(screens,positions):
        N=[n for n in sc['nodes'] if not (n['w']<=2 or n['h']<=1.5)]
        ops=[];bg=NAVY
        # root background: first full-screen rect
        if N and N[0]['t']=='rect' and N[0]['w']>=389 and N[0]['h']>=843 and N[0]['f']: bg=hx(N[0]['f']); N=N[1:]
        # header bar
        hb=[n for n in N if n['t']=='rect' and n['x']==0 and n['y']==0 and n['w']>=389 and abs(n['h']-84)<1 and hx(n['f'])==NAVY]
        body=[n for n in N if n['t']=='rect' and n['x']==0 and abs(n['y']-84)<1 and n['w']>=389 and n['h']>=759]
        if hb or (bg==NAVY and body):
            inh=[n for n in N if n['y']+n['h']<=84.5 and n not in hb]
            title=[n for n in inh if n['t']=='text']; segs=[n for n in inh if n['t']=='rect' and abs(n['h']-3)<0.6 and abs(n['y']-74)<1]
            back=[n for n in inh if (n['t'] in('rect','svg')) and abs(n['x']-16)<1.5 and abs(n['y']-20)<1.5 and abs(n['w']-44)<1.5]
            arrow=[n for n in inh if n['t']=='svg' and abs(n['x']-27)<2 and abs(n['y']-31)<2]
            used=title[:1]+segs+back+arrow
            rest=[n for n in inh if n not in used]
            if len(title)==1 and not rest and len(segs) in (0,4):
                step=sum(1 for s_ in segs if hx(s_['f'])=='F9AE00')
                ops.append(['H',title[0]['s'],1 if back else 0,step if segs else 0])
                N=[n for n in N if n not in used and n not in hb]
                if body and hx(body[0]['f']): bg=hx(body[0]['f']); N=[n for n in N if n is not body[0]]
        i=0
        while i<len(N):
            n=N[i]
            if n['t']=='rect':
                f=hx(n['f']);bc=hx(n['bc']) if n['bw'] else None
                r=n['r'];pill=isinstance(r,(int,float)) and r>=min(n['w'],n['h'])/2-1
                nxt=N[i+1] if i+1<len(N) else None
                inside=nxt and nxt['t']=='text' and nxt['x']>=n['x']-1 and nxt['x']+nxt['w']<=n['x']+n['w']+1 and nxt['y']>=n['y'] and nxt['y']+nxt['h']<=n['y']+n['h']+1
                if n['tag']=='button' and 49<=n['h']<=58 and n['w']>=200 and pill and inside and nxt['fw']==700 and nxt['fs'] in (17,18):
                    kind='P' if f==NAVY else 'D' if f=='706D90' else 'S' if (not f and bc==NAVY and n['bw']==2) else None
                    if kind:
                        ops.append(['B',kind,round(n['x']),round(n['y']),round(n['w']),round(n['h']),nxt['s']]);i+=2;continue
                if isinstance(r,list): r=[round(v) for v in r]
                else: r=round(r,1) if r%1 else int(r)
                ops.append(['r',round(n['x'],1),round(n['y'],1),round(n['w'],1),round(n['h'],1),P(f),n['bw'] if bc else 0,P(bc),r]+([1] if n['bs']=='dashed' else []))
            elif n['t']=='text':
                lhp=round(n['lh']/n['fs']*100)
                st=next((k for k,(nm,fs,fw,lh) in enumerate(STY) if fs==n['fs'] and fw==n['fw'] and abs(lh-lhp)<=6),None)
                if st is None: st=[n['fs'],n['fw'],round(n['lh'],1)]
                ops.append(['t',round(n['x'],1),round(n['y'],1),round(n['w'],1),round(n['h'],1),st,P(hx(n['c'])),n['a'],n['s'],0 if n.get('one') else 1])
            elif n['t']=='svg': ops.append(['s',round(n['x'],1),round(n['y'],1),round(n['w'],1),round(n['h'],1),S(n['svg'])])
            elif n['t']=='img': ops.append(['i',round(n['x']),round(n['y']),round(n['w']),round(n['h']),n['alt']])
            elif n['t']=='chk': ops.append(['c',round(n['x'],1),round(n['y'],1),round(n['w'],1),round(n['h'],1),n['kind'],n['on']])
            i+=1
        out.append([name,x,y,bg,ops])
    return pal,svgs,out
def chunks(screens,positions,limit=38500):
    res=[];cur=[];curp=[]
    for sc,po in zip(screens,positions):
        cur.append(sc);curp.append(po)
        pal,svgs,o=pack(cur,curp)
        if len(json.dumps([pal,svgs,o],ensure_ascii=False,separators=(',',':')))>limit and len(cur)>1:
            cur.pop();curp.pop();res.append(pack(cur,curp));cur=[sc];curp=[po]
    if cur: res.append(pack(cur,curp))
    return res

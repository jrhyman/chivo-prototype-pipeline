"""Builds the sheet "Chivo illustrations" (https://claude.ai/artifact/Se6W1ReZDDZjPfp7sTKfnD): index.html and img/NNN.webp.
Run it from an empty folder: mkdir /tmp/sheet && cd /tmp/sheet && python3 <repository>/illustrations/sheet/make.py
It reads t.html beside this file and every drawing from this repository, and writes into the folder it is run from.
With the same Pillow (13.0.0, libwebp 1.6.0) the files come out byte for byte as the live ones, so compare their sha256 with the artifact's file list
before sending anything, and send only what differs (Dec 29, 2026: the whole sheet was reproduced that way).

Codes: U1.. and N1.. follow the order of the lists below, so an entry added in the middle would shift every later code. Never do that.
A new drawing carries its own code as a fourth value, e.g. (file, title, note, 117): it can then stand anywhere, takes no number from the others,
and its picture is img/<11 + code>.webp. Codes 1 to 116 came from the lists; the next free code is N118. A code is never used twice,
also not after its drawing is taken off the sheet (GONE) or got a U number (UCODE).
A drawing with an N code that gets placed on a screen stays where it is in the lists below, with its picture, and is named in PLACED with
its screen and in UCODE with the next U number: its card then stands in "Used", after U1 to U11, under that U code, and not in its old group.
Its N code is retired. That is Jeff's decision of Dec 31, 2026, 2:57 PM ET ("we should re number"); from Dec 30 until then such a drawing
kept its N code, so the records of those two days name the palace N2, the Maquilishuat N117, the palm N19, the Izalco volcano N1 and the
surfer N3. Only the code on the card changes: the picture keeps its file name, so the pictures come out byte for byte as before."""
import os,html,glob
from PIL import Image,ImageOps
HERE=os.path.dirname(os.path.abspath(__file__));I=os.path.dirname(HERE)+'/';M=I+'masters/';P=I+'production-1024/';S=I+'sun-series/';PH=I+'phone-explorations/'
SC=S+'candidates-2026-12-29/'
used=[
(M+'phone_illus_alpha_tight@3x.png','Everyone has a number','Your Phone Number (R2, L2, P1, C4)'),
(M+'accounts_illus_alpha_tight@3x.png','Shop and home','Choose an Account Type (R3) and the account lists (L3, L9, L13)'),
(M+'idcheck_illus_alpha_tight@3x.png','ID card and magnifying glass','Hello (R1), Welcome Back (L1), and the identity check intro (P2, C1)'),
(M+'verified_pocket_illus_alpha_tight@3x.png','Businessman putting his ID away','Your Identity Is Verified (P4, C3, R14, R15)'),
(M+'error_illus_cloud_behind_alpha@3x.png','Waiting out the rain','Identity Check Unavailable (R11, R12, R13) and expired ID (R14, R15)'),   # since build 862 PIN reset and Change Number (P4, C3) show no expired-ID screen of their own
(M+'izote_mirror_illus_alpha_tight@3x.png','Izote, the national flower','We’ve Updated Our Terms (L15)'),   # until master build 875 also on Politically Exposed Person (R18), where the National Palace (N2) stands since build 876
(M+'submitting_mirror_illus_alpha_tight@3x.png','Torogoz across the sun','Submitting Your Registration (R20), and Email Address (A10) in the post-KYC prototype'),
(M+'ready_illus_alpha_tight@3x.png','The toast','Your Account Is Ready (R20)'),
(M+'biometric_illus_alpha_tight@3x.png','One glance','Log In Faster Next Time (L5)'),
(M+'pinreset_illus_alpha_tight@3x.png','Student and the gold key','Your PIN Has Been Reset (P6)'),
(M+'newnumber_illus_alpha_tight@3x.png','Man on the phone','Your Phone Number Has Been Updated (C5)'),
]
# N drawings that are on a screen: code -> where. Their cards stand in "Used" after U1 to U11, in this order (the order of the screens in the app).
# Jeff, Dec 30, 2026, 11:19 PM ET, told that the sheet still listed the palace and the surfer as not on a screen: "update the sheret please".
# By then the post-KYC standalone (its build 23) also showed the tree, the palm and Izalco; the screens were read from its live boards.
# Dec 31, 2026, master build 876: the palace is on the master too, on Politically Exposed Person (Jeff, 10:08 AM ET: "Lets replace the PEP illustration with teh national palace."),
# so a caption here can name a master screen as well: write the master's screen first, as the torogoz's caption does.
# Dec 31, 2026, post-KYC build 24: the palace and the tree changed places in the standalone (Jeff, 10:17 AM ET, told that a new user would see the
# palace on PEP and again on Home minutes later: "for no transactions lets swap out the tree"). The tree is on Home while there are no transactions;
# that Settings takes the palace in return is the illustrations chat's reading, so that no drawing shows twice after log in.
PLACED={2:'Politically Exposed Person (R18), and Settings (A2) in the post-KYC prototype',117:'Post-KYC prototype: Home, while there are no transactions (L7)',19:'Post-KYC prototype: More Information (A4)',
        1:'Post-KYC prototype: ATMs (A5)',3:'Post-KYC prototype: Support (A9)'}
ready=[
(S+'IZALCO_up_alpha.png','Izalco volcano','Finished December 29'),(S+'CENTRO_HISTORICO_up_alpha.png','National Palace, San Salvador','Finished December 29'),
(S+'SURFER_up_alpha.png','Surfer','Finished December 28'),
(S+'MAQUILISHUAT_up_alpha.png','Maquilishuat, the national tree','Finished December 30',117),   # Jeff, Dec 29, 7:50 PM ET: "add this to the illustration artifcact"; Dec 30, 4:34 PM ET, on the pink blossom: "i think this is good. lets update it everywhere" (same code: the same drawing, redrawn blossom; the white one is MAQUILISHUAT_white_up_alpha.png)
(P+'F4_1024.png','Older man','Approved figure'),(P+'C1_1024.png','Businessman','Approved figure'),(P+'C2_1024.png','Shop owner','Approved figure'),
(P+'C3_1024.png','Factory worker','Approved figure'),(P+'C4_1024.png','Mother and child','Approved figure'),(P+'C5_1024.png','Young woman','Approved figure'),(P+'P1_1024.png','Padlock and key','Approved object')]
before=[
(M+'fisherman_illus_alpha_tight@3x.png','Fisherman','PEP and updated terms, builds 848 to 854. Replaced by the izote'),
(M+'coast_illus_alpha_tight@3x.png','Coast with boat and surfboard','PEP and updated terms, builds 823 to 847. Replaced by the fisherman'),
(M+'verified_businessman_illus_alpha_tight@3x.png','Businessman holding up his ID','Identity verified, builds 838 to 845. Replaced by the ID going into his jacket'),
(M+'verified_illus_alpha_tight@3x.png','ID card and stamp','Identity verified, builds 834 to 837. Replaced by the businessman'),
(M+'error_illus_alpha_tight@3x.png','Waiting out the rain, smaller','Identity check unavailable, builds 829 to 844. Replaced by the larger version')]
E=lambda d,*x:[(I+d+'/'+f,n,'') for f,n in x]
groups=[
('El Salvador in front of the sun',E('fisherman-explorations',('boat2.png','Fisherman, second version'),('izote2.png','Izote, second version'),('palm1.png','Palm, leaning right'),('../sun-series/PALM_LEFT_up_alpha.png','Palm, leaning left'),('../sun-series/SURFER_2_up_alpha.png','Surfer, second version'))+
 [(None,'Cathedral and National Palace','')]+[(SC+f+'.webp',n,'') for f,n in (('c2','Cathedral and palace, second version'),('c3','Cathedral and palace, third version'),('p1','National Palace, leaning palms'),('p3','National Palace, smaller'),('v1','Izalco with ash streaks, first version'),('v2','Izalco with ash streaks, second version'),('v3','Izalco with ash streaks, third version'))]),
('General scenes',E('general-explorations',('1A_snap.png','Volcano, wide'),('1B_snap.png','Volcano and hills'),('1C_snap.png','Volcano and palms'),('1D_snap.png','Volcano and palms, second version'),('1E_snap.png','Volcano and palms, third version'),('2A_snap.png','Coast with fishing boat'),('2B_snap.png','Coast with cliffs'),('2D_snap.png','Coast with surfboard, second version'),('2E_snap.png','Coast with surfboard, third version'),('3A_snap.png','Torogoz on a fence'),('3B_snap.png','Torogoz on a fence, second version'),('4A_snap.png','Ceiba tree and bench'),('4B_snap.png','Ceiba tree and bench, second version'),('5A_snap.png','Coffee harvest'),('5B_snap.png','Coffee harvest, second version'))),
('Phone number',[(f and PH+f,n,'') for f,n in ((None,'Five people in a row'),(None,'Five people, second version'),('P2_717.png','Helping with the number'),('P3_717.png','Here is my number'),(None,'Boy looking up at his mother'),(None,'Boy looking up, second version'),(None,'Larger group, first version'),(None,'Larger group, third version'))]),   # None: taken off the sheet (GONE); the eight studies are the files in phone-explorations/
('Accounts',E('accounts-explorations',('D1_snap.png','One woman, two accounts'),('D2_snap.png','Two doors'),('D3_snap.png','Two phones'),('D4_snap.png','Shop and home, navy door'),('D4c_snap.png','Shop and home, plainer window'),('D5_snap.png','Two hands, one phone'))),
('Identity check',E('idcheck-explorations',('ID1_snap.png','Taking a selfie'),('ID2_snap.png','ID card at an angle'),('ID3_snap.png','Checking the ID together'),('ID4_snap.png','ID card, small'),('ID5_snap.png','ID card, coarse dots'),('ID7_snap.png','ID card, second version'))),
('Identity verified',E('verified-explorations',('VER2_POCKET2_snap.png','Putting the ID away, second version'),('VER2_SHOW1_snap.png','Showing a real-size ID'),('VER2_SHOW2_snap.png','Showing a real-size ID, second version'),('VER2_WALK1_snap.png','Walking away with the ID'),('VER2_WALK2_snap.png','Walking away, second version'),('VER_BIZ1_snap.png','Businessman at a counter'),('VER_MAN_snap.png','Older man with his ID'),('VER_C_snap.png','Older man with his ID, wider'),('VER_DOOR_snap.png','Woman walking through the door'),('VER_A_snap.png','Gold ID card with a seal'),('VER_B_snap.png','Gold ID card and stamp'),('VER_B2_snap.png','White ID card and stamp, outlined'))),
('Identity check unavailable',E('error-explorations',('A1_snap.png','Unplugged'),('A2_snap.png','Unplugged, second version'),('B1_snap.png','Waiting on a bench'),('B2_snap.png','Waiting on a bench, second version'),('C2_snap.png','Umbrella, second version'),('C3_snap.png','Umbrella, coarse dots'),('C4_snap.png','Umbrella, medium dots'),('C5_snap.png','Umbrella, fine dots'))),
('Submitting',E('submitting-explorations',('SUB1_snap.png','Paper plane'),('SUB2_snap.png','Torogoz with an envelope'),('SUB3_snap.png','Cup of coffee'),('SUB4_snap.png','Torogoz with gold tail tips'),('SUB6_snap.png','Torogoz and a gold branch'))),
('Account ready',E('ready-explorations',('R1_snap.png','Jump for joy'),('R2_snap.png','Family celebrating'),('R3_snap.png','Gold fireworks'),('R4_snap.png','The toast, first idea'),('R5_snap.png','Group hug'),('R6_snap.png','Dancing'),('R8_snap.png','The toast, boy raising a phone'),('R9_snap.png','The toast with a hug'))),
('Log in faster',E('biometric-explorations',('BIO2_snap.png','Thumb on the phone'))),
('PIN reset',E('pinreset-explorations',('PIN1_snap.png','Tossing the key'),('PIN2_snap.png','Open padlock'),('PIN3_snap.png','Woman at her door'),('PIN4_snap.png','Carrying a giant key'),('PIN5_snap.png','Leaning on a modern key'),('PIN6_snap.png','Student with his phone'),('PIN8_snap.png','Leaning on a clover key'),('PIN9_snap.png','Leaning on a round key'))),
('Phone number updated',E('newnumber-explorations',('NUM1_snap.png','Phone and SIM card'),('NUM2_snap.png','Changing the SIM card'))),
('Figures and objects',E('figure-candidates',('C1_ref_b_full.png','Businessman, second version'),('C4_ref_a_full.png','Mother and child, second version'),('C5_ref_b_full.png','Young woman, second version'))+E('originals-as-generated',('C1.png','Businessman, original'),('C4.png','Mother and child, original'),('C5.png','Young woman, original'),('P1.png','Padlock and key, original'))+E('lock-candidates',('L1_snap.png','Padlock with a dotted key'),('L3_snap.png','Padlock, coarse dots'))),
]
n=0
GONE={13,15,16,17,18,37,*range(21,37),*range(38,44),53,54,57,59,61,62,63,65,66,*range(69,73),*range(74,78),*range(80,84),*range(89,97),*range(98,108),*range(84,89),44,45,*range(48,52),55,56,78,114,115,116,20}   # codes N.. Jeff took off the sheet, Dec 29, 2026; never reused. 20, the second surfer: Jeff, Dec 31, 9:55 AM ET, "remove n20"
def pic(p,num=None):
    global n
    if num is None: n+=1;num=n
    i=Image.open(p).convert('RGBA');b=Image.new('RGBA',i.size,'white');b.alpha_composite(i);b=b.convert('RGB')
    g=ImageOps.invert(b.convert('L')).point(lambda v:255 if v>40 else 0);x0,y0,x1,y1=g.getbbox();m=8;b=b.crop((max(0,x0-m),max(0,y0-m),min(b.width,x1+m),min(b.height,y1+m)))
    b.thumbnail((1000,1000),Image.LANCZOS);os.makedirs('img',exist_ok=True);f=f'img/{num:03d}.webp';b.save(f,quality=84,method=6);return f,b.size
# The U number of each drawing in PLACED, by its old N code, in the order the cards stand in (Jeff, Dec 31, 2026, 2:57 PM ET, asked whether the
# placed drawings get renumbered U12 to U16: "we should re number"). A drawing that is placed later gets the next number here and in PLACED.
UCODE={2:12,117:13,19:14,1:15,3:16}
assert list(UCODE)==list(PLACED) and list(UCODE.values())==list(range(len(used)+1,len(used)+1+len(PLACED))),'UCODE and PLACED name the same drawings in the same order, and the U numbers follow the last of the list used without a gap'
cnt={'U':0,'N':0};placed={}
def cards(L,k):
    o=[]
    for p,t,s,*own in L:
        if own:   # a drawing with its own code (117 and up): no number is taken from the lists
            if own[0] in GONE: continue
            c=f'{k}{own[0]}';code=own[0];f,(w,h)=pic(p,len(used)+own[0]);lazy=True
        else:
            cnt[k]+=1
            if k=='N' and cnt[k] in GONE:
                global n;n+=1;continue   # taken off the sheet by Jeff; its code is not reused
            c=f'{k}{cnt[k]}';code=cnt[k];f,(w,h)=pic(p);lazy=not(k=='U' and cnt[k]<7)
        if k=='N' and code in PLACED:   # on a screen: same picture, but the card goes to "Used" under its U code, with its screen as the note
            c=f'U{UCODE[code]}'
            placed[code]=f'<li><button type="button" id="{c}" data-src="{f}"><span class="pic"><img src="{f}" width="{w}" height="{h}" alt="" loading="lazy"></span><b>{html.escape(t)}</b><span class="s"><i>{c}</i>{html.escape(PLACED[code])}</span></button></li>';continue
        o.append(f'<li><button type="button" id="{c}" data-src="{f}"><span class="pic"><img src="{f}" width="{w}" height="{h}" alt="" loading="{"lazy" if lazy else "eager"}"></span><b>{html.escape(t)}</b><span class="s"><i>{c}</i>{html.escape(s)}</span></button></li>')
    return '<ul>'+''.join(o)+'</ul>'
U=cards(used,'U');R=cards(ready,'N');B=cards(before,'N');G=''.join(f'<h3>{t}</h3>'+h.replace('<ul>','<ul class="sm">') for t,h in [(t,cards(L,'N')) for t,L in groups] if '<li>' in h)
assert set(placed)==set(PLACED),('PLACED names a code that has no card',set(PLACED)-set(placed))
assert U.endswith('</ul>');U=U[:-5]+''.join(placed[c] for c in PLACED)+'</ul>'
import re;C=lambda h:len(re.findall('<li>',h));nu,nr,nb,ne=C(U),C(R),C(B),C(G);cnt['N']=nr+nb+ne;print(cnt,nu,nr,nb,ne)
t=open(HERE+'/t.html').read()
was=[f'U{u} was N{c}' for c,u in UCODE.items()]   # the sentence under "Used in the prototypes" that says which codes the later ones had
for k,v in dict(USED=U,READY=R,BEFORE=B,REST=G,NU=nu,NN=cnt['N'],NR=nr,NB=nb,NE=ne,UNEW=f'U{min(UCODE.values())} to U{max(UCODE.values())}',UWAS=', '.join(was[:-1])+' and '+was[-1]).items(): t=t.replace('%'+k+'%',str(v))
assert '%' not in re.sub(r'<style.*?</style>|<script.*?</script>','',t,flags=re.S).replace('100%',''),'a placeholder was left in the page'
open('index.html','w').write(t)

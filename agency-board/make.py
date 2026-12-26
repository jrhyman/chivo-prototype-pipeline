import json,os,re,shutil
st=json.load(open('states.json')); ms={m['i']:m for m in json.load(open('measure.json'))}
def find(rid,state):
    for i,s in enumerate(st):
        if s['row'].split(' ')[0]==rid and s['state']==state: return i
    raise SystemExit('missing %s %s'%(rid,state))
A=[('W','opens','Welcome'),('R3','opens','Registration type'),('R18','opens','Politically exposed person'),
 ('R9','opens','Document scan step'),('R11','SDK: CAN’T START','Identity check unavailable (outage)'),
 ('P4','NETKI: EXPIRED','ID check: document expired'),
 ('R20','opens','Results: submitting'),('R20','after a few seconds','Results: account ready'),('R20','RESULT: REVIEW, after a few seconds','Results: under review'),
 ('R6','opens','Create PIN'),('L4','opens','Enter PIN'),
 ('L3','ACCOUNTS: 2','Choose an account (2 accounts)'),('L13','opens','Choose an account (some verified)'),('L9','opens','Which account to verify'),
 ('L5','opens','Biometric offer (iPhone)'),('L5','OS: ANDROID','Biometric offer (Android)'),
 ('L15','opens','Updated terms'),
 ('L14','opens','Application under review'),('L14','REVIEW: DECLINED','Application declined'),('L14','REVIEW: DECLINED · OLD ACCOUNT','Old account: problem validating'),
 ('A1','EMAIL: NONE','Profile (no email)'),('A1','opens','Profile (email not confirmed)'),
 ('P2','opens','PIN reset: identity check intro'),('C1','opens','Change phone: identity check intro'),
 ('P6','opens','PIN reset done'),('C5','opens','Phone number updated'),('C5','RESULT: FAILED','Could not verify your identity')]
B=[('R2','opens','Phone number (Register)'),('L2','opens','Phone number (Log in)'),('R4','opens','ID details (Personal)'),('R5','opens','ID details (Business)'),
 ('R7','opens','Contact and address (Personal)'),('R7','ACCOUNT: BUSINESS','Contact and address (Business)'),('R8','opens','Address in El Salvador'),('P3','opens','Identity check: document details')]
out='/home/claude/illus/pub/project'; shutil.rmtree('/home/claude/illus/pub',ignore_errors=True); os.makedirs(out)
SK='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>%s</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap">
<style>
body{margin:0}
button{font-family:inherit}
</style>
</helmet>
%s
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":390,"height":844}}'>
class Component extends DCLogic {
renderVals() {
return {};
}
}
</script>
</body>
</html>
'''
boards={};order=[];rows=[]
def emit(group,idx,rid,state,name,kb):
    i=find(rid,state); m=ms[i]; h=st[i]['html']
    assert '{{' not in h and '}}' not in h, name
    h=h.replace('/_blob/5a99ecce35b1e2e129a9ca838c8c6c8a','/_blob/3f835c326f32be271e77c94c36813f76')
    assert '/_blob/' not in h.replace('/_blob/3f835c326f32be271e77c94c36813f76',''), name
    t,b=m['at']; g=b-t
    dark = rid=='W'
    col='#F9AE00' if dark else '#B07A00'
    lab='Open space · %d px'%g+(' · the keyboard covers the lower part while typing' if kb else '')
    ov='<div aria-hidden="true" style="position: absolute; left: 16px; right: 16px; top: %dpx; height: %dpx; box-sizing: border-box; border: 2px dashed %s; border-radius: 16px; background: rgba(249,174,0,0.07); display: flex; align-items: center; justify-content: center; padding: 0 20px; text-align: center; font: 700 13px/1.35 Lato, system-ui, sans-serif; color: %s; letter-spacing: 0.02em; pointer-events: none; z-index: 50">%s</div>'%(t+8,g-16,col,col,lab)
    assert h.rstrip().endswith('</div>')
    k=h.rstrip().rfind('</div>'); h=h[:k]+ov+'</div>'
    fn='%s%02d_%s.dc.html'%(group,idx,re.sub(r'[^A-Za-z0-9]+','',name)[:28])
    open(os.path.join(out,fn),'w').write(SK%(name,h))
    return fn,'%s · %s · %d px open'%(rid,name,g),g
PER=7; DX=470; DY=964
y0=0
items=[emit('A',n+1,*x,False) for n,x in enumerate(A)]
for n,(fn,title,g) in enumerate(items):
    boards[fn]={'x':(n%PER)*DX,'y':y0+(n//PER)*DY,'w':390,'h':844,'radius':28,'title':title}; order.append(fn)
rowsA=(len(items)+PER-1)//PER
yB=y0+rowsA*DY+260
itemsB=[emit('B',n+1,*x,True) for n,x in enumerate(B)]
for n,(fn,title,g) in enumerate(itemsB):
    boards[fn]={'x':(n%PER)*DX,'y':yB+(n//PER)*DY,'w':390,'h':844,'radius':28,'title':title}; order.append(fn)
W=PER*DX-80
canvas={'v':3,'title':'Chivo 4.0: screens with space for illustrations','launch':{'view':'canvas'},'pages':[],'boards':boards,'order':order,
 'notes':{'heading':{'kind':'title1','x':0,'y':-420,'maxW':W,'text':'Screens with open space for illustrations'},
  'about':{'x':0,'y':-300,'w':1500,'text':'Snapshot of the onboarding prototype, build 790 (Dec 15, 2026), in English. %d screens: every screen and state with an open band at least 140 px tall across the full width of a 390 × 844 frame. The dashed box marks the tallest open band on each screen; the px figure is its height. Test controls and the build label are left out. Each frame name starts with the JUMP row where the screen is found in the prototype.'%(len(items)+len(itemsB))},
  'secA':{'x':1560,'y':-300,'w':1500,'text':'First group (%d screens): the open space is free at all times.\n\nSecond group, at the bottom (%d screens): the open space is there when the screen opens, but the phone keyboard covers the lower part of it while the user types. An illustration there would sit above the keyboard line or be hidden during typing.'%(len(items),len(itemsB))},
  'secB':{'kind':'title1','x':0,'y':yB-170,'maxW':W,'text':'Open when the screen loads; the keyboard covers part of it while typing'},
  'notin':{'x':0,'y':yB+((len(itemsB)+PER-1)//PER)*DY+40,'w':1500,'text':'Not shown, because the tallest open band is under 140 px: privacy notices (R1, L1), source and use of funds (R16, R17), declaration (R19), document scan for Business (R10), ID check in progress and its results (R14, R15), repeat scan (L12), known-device unlock (L6), Home (L7, L8), the limit screens (P7, C6). Also not shown: Netki’s capture screens (R11 to R13), which are Netki’s own design.'}},
 'designSystems':[]}
json.dump(canvas,open(os.path.join(out,'canvas.json'),'w'),ensure_ascii=False,indent=1)
print(len(order),'boards'); 
for fn in order: print(boards[fn]['title'])
print(json.dumps([{'as':'project/'+f,'path':out+'/'+f} for f in sorted(os.listdir(out))]))

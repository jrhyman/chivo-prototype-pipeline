import json,re,html
NAVY='#101A3C'; YEL='#F9AE00'; CREAM='#F4F1EA'; INK='#101A3C'; MUTE='#5B6078'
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
</style>
</helmet>
%s
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":%d,"height":%d}}'>
class Component extends DCLogic {
renderVals() {
return {};
}
}
</script>
</body>
</html>
'''
e=html.escape
def chip(t): return '<span style="display: inline-block; padding: 6px 14px; border-radius: 999px; background: %s; color: #FFFFFF; font-size: 20px; font-weight: 700; letter-spacing: 0.02em; margin: 0 8px 8px 0">%s</span>'%(NAVY,e(t))
def para(t,size=21): return '<p style="margin: 0 0 14px; font-size: %dpx; line-height: 1.5; color: %s">%s</p>'%(size,INK,e(t))
def label(t,c=None): return '<div style="font-size: 16px; font-weight: 900; letter-spacing: 0.14em; text-transform: uppercase; color: %s; margin: 0 0 12px">%s</div>'%(c or '#9A6B00',e(t))
# header
W=2990;H=700
need=[('1','Accounts','358 × 340 px','L3, L13, L9'),('2','General','358 × 263 px','L15, R18'),('3','Error','358 × 276 px','R11, P4'),('4','Phone number','358 × 340 px','R2, L2'),('5','Contact','358 × 264 px','R7 Personal, R7 Business')]
rows=''.join('<div style="display: flex; align-items: center; gap: 16px; padding: 13px 0; border-bottom: 1px solid #E4DECF"><span style="flex: none; width: 40px; height: 40px; border-radius: 999px; background: %s; color: %s; font-size: 20px; font-weight: 900; display: flex; align-items: center; justify-content: center">%s</span><span style="flex: 1; font-size: 23px; font-weight: 900; color: %s">%s</span><span style="flex: none; width: 170px; font-size: 21px; font-weight: 700; color: %s">%s</span><span style="flex: none; width: 250px; font-size: 20px; color: %s">%s</span></div>'%(YEL,NAVY,n,INK,e(a),INK,e(s),MUTE,e(sc)) for n,a,s,sc in need)
guides=['One image per group, identical on every screen in the group.','No words in the artwork. The app runs in Spanish and English.','The artwork sits directly on the screen’s cream background (#F4F1EA), so it needs a transparent background.','Brand colours: navy #101A3C and yellow #F9AE00. See the Chivo brand guide for the full palette.','Sizes are in pixels on a 390 px wide screen. Deliver each illustration as SVG, or as PNG at three times the size shown (358 × 340 becomes 1074 × 1020).']
gl=''.join('<div style="display: flex; gap: 14px; margin: 0 0 14px"><span style="flex: none; width: 10px; height: 10px; border-radius: 999px; background: %s; margin-top: 11px"></span><span style="font-size: 21px; line-height: 1.5; color: %s">%s</span></div>'%(YEL,INK,e(g)) for g in guides)
head='''<div style="width: %dpx; height: %dpx; position: relative; overflow: hidden; font-family: Lato, system-ui, sans-serif; background: %s; color: %s; display: flex">
<div style="flex: none; width: 820px; box-sizing: border-box; background: %s; color: #FFFFFF; padding: 64px 64px 56px; display: flex; flex-direction: column">
<div style="font-size: 18px; font-weight: 900; letter-spacing: 0.16em; text-transform: uppercase; color: %s">Illustration brief</div>
<h1 style="margin: 22px 0 0; font-size: 68px; line-height: 1.05; font-weight: 900; letter-spacing: -0.01em">Chivo 4.0 app: illustrations needed</h1>
<p style="margin: 26px 0 0; font-size: 25px; line-height: 1.45; color: #D5D9EA">Five illustrations. Each is one image at one size, used on more than one screen.</p>
<div style="flex: 1"></div>
<div style="display: flex; align-items: center; gap: 14px; font-size: 19px; color: #AEB5D3"><span style="width: 44px; height: 6px; border-radius: 3px; background: %s"></span>Screens captured Dec 15, 2026 · phone size 390 × 844 px</div>
</div>
<div style="flex: 1; display: flex; gap: 56px; padding: 60px 64px 48px; box-sizing: border-box">
<div style="flex: 0.9">%s%s%s%s%s</div>
<div style="flex: 1.25">%s%s<p style="margin: 18px 0 0; font-size: 20px; line-height: 1.5; color: %s">Each size is the largest that fits every screen in its group. The image has to work at exactly that size, with no cropping.</p></div>
<div style="flex: 1">%s%s</div>
</div>
</div>'''%(W,H,CREAM,INK,NAVY,YEL,YEL,
 label('About this board'),para('These are screens from the Chivo 4.0 app (registration and log in).'),para('A dashed box marks where an illustration goes and gives its size. The dashed boxes are placeholders, not artwork.'),para('The code at the start of each screen’s name (L3, R18, P4 …) is its reference in our prototype. Quote it when you have a question about a screen.'),para('The wording on the screens may still change.'),
 label('What we need'),rows,MUTE,label('Guidelines'),gl)
open('pub7/P0_Brief.dc.html','w').write(SK%('Illustration brief',head,W,H))
# group panels
PW=640;PH=844
def panel(fn,num,name,size,screens,where,watch,title):
    numbox='<div style="width: 84px; height: 84px; border-radius: 999px; background: %s; color: %s; font-size: 44px; font-weight: 900; display: flex; align-items: center; justify-content: center">%s</div>'%(YEL,NAVY,num) if num else '<div style="width: 84px; height: 10px; border-radius: 5px; background: %s"></div>'%YEL
    sizeb='<div style="margin: 18px 0 0; display: inline-block; padding: 10px 20px; border-radius: 14px; background: rgba(249,174,0,0.16); border: 2px dashed #B07A00; color: #7A5200; font-size: 28px; font-weight: 900; letter-spacing: 0.01em">%s</div>'%e(size) if size else ''
    body=''
    if screens: body+=label('Used on')+'<div style="margin: 0 0 18px">'+''.join(chip(s) for s in screens)+'</div>'
    body+=label('Where it shows' if num else 'About these screens')+''.join(para(p,22) for p in where)
    if watch: body+='<div style="height: 8px"></div>'+label('Watch for')+''.join(para(p,22) for p in watch)
    h='''<div style="width: %dpx; height: %dpx; position: relative; overflow: hidden; font-family: Lato, system-ui, sans-serif; background: #FFFFFF; color: %s; display: flex; flex-direction: column">
<div style="background: %s; color: #FFFFFF; padding: 44px 48px 40px">%s<h2 style="margin: 24px 0 0; font-size: 46px; line-height: 1.08; font-weight: 900">%s</h2>%s</div>
<div style="flex: 1; padding: 40px 48px; box-sizing: border-box">%s</div>
</div>'''%(PW,PH,INK,NAVY,numbox,e(name),sizeb.replace('color: #7A5200','color: #FFD47A').replace('#B07A00',YEL),body)
    open('pub7/'+fn,'w').write(SK%(title,h,PW,PH))
P=[('P1_Accounts.dc.html','1','Accounts illustration','358 × 340 px',['L3','L13','L9'],['On the screens where a user picks one of several accounts on the same phone number.'],['The image sits at the bottom of the screen. The space above it changes with the number of accounts listed, so nothing in the image should depend on what is above it.','It is not tied to the wording on the screen.'],'1 · Accounts illustration'),
 ('P2_General.dc.html','2','General illustration','358 × 263 px',['L15','R18'],['On screens that have nothing in common: updated terms, and a compliance question.'],['An all-purpose image in the same style as the others. It must not refer to the content of the screen.'],'2 · General illustration'),
 ('P3_Error.dc.html','3','Error illustration','358 × 276 px',['R11','P4'],['On error and problem screens. This is the one default image for all of them.'],['These screens already show an amber information badge above the heading.','The image should say “something did not work”, calmly. The user can always try again or get help.'],'3 · Error illustration'),
 ('P4_Phone.dc.html','4','Phone number illustration','358 × 340 px',['R2','L2'],['Under the phone number field, when registering and when logging in.'],['The phone keyboard covers the lower part of the screen while the user types, so the lower part of this box is hidden then.','Keep what matters in the upper half of the image.'],'4 · Phone number illustration'),
 ('P5_Contact.dc.html','5','Contact illustration','358 × 264 px',['R7 Personal','R7 Business'],['Under the contact form, for a personal account and for a business account.'],['The phone keyboard covers the lower part of the screen while the user types, so the lower part of this box is hidden then.','Keep what matters in the upper half of the image.'],'5 · Contact illustration'),
 ('P6_Other.dc.html','','Other screens with open space','',[],['These screens also have open space. Each dashed box shows its height.','No illustration is assigned to them yet. They are here for reference only.'],[],'Other screens with open space')]
for p in P: panel(*p)
json.dump([[p[0],p[7]] for p in P],open('pub7/panels.json','w'))
print('ok')

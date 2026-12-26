import json,re,html
c=json.load(open('live13/canvas.json'))
def parts(f):
    t=open('live13/'+f,encoding='utf8').read(); body=t[t.index('</helmet>')+9:t.index('</x-dc>')].strip()
    i=body.index('<div style="flex: 1; display: flex; gap: 56px')
    navy=body[:i]; navy=navy[navy.index('<div style="flex: none; width: 820px'):]; navy=navy[navy.index('>')+1:navy.rindex('</div>')]
    a=navy.index('<div style="display: flex; gap: 12px; margin: 0 0 36px">'); b=navy.index('</div>',a)+6; navy=navy[:a]+navy[b:]
    navy=navy.replace('<div style="flex: 1"></div>','<div style="height: 36px"></div>'); assert '<a ' not in navy
    right=body[i:]; right=right[right.index('>')+1:]; right=right[:right.rindex('</div>')]; right=right[:right.rindex('</div>')]
    n=0
    for a,b in [('<div style="flex: 0.9">','<div style="flex: 1 1 380px; min-width: 0">'),('<div style="flex: 1.25">','<div style="flex: 1.5 1 560px; min-width: 0">'),('<div style="flex: 1">','<div style="flex: 1 1 380px; min-width: 0">')]:
        assert right.count(a)==1,a; right=right.replace(a,b)
    right,k=re.subn(r'<p style="[^"]*">(This board has two pages|Este tablero tiene dos páginas)[^<]*</p>','',right); assert k==1
    assert '{{' not in navy+right
    return navy,right
def rows(pg):
    r={}
    for k,b in c['boards'].items():
        if b.get('page')==pg and b['y']>=0: r.setdefault(b['y'],[]).append((b['x'],k,b.get('title',''),b['w']))
    return [sorted(r[y]) for y in sorted(r)]
def block(pg,f,es):
    navy,right=parts(f)
    on='height: 48px; padding: 0 24px; border-radius: 999px; background: #F9AE00; border: 2px solid #F9AE00; color: #101A3C; font-family: inherit; font-size: 18px; font-weight: 900; cursor: pointer'
    off='height: 48px; padding: 0 24px; border-radius: 999px; background: transparent; border: 2px solid #F9AE00; color: #FFFFFF; font-family: inherit; font-size: 18px; font-weight: 900; cursor: pointer'
    o='<div style="background: #101A3C; color: #FFFFFF; padding: 40px 48px 48px">'
    o+='<div role="group" aria-label="%s" style="display: flex; flex-wrap: wrap; gap: 12px; margin: 0 0 36px"><button type="button" onClick="{{ setEn }}" style="%s">English</button><button type="button" onClick="{{ setEs }}" style="%s">Español</button></div>'%('Idioma' if es else 'Language',off if es else on,on if es else off)
    o+='<div style="max-width: 900px">'+navy+'</div></div>\n'
    o+='<div style="display: flex; flex-wrap: wrap; gap: 40px 56px; padding: 48px 48px 24px">'+right+'</div>\n'
    for row in rows(pg):
        o+='<section style="display: flex; flex-wrap: wrap; align-items: flex-start; gap: 32px; padding: 40px 48px; border-top: 1px solid #E4DECF; zoom: 0.66">\n'
        opened=False
        for x,k,title,w in row:
            stem=k[:-8]; assert k.endswith('.dc.html')
            if w==640:
                o+='<div style="flex: none; width: 640px; height: 844px; border-radius: 20px; overflow: hidden; margin-top: 46px; box-shadow: 0 2px 10px rgba(16,26,60,0.10)"><dc-import name="%s" hint-size="640px,844px"></dc-import></div>\n'%stem
                o+='<div style="flex: 1 1 390px; min-width: 0; display: flex; flex-wrap: wrap; align-items: flex-start; gap: 32px">\n'; opened=True
            else:
                o+='<div style="flex: none; width: 390px"><div style="height: 46px; font-size: 20px; line-height: 1.15; font-weight: 700; color: #5B6078; overflow: hidden">%s</div><div style="width: 390px; height: 844px; border-radius: 28px; overflow: hidden; box-shadow: 0 2px 10px rgba(16,26,60,0.14)"><dc-import name="%s" hint-size="390px,844px"></dc-import></div></div>\n'%(html.escape(title,quote=False),stem)
        assert opened; o+='</div>\n</section>\n'
    return o
page='''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Chivo 4.0 illustration brief</title>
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
<div style="min-height: 100vh; background: #F4F1EA; color: #101A3C; font-family: Lato, system-ui, sans-serif">
<sc-if value="{{ en }}" hint-placeholder-val="{{ true }}">
<div lang="en">
%s</div>
</sc-if>
<sc-if value="{{ es }}" hint-placeholder-val="{{ false }}">
<div lang="es">
%s</div>
</sc-if>
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{"$preview":{"width":1440,"height":8000}}'>
class Component extends DCLogic {
renderVals() {
var es = (this.state && this.state.lang) === 'es';
var self = this;
return { en: !es, es: es, setEn: function () { self.setState({ lang: 'en' }); }, setEs: function () { self.setState({ lang: 'es' }); } };
}
}
</script>
</body>
</html>
'''%(block('en','P0.html',False),block('es','ES_P0.html',True))
open('pub13/Main.dc.html','w',encoding='utf8').write(page)
assert 'Main.dc.html' not in c['boards']
c['pages'].append({'id':'full','name':'Full brief'})
c['boards']['Main.dc.html']={'x':0,'y':0,'w':1440,'h':8000,'title':'Full brief (scrolling page, English / Español)','page':'full','expand':'fill','is_interactive':True}
c['order'].append('Main.dc.html'); c['launch']={'view':'focused','file':'Main.dc.html'}
json.dump(c,open('pub13/canvas.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
print(len(page),page.count('<dc-import'))

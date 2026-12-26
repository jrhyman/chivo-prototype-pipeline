import re,json,glob,os
SRC='/home/claude/suite/src/'
s=json.load(open('str.json'))
clicks={o['t'] for o in json.load(open('clicks.json')) if o['kinds']==['button']}
out={}
for f in sorted(glob.glob(SRC+'*.dc.html')):
    b=os.path.basename(f).replace('.dc.html','')
    if b not in s: continue
    t=open(f).read()
    tpl=t[:t.find('<script type="text/x-dc"')]; js=t[t.find('<script type="text/x-dc"'):]
    en={x['k']:x['en'] for x in s[b]}
    keys={}
    for m in re.finditer(r'<(button|a)\b([^>]*)>([\s\S]*?)</\1>',tpl):
        attrs,body=m.group(2),m.group(3)
        if re.search(r'role="(radio|checkbox|option|switch|tab)"',attrs): continue
        for h in re.findall(r'\{\{\s*([\w.\[\]]+)\s*\}\}',body):
            if h.startswith('t.') or h.startswith('T.'):
                keys.setdefault(h.split('.',1)[1],'direct')
            else:
                name=h.split('.')[-1]
                for mm in re.finditer(r'\b%s\s*:\s*([^\n]{0,400})'%re.escape(name),js):
                    seg=re.split(r',\s*[A-Za-z_]\w*\s*:',mm.group(1))[0]
                    for k in re.findall(r'\b[TtS]\.(\w+)',seg): keys.setdefault(k,'via '+name)
    out[b]={k:(en[k],v) for k,v in keys.items() if k in en and isinstance(en[k],str)}
tot=0
for b in out:
    for k,(v,how) in out[b].items():
        tot+=1; print(('*' if v in clicks else ' '),b.ljust(18),k.ljust(16),'|',v[:90],'|',how)
print(tot)
json.dump(out,open('cand.json','w'))

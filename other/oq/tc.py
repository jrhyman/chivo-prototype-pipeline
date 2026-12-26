import re,json
MINOR={'a','an','the','and','or','but','for','nor','of','on','in','to','at','by','with','from','as'}
def tc(s):
    w=s.split(' ');o=[]
    for i,x in enumerate(w):
        core=x
        if i>0 and i<len(w)-1 and x.lower() in MINOR: o.append(x.lower());continue
        if x[:1].islower(): x=x[:1].upper()+x[1:]
        o.append(x)
    return ' '.join(o)
cand=json.load(open('cand.json'));s=json.load(open('str.json'))
SKIP_KEY=re.compile(r'^(sv|us|intl|privacy|terms|chipFrom|smsFrom|smsNow|smsBody|andApp|selectCountry|checking|resendIn|nudgeDone)$|^(ios|and)[A-Z]')
plan={}
for b,ks in cand.items():
    for k,(v,how) in ks.items():
        if SKIP_KEY.search(k): continue
        if b=='Netki' and k not in('tryAgain','exit'): continue
        n=tc(v)
        if n!=v: plan.setdefault(b,{})[k]=(v,n)
json.dump(plan,open('plan.json','w'))
for b in plan:
    for k,(v,n) in plan[b].items(): print(b.ljust(18),k.ljust(14),v,'→',n)
print(sum(len(x) for x in plan.values()))
# other short strings not candidates, to eyeball
print('--- other short strings')
seen={(b,k) for b in cand for k in cand[b]}
for b in s:
    for x in s[b]:
        v=x['en']
        if isinstance(v,str) and (b,x['k']) not in seen and 1<len(v.split())<=4 and not v.endswith(('.',':','…')) and tc(v)!=v and not re.match(r'^(ios|and)[A-Z]',x['k']) and b!='Netki': print('   ',b,x['k'],'|',v)

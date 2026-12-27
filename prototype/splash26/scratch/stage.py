import glob,json,re,os,subprocess
R='/home/claude/chivo-prototype-pipeline/prototype/'; S='/home/claude/work/scratch/project/'
M={'1f18c26276d643b5bdffeb27dfb67688':'95cb0445e1c971234a8dff4886214dc5','328bbdf7e3073f672966f9cd6d0c9be0':'71c0e4e418e4a046b26e9598e737c2dd','5a99ecce35b1e2e129a9ca838c8c6c8a':'a50c12e66f05140900be1110f04eebae','5d40c2f9f1116303b80fa2caa7c16059':'9e89e40afdb1740f96f1a06b93c533dd','6c03ff43e622ec0d674b7aa0e916436c':'cf395c7f34a958178f6dca5282d44c69','8eb02897db1b04e33a7bc31e8db489b7':'ea9fc436406a325c578b41b280cc25d0','b35c0b504106c56e922ca006f87dd9be':'70abb11d6d8e67276d14af5e44aa54c6','dba2d46a80c6c54bbecd336d65111c4b':'4bc73ffb032b316cc0fdbee433e5eb56','eadd4342fbcc5a0f52847ac8069b27a9':'7f3715fd14cd7f46b329713d797f2b0c','f5f6552d327d9b6a3561fd185958db83':'08f688d93328a7a4540004fcd8f12578'}
import sys; sys.path.insert(0,R+'splash26'); import apply as A
out='/home/claude/work/pub/project/'; os.makedirs(out,exist_ok=True)
for f in glob.glob(R+'out/*.dc.html'):
    n=os.path.basename(f); t=open(f,encoding='utf-8').read()
    if n=='Main.dc.html':
        t=A.apply(t); open(S+n,'w',encoding='utf-8').write(t)
        t,k1=re.subn(r"masterLabel: L\('Master Prototype', '[^']*'\)","masterLabel: L('Animation test', 'Prueba de animación')",t)
        t,k2=re.subn(r"tourOpen: \(props\.devOverlay \?\? true\) \? firstVisit\(\) : false","tourOpen: false",t); print('label',k1,'guide',k2)
    for a,b in M.items(): t=t.replace(a,b)
    open(out+n,'w',encoding='utf-8').write(t)
c=json.load(open(R+'outeng/canvas.json')); c['title']='Chivo opening animation test (private, not the master)'; json.dump(c,open(out+'canvas.json','w'),indent=1,ensure_ascii=False); print(c['launch'],len(c['boards']))

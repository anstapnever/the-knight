import sys,os,glob
from PIL import Image
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/models/'
HERO={'knight','helmet','dragon','dragon_head','cockpit','claw'}
for f in sorted(glob.glob(R+'*.src.jpg')):
    n=os.path.basename(f)[:-8]; name,k=n.rsplit('_',1); out=R+n+'.jpg'
    if os.path.exists(out): continue
    im=Image.open(f).convert('RGB'); s=(4096 if name in HERO else 2048) if k!='r' else (2048 if name in HERO else 1024)
    if im.size[0]>s: im=im.resize((s,s),Image.LANCZOS)
    im.save(out,quality=95,subsampling=0); print(n,im.size)

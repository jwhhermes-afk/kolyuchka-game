# Замок и отмычка сундука из Gemini (пурпурный фон): python3 tools/build_lock.py замок.jpg отмычка.jpg
# Вырезает фон, сжимает, пишет assets/lock/*.png и вшивает между метками /*LOCKIMG*/…/*LOCKIMG_END*/ в index.html
import numpy as np, sys, base64, io, re
from PIL import Image
def cut(p,maxw,maxh):
    im=np.asarray(Image.open(p).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2);a=np.clip((d-70)/90,0,1)
    m=np.minimum(im[...,0],im[...,2]);sp=np.clip(m-im[...,1],0,None)*(1-a);im[...,0]-=sp;im[...,2]-=sp
    rgba=np.dstack([np.clip(im,0,255),a*255]).astype(np.uint8);img=Image.fromarray(rgba,'RGBA')
    img=img.crop(img.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox())
    s=min(maxw/img.width,maxh/img.height);return img.resize((round(img.width*s),round(img.height*s)),Image.BOX)
out={}
for k,p,w,h in(('lock',sys.argv[1],340,300),('pick',sys.argv[2],60,160)):
    im=cut(p,w,h);im.save('assets/lock/%s.png'%k,optimize=True);b=io.BytesIO();im.save(b,'PNG',optimize=True);out[k]=base64.b64encode(b.getvalue()).decode();print(k,im.size,len(out[k]))
line="/*LOCKIMG*/const LOCKIMG={lock:'%s',pick:'%s'};/*LOCKIMG_END*/"%(out['lock'],out['pick'])
s=open('index.html',encoding='utf-8').read()
if '/*LOCKIMG*/' in s: s=re.sub(r'/\*LOCKIMG\*/.*?/\*LOCKIMG_END\*/',lambda m:line,s,flags=re.S)
else:
    k='/* ===== отмычка: мини-игра в сундуке ===== */';assert k in s;s=s.replace(k,k+'\n'+line+"\nconst LKI={};for(const k in LOCKIMG){const i=new Image();i.src='data:image/png;base64,'+LOCKIMG[k];LKI[k]=i}\nconst lkOk=k=>LKI[k].complete&&LKI[k].naturalWidth>0;",1)
open('index.html','w',encoding='utf-8').write(s)

# Громоотвод и заряженный штырь сети грозового ежа (Gemini, по одной картинке на пурпурном фоне):
#   python3 -I tools/build_storm_pegs.py громоотвод.jpg узел.jpg
# Вырезает фон, убирает пурпурную кайму и отдельные искорки вокруг, вписывает в 64px.
# -> assets/board/storm_pegs.png (2 кадра по 64px: 0 громоотвод, 1 узел сети)
#    и вшивает в index.html между /*STPEG*/ и /*STPEG_END*/
import numpy as np, sys, base64, io, re
from PIL import Image
from PIL import ImageFilter
from collections import deque
S=64
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2);a=np.clip((d-70)/90,0,1)
    # снимаем пурпур с полупрозрачной каймы: im = a*цвет + (1-a)*пурпур
    M=np.array([255.,0,255.]);aa=np.maximum(a,1e-3)[...,None];im=np.where(a[...,None]<1,(im-(1-aa)*M)/aa,im)
    im=np.clip(im,0,255);r,g,b=im[...,0],im[...,1],im[...,2]
    pink=np.clip(np.minimum(r,b)-g-25,0,None);im[...,0]=r-pink;im[...,2]=b-pink*0.5
    # только главное пятно (без отдельных искорок)
    msk=Image.fromarray(((a>0.4)*255).astype(np.uint8)).resize((a.shape[1]//4,a.shape[0]//4)).filter(ImageFilter.MaxFilter(5))
    mk=np.asarray(msk)>0;h,w=mk.shape;keep=np.zeros_like(mk);q=deque([(h//2,w//2)]);keep[h//2,w//2]=True
    while q:
        y,x=q.popleft()
        for yy,xx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
            if 0<=yy<h and 0<=xx<w and mk[yy,xx] and not keep[yy,xx]:keep[yy,xx]=True;q.append((yy,xx))
    a=a*(np.asarray(Image.fromarray((keep*255).astype(np.uint8)).resize((a.shape[1],a.shape[0])))>0)
    return Image.fromarray(np.dstack([np.clip(im,0,255).astype(np.uint8),(a*255).astype(np.uint8)]))
def fit(cell):
    bb=cell.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox();cell=cell.crop(bb)
    k=(S-2)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    f=Image.new('RGBA',(S,S),(0,0,0,0));f.paste(cell,((S-cell.width)//2,(S-cell.height)//2));return f
out=Image.new('RGBA',(S*2,S),(0,0,0,0))
for i,f in enumerate(sys.argv[1:3]):out.paste(fit(key(f)),(i*S,0))
out.save('assets/board/storm_pegs.png',optimize=True)
b=io.BytesIO();out.save(b,'PNG',optimize=True);u='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
h=open('index.html',encoding='utf-8').read()
h2,n=re.subn(r"/\*STPEG\*/.*?/\*STPEG_END\*/","/*STPEG*/const STPEG=new Image();STPEG.src='"+u+"';/*STPEG_END*/",h,flags=re.S)
assert n==1;open('index.html','w',encoding='utf-8').write(h2);print('storm_pegs.png',out.size,len(u)//1024,'KB')

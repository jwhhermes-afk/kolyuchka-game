# Заменить один кадр листа шаров BALLS (plain, heavy, fire, ghost по 64px) картинкой из Gemini на пурпурном фоне:
#   python3 tools/build_ball_frame.py 3 призрак.jpg
# Берёт только самое крупное пятно (искорки вокруг отбрасывает), пишет assets/board/balls.png и вшивает лист в index.html
import numpy as np, sys, base64, io, re
from PIL import Image
S=64;N=int(sys.argv[1])
im=np.asarray(Image.open(sys.argv[2]).convert('RGB')).astype(float)
d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2);a=np.clip((d-70)/90,0,1)
m=np.minimum(im[...,0],im[...,2]);sp=np.clip(m-im[...,1],0,None)*(1-a);im[...,0]-=sp;im[...,2]-=sp
# самое крупное связное пятно на уменьшенной маске
k=8;h,w=a.shape;small=a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k).max(axis=(1,3))>0.4
lab=np.zeros(small.shape,int);best=(0,0);cur=0
for y in range(small.shape[0]):
    for x in range(small.shape[1]):
        if small[y,x] and not lab[y,x]:
            cur+=1;st=[(y,x)];lab[y,x]=cur;n=0
            while st:
                cy,cx=st.pop();n+=1
                for yy,xx in((cy+1,cx),(cy-1,cx),(cy,cx+1),(cy,cx-1)):
                    if 0<=yy<small.shape[0] and 0<=xx<small.shape[1] and small[yy,xx] and not lab[yy,xx]:lab[yy,xx]=cur;st.append((yy,xx))
            if n>best[0]:best=(n,cur)
keep=np.kron(lab==best[1],np.ones((k,k),bool));mask=np.zeros(a.shape,bool);mask[:keep.shape[0],:keep.shape[1]]=keep
a=a*mask
r=Image.fromarray(np.dstack([np.clip(im,0,255).astype(np.uint8),(a*255).astype(np.uint8)]))
bb=r.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox();cell=r.crop(bb)
q=(S-4)/max(cell.size);cell=cell.resize((max(1,round(cell.width*q)),max(1,round(cell.height*q))),Image.LANCZOS)
h_=open('index.html',encoding='utf-8').read()
mm=re.search(r"const BALLS=new Image\(\);BALLS\.src='data:image/png;base64,([A-Za-z0-9+/=]+)'",h_)
sheet=Image.open(io.BytesIO(base64.b64decode(mm.group(1)))).convert('RGBA')
sheet.paste(Image.new('RGBA',(S,S),(0,0,0,0)),(N*S,0));sheet.paste(cell,(N*S+(S-cell.width)//2,(S-cell.height)//2),cell)
sheet.save('assets/board/balls.png',optimize=True)
b=io.BytesIO();sheet.save(b,'PNG',optimize=True)
h_=h_[:mm.start(1)]+base64.b64encode(b.getvalue()).decode()+h_[mm.end(1):]
open('index.html','w',encoding='utf-8').write(h_);print('frame',N,'ok',sheet.size)

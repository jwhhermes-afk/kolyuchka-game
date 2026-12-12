# Штыри и шары актов (Gemini, на пурпурном фоне):
#   python3 tools/build_act_items.py лист.jpg [N=картинка.jpg ...]
#   лист.jpg: 4 иконки в ряд (сталактит, бур, водоворот, жемчужина); "-" = взять готовый assets/board/act_items.png
#   N=картинка.jpg: заменить кадр N (0..3) отдельной картинкой с одной иконкой
# -> assets/board/act_items.png (4 кадра по 64px) и вшивает его в index.html между /*ACTIT*/ и /*ACTIT_END*/
import numpy as np, sys, base64, io, re
from PIL import Image
S=64
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2);a=np.clip((d-70)/90,0,1)
    m=np.minimum(im[...,0],im[...,2]);sp=np.clip(m-im[...,1],0,None)*(1-a);im[...,0]-=sp;im[...,2]-=sp
    return np.dstack([np.clip(im,0,255).astype(np.uint8),(a*255).astype(np.uint8)])
def fit(cell):
    bb=cell.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox();cell=cell.crop(bb)
    k=(S-4)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    f=Image.new('RGBA',(S,S),(0,0,0,0));f.paste(cell,((S-cell.width)//2,(S-cell.height)//2));return f
if sys.argv[1]=='-':out=Image.open('assets/board/act_items.png').convert('RGBA')
else:
    r=key(sys.argv[1]);H,W,_=r.shape;out=Image.new('RGBA',(S*4,S),(0,0,0,0))
    for i in range(4):out.paste(fit(Image.fromarray(r[:,int(i*W/4):int((i+1)*W/4)])),(i*S,0))
for a in sys.argv[2:]:
    n,f=a.split('=',1);fr=fit(Image.fromarray(key(f)));out.paste(Image.new('RGBA',(S,S),(0,0,0,0)),(int(n)*S,0));out.paste(fr,(int(n)*S,0))
out.save('assets/board/act_items.png',optimize=True)
b=io.BytesIO();out.save(b,'PNG',optimize=True);u='data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
h=open('index.html',encoding='utf-8').read()
h2,n=re.subn(r"/\*ACTIT\*/.*?/\*ACTIT_END\*/","/*ACTIT*/const ACTIT=new Image();ACTIT.src='"+u+"';/*ACTIT_END*/",h,flags=re.S)
assert n==1;open('index.html','w',encoding='utf-8').write(h2);print('act_items.png',out.size,len(u)//1024,'KB')

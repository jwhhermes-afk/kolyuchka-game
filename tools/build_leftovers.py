# Картинки, которые раньше рисовались кодом (Gemini, магентовый фон):
#   python3 -I tools/build_leftovers.py щупальце.jpg пузырь.jpg доска.jpg корона.jpg заряд.jpg
#   щупальце: 2 полосы друг под другом (спокойное, подсвеченное); пузырь: 3 кадра в ряд (целый, светится, лопнул);
#   доска: 4 значка в ряд (улучшить шар, реликвия, пусто, стойка); корона: один рисунок; заряд: 2 кадра (пустой, полный)
# -> assets/lft/*.png и вшивает всё в index.html между /*LFT*/ и /*LFT_END*/ (константа LFT: tent, bub, bon, crown, chg)
import sys, base64, io, re, os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from cut import keyed
def rgba(p,fix=True):
    c,a=keyed(p,fix,140,50);return Image.fromarray(np.dstack([c,(a*255).astype(np.uint8)]),'RGBA')
def bbox(im):return im.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox()
def cells(im,n,vertical=False):
    W,H=im.size
    return [im.crop((0,int(i*H/n),W,int((i+1)*H/n))) if vertical else im.crop((int(i*W/n),0,int((i+1)*W/n),H)) for i in range(n)]
def union(cs):
    bs=[bbox(c) for c in cs];return (min(b[0] for b in bs),min(b[1] for b in bs),max(b[2] for b in bs),max(b[3] for b in bs))
def sheet(im,n,S):
    cs=cells(im,n);u=union(cs);w,h=u[2]-u[0],u[3]-u[1];s=max(w,h)*1.04
    cx,cy=(u[0]+u[2])/2,(u[1]+u[3])/2;box=(round(cx-s/2),round(cy-s/2),round(cx+s/2),round(cy+s/2))
    out=Image.new('RGBA',(S*n,S))
    for i,c in enumerate(cs):out.paste(c.crop(box).resize((S,S),Image.LANCZOS),(i*S,0))
    return out,s
tp,bp,np_,cp,hp=sys.argv[1:6]
os.makedirs('assets/lft',exist_ok=True)
# щупальце: общая рамка, ширина 320
t=rgba(tp,False);rows=cells(t,2,True);u=union(rows);W=320;k=W/(u[2]-u[0]);h=round((u[3]-u[1])*k)
tent=Image.new('RGBA',(W,h*2))
for i,r in enumerate(rows):tent.paste(r.crop(u).resize((W,h),Image.LANCZOS),(0,i*h))
tent.save('assets/lft/tent.png',optimize=True);print('tent',tent.size)
bub,sb=sheet(rgba(bp),3,128);bub.save('assets/lft/bub.png',optimize=True)
# доля клетки, которую занимает целый пузырь
b0=bbox(cells(rgba(bp),3)[0]);print('bubble frac',(b0[2]-b0[0])/sb)
bon,_=sheet(rgba(np_),4,128);bon.save('assets/lft/bon.png',optimize=True)
c=rgba(cp,False);c=c.crop(bbox(c));k=256/max(c.size);crown=c.resize((round(c.width*k),round(c.height*k)),Image.LANCZOS);crown.save('assets/lft/crown.png',optimize=True);print('crown',crown.size)
chg,_=sheet(rgba(hp),2,96);chg.save('assets/lft/chg.png',optimize=True)
def uri(im):
    b=io.BytesIO();im.save(b,'PNG',optimize=True);return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
js="/*LFT*/const LFT={};for(const[k,u]of Object.entries({tent:'"+uri(tent)+"',bub:'"+uri(bub)+"',bon:'"+uri(bon)+"',crown:'"+uri(crown)+"',chg:'"+uri(chg)+"'})){const i=new Image();i.src=u;LFT[k]=i}const lftOk=k=>LFT[k]&&LFT[k].complete&&LFT[k].naturalWidth>0;/*LFT_END*/"
h=open('index.html',encoding='utf-8').read()
if '/*LFT*/' in h:h,n=re.subn(r"/\*LFT\*/.*?/\*LFT_END\*/",lambda m:js,h,flags=re.S);assert n==1
else:
    i=h.index('/*ACTIT_END*/')+len('/*ACTIT_END*/');h=h[:i]+'\n'+js+h[i:]
open('index.html','w',encoding='utf-8').write(h);print('ok',len(js)//1024,'KB')

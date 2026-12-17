# Грозовой ёж: python3 -I tools/build_hero_storm.py папка_с_листами
# листы: idle(8) hurt(4) attack(5) win(4) lose(5) scratch(6) yawn(6) walk(6) .jpg -> assets/hero_storm/*.png (кадр 300x260, земля 237, центр 130)
import numpy as np, sys, os
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cut import keyed,runs
W,H,GY,CX,TH=300,260,237,130,199
SH=[('idle',8),('hurt',4),('attack',5),('win',4),('lose',5),('scratch',6),('yawn',6),('walk',6)]
ONLY=sys.argv[2].split(',') if len(sys.argv)>2 else None
SH=[q for q in SH if not ONLY or q[0] in ONLY]
D=sys.argv[1];OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','hero_storm');os.makedirs(OUT,exist_ok=True)
for name,N in SH:
    c,a=keyed(os.path.join(D,name+'.jpg'),True);rgba=np.dstack([c,(a*255).astype(np.uint8)]);Hs,Ws=a.shape;cw=Ws/N
    rs,_=runs(a,N)
    if rs is None:
        colsum=(a>0.5).sum(0);bd=[0]
        for i in range(1,N):
            c0=int(i*cw);lo,hi=int(c0-0.22*cw),int(c0+0.22*cw);bd.append(lo+int(np.argmin(colsum[lo:hi])))
        bd.append(Ws);rs=[(bd[i]+1,bd[i+1]-1) for i in range(N)];print('!! valley split',name,bd)
    bbs=[]
    for (x0,x1) in rs:
        m=a[:,x0:x1+1]>0.7
        rows=np.where(m.sum(1)>=4)[0]
        bot=rows.max();band=m[max(0,bot-40):bot+1];fx=x0+(band.sum(0)*np.arange(band.shape[1])).sum()/max(1,band.sum())
        bbs.append((rows.min(),bot,fx,x0,x1))
    bb=np.array(bbs)
    hgt=bb[0,1]-bb[0,0] if name=='lose' else np.median(bb[:,1]-bb[:,0])
    sc=TH/hgt
    strip=Image.new('RGBA',(W*N,H),(0,0,0,0))
    for i,(x0,x1) in enumerate(rs):
        if name=='lose': ground=bb[i,1]
        elif name=='win': ground=bb[0,1]
        else: ground=np.median(bb[:,1])
        sx0=bb[i,2]-CX/sc;sy0=ground-GY/sc
        xa=max(0,x0-6);xb=min(Ws,x1+7)
        cx0=int(np.floor(sx0));cy0=int(np.floor(sy0));cx1=int(np.ceil(sx0+W/sc));cy1=int(np.ceil(sy0+H/sc))
        big=Image.new('RGBA',(cx1-cx0,cy1-cy0),(0,0,0,0))
        big.paste(Image.fromarray(rgba).crop((xa,0,xb,Hs)),(xa-cx0,-cy0))
        im=big.resize((round((cx1-cx0)*sc),round((cy1-cy0)*sc)),Image.LANCZOS)
        cell=Image.new('RGBA',(W,H),(0,0,0,0));cell.paste(im,(round((cx0-sx0)*sc),round((cy0-sy0)*sc)));strip.paste(cell,(i*W,0))
    A=np.asarray(strip)[...,3]
    for i in range(N):
        ys,xs=np.where(A[:,i*W:(i+1)*W]>128);print(name,i,'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    p=os.path.join(OUT,name+'.png');strip.quantize(colors=128,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(p,optimize=True)
    print(name,round(sc,3),os.path.getsize(p))

# Доп. анимации героя из листов Gemini: python3 tools/build_hero2.py idle8.jpg scratch.jpg yawn.jpg walk.jpg
# -> assets/hero/idle2.png (8 кадров), scratch.png, yawn.png, walk.png (по 6), кадр 300x260, земля на строке 237, центр ~130
import numpy as np, sys, os
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from cut import keyed
W,H,GY,CX,TH=300,260,237,130,199
SH=[('idle2',8),('scratch',6),('yawn',6),('walk',6)]
for (name,N),f in zip(SH,sys.argv[1:5]):
    c,a=keyed(f,True);rgba=np.dstack([c,(a*255).astype(np.uint8)]);Hs,Ws=a.shape;cw=Ws/N
    bbs=[]
    for i in range(N):
        x0,x1=int(i*cw),int((i+1)*cw);m=a[:,x0:x1]>0.7
        rows=np.where(m.sum(1)>=6)[0];cols=np.where(m.sum(0)>=6)[0]
        bbs.append((rows.min(),rows.max(),x0+cols.min(),x0+cols.max()))
    bb=np.array(bbs);hgt=np.median(bb[:,1]-bb[:,0]);sc=TH/hgt
    ground=np.median(bb[:,1]);dx=np.mean((bb[:,2]+bb[:,3])/2-np.arange(N)*cw)
    strip=Image.new('RGBA',(W*N,H),(0,0,0,0))
    for i in range(N):
        anc=i*cw+dx;sx0=anc-CX/sc;sy0=ground-GY/sc
        xa=max(0,int(i*cw-14));xb=min(Ws,int((i+1)*cw+14))
        cx0=int(np.floor(sx0));cy0=int(np.floor(sy0));cx1=int(np.ceil(sx0+W/sc));cy1=int(np.ceil(sy0+H/sc))
        big=Image.new('RGBA',(cx1-cx0,cy1-cy0),(0,0,0,0))
        big.paste(Image.fromarray(rgba).crop((xa,0,xb,Hs)),(xa-cx0,-cy0))
        im=big.resize((round((cx1-cx0)*sc),round((cy1-cy0)*sc)),Image.LANCZOS)
        cell=Image.new('RGBA',(W,H),(0,0,0,0));cell.paste(im,(round((cx0-sx0)*sc),round((cy0-sy0)*sc)));strip.paste(cell,(i*W,0))
    A=np.asarray(strip)[...,3]
    for i in range(N):
        ys,xs=np.where(A[:,i*W:(i+1)*W]>128);print(name,i,'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    strip.quantize(colors=128,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/hero/%s.png'%name,optimize=True)
    print(name,sc,os.path.getsize('assets/hero/%s.png'%name))

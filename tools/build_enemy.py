# Нарезка листов врага: python3 tools/build_enemy.py имя idle.jpg hurt.jpg attack.jpg lose.jpg [ratio_idle ratio_hurt ratio_attack ratio_lose]
# ratio: во сколько раз враг на листе крупнее, чем на листе дыхания (подбирается по ширине шляпы/головы)
import numpy as np, sys, os
from PIL import Image
sys.path.insert(0,os.path.dirname(__file__))
from cut import keyed, runs
name=sys.argv[1]; files=sys.argv[2:6]
RATIO=[float(x) for x in sys.argv[6:10]] if len(sys.argv)>6 else [1,1,1,1]
KEYS=['idle','hurt','attack','lose'];NS=[4,4,5,5]
W,H,AX,GY=300,260,150,236
TARGET_H=float(os.environ.get('TH','210'))  # высота врага в кадре дыхания
OUT='assets/foe_%s/'%name;os.makedirs(OUT,exist_ok=True)
def robust_bottom(m):
    rows=np.where(m.sum(1)>=25)[0];return rows[-1]
def feet_x(m,rb):
    band=m[rb-70:rb+1];return band.sum(0).dot(np.arange(band.shape[1]))/band.sum()
base=None
for k,f,N,rt in zip(KEYS,files,NS,RATIO):
    c,a=keyed(f,False);rs,g=runs(a,N);assert rs,(k,'не нашёл кадры')
    rgba=np.dstack([c,(a*255).astype(np.uint8)]);Wsrc=a.shape[1];cw=Wsrc/N
    if base is None:
        m=a[:,rs[0][0]:rs[0][1]+1]>0.5;ys=np.where(m.any(1))[0];base=TARGET_H/(ys.max()-ys.min())
    sc=base*rt;frames=[];ground=fx0=None
    for i,(x0,x1) in enumerate(rs):
        xa=max(0,x0-12);xb=min(Wsrc,x1+13);m=a[:,xa:xb]>0.5;rb=robust_bottom(m)
        if i==0:ground=rb;fx0=xa+feet_x(m,rb)
        ax=xa+feet_x(m,rb) if k=='idle' else fx0+i*cw
        sx0=ax-AX/sc;sy0=ground-GY/sc
        cx0=int(np.floor(sx0));cy0=int(np.floor(sy0));cx1=int(np.ceil(sx0+W/sc));cy1=int(np.ceil(sy0+H/sc))
        big=Image.new('RGBA',(cx1-cx0,cy1-cy0),(0,0,0,0))
        big.paste(Image.fromarray(rgba).crop((xa,0,xb,rgba.shape[0])),(xa-cx0,-cy0))
        im=big.resize((round((cx1-cx0)*sc),round((cy1-cy0)*sc)),Image.LANCZOS)
        cell=Image.new('RGBA',(W,H),(0,0,0,0));cell.paste(im,(round((cx0-sx0)*sc),round((cy0-sy0)*sc)));frames.append(cell)
    strip=Image.new('RGBA',(W*N,H),(0,0,0,0))
    for i,fr in enumerate(frames):strip.paste(fr,(i*W,0))
    A=np.asarray(strip)[...,3]
    for i in range(N):
        ys,xs=np.where(A[:,i*W:(i+1)*W]>20);print(k,i,'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    strip.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(OUT+k+'.png',optimize=True)
    print(k,os.path.getsize(OUT+k+'.png'))
cs=Image.new('RGBA',(W*5,H*4),(40,40,80,255))
for r,k in enumerate(KEYS):cs.alpha_composite(Image.open(OUT+k+'.png').convert('RGBA'),(0,r*H))
cs.convert('RGB').save('/tmp/contact_%s.png'%name)

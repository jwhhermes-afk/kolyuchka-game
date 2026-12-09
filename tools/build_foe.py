import numpy as np, json, sys
from PIL import Image
from cut import *
import os
OUT='/tmp/out_foe/';os.makedirs(OUT,exist_ok=True)
SHEETS={'idle':('e8304fed-6bd3-4ddb-ab58-fe8a7683c3ff',4),'hurt':('3e7c0daf-5c29-42b9-8d2d-1c5fa5be33c4',4),'attack':('7555d6dd-1709-4e5d-9ce1-450e9059e00d',5),'lose':('43d5e8a7-1048-4571-aecb-1d5a3a2a581c',5)}
W,H,AX,GY=300,260,150,236
BASE=200/878
RATIO={'idle':1.0,'hurt':1.0,'attack':1.24,'lose':1.23}
def robust_bottom(m):
    cnt=m.sum(1); rows=[y for y in np.where(cnt>=25)[0]]
    return rows[-1]
def feet_x(m,rb):
    band=m[rb-70:rb+1]; xs=np.where(band.any(0))[0]
    return band.sum(0).dot(np.arange(band.shape[1]))/band.sum()
meta={}
for k,(f,N) in SHEETS.items():
    c,a=keyed(U+f+'/'+f+'.jpg',False); rs,g=runs(a,N)
    Wsrc=a.shape[1]; cw=Wsrc/N
    sc=BASE*RATIO[k]
    rgba=np.dstack([c,(a*255).astype(np.uint8)])
    frames=[]; ground=None; fx0=None
    for i,(x0,x1) in enumerate(rs):
        pad=12; xa=max(0,x0-pad); xb=min(Wsrc,x1+pad+1)
        m=a[:,xa:xb]>0.5
        rb=robust_bottom(m)
        if i==0:
            ground=rb; fx0=xa+feet_x(m,rb)
        if k=='idle': ax_src=xa+feet_x(m,rb)
        else: ax_src=fx0+(i*cw)
        # window in source coordinates mapping out (0..W,0..H) -> src
        sx0=ax_src-AX/sc; sy0=ground-GY/sc
        win=Image.fromarray(rgba).transform((W,H),Image.AFFINE,(1/sc,0,sx0,0,1/sc,sy0),resample=Image.BICUBIC) if False else None
        # manual crop+resize for quality
        cx0=int(np.floor(sx0)); cy0=int(np.floor(sy0)); cx1=int(np.ceil(sx0+W/sc)); cy1=int(np.ceil(sy0+H/sc))
        big=Image.new('RGBA',(cx1-cx0,cy1-cy0),(0,0,0,0))
        src=Image.fromarray(rgba)
        # restrict to this frame's x-range so neighbours don't bleed
        fr=src.crop((xa,0,xb,rgba.shape[0]))
        big.paste(fr,(xa-cx0,-cy0))
        outw=round((cx1-cx0)*sc); outh=round((cy1-cy0)*sc)
        im=big.resize((outw,outh),Image.LANCZOS)
        ox=round((cx0-sx0)*sc); oy=round((cy0-sy0)*sc)
        cell=Image.new('RGBA',(W,H),(0,0,0,0)); cell.paste(im,(ox,oy))
        frames.append(cell)
    strip=Image.new('RGBA',(W*N,H),(0,0,0,0))
    for i,fr in enumerate(frames): strip.paste(fr,(i*W,0))
    A=np.asarray(strip)[...,3]
    for i in range(N):
        al=A[:,i*W:(i+1)*W]; ys,xs=np.where(al>20)
        print(k,i,'out bbox x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    strip.save(OUT+'%s_full.png'%k)
    q=strip.quantize(colors=72,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE)
    q.save(OUT+'%s.png'%k,optimize=True)
    import os; print(k,os.path.getsize(OUT+'%s.png'%k))
meta=dict(W=W,H=H,AX=AX,GY=GY,N={k:v[1] for k,v in SHEETS.items()})
json.dump(meta,open(OUT+'meta.json','w'))
# contact sheet on dark background
rows=[Image.open(OUT+'%s.png'%k).convert('RGBA') for k in SHEETS]
cs=Image.new('RGBA',(W*5,H*5),(40,40,80,255))
for r,im in enumerate(rows):
    cs.alpha_composite(im,(0,r*H))
    # ground line
cs=cs.convert('RGB'); cs.save(OUT+'contact.png')

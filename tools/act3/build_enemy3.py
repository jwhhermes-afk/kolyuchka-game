# Нарезка листов врага, когда кадры на листе касаются друг друга (посохи, пыль).
# python3 tools/build_enemy2.py имя idle.jpg hurt.jpg attack.jpg lose.jpg
# Каждый кадр ставится ногами в одну точку; масштаб листа подгоняется по кадру в обычной стойке.
import numpy as np, sys, os
from PIL import Image
from scipy import ndimage
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cut import keyed
name=sys.argv[1]; files=sys.argv[2:6]
KEYS=['idle','hurt','attack','lose'];NS=[4,4,5,5]
REF={'idle':0,'hurt':-1,'attack':-1,'lose':0}   # кадр в обычной стойке
W,H,AX,GY=300,260,150,236
TIGHT=os.environ.get('TIGHT','').split(',')  # листы с розовым свечением Gemini: TIGHT=attack,lose
TT,TW=float(os.environ.get('TT','60')),float(os.environ.get('TW','30'))
TARGET_H=float(os.environ.get('TH','200'))
OUT=os.environ.get('OUT','assets/foe_%s/'%name);os.makedirs(OUT,exist_ok=True)
def split(a,N):
    m=a>0.5; lab,n=ndimage.label(m,structure=np.ones((3,3)))
    xs=np.where(m.any(0))[0]; x0,x1=xs[0],xs[-1]; cw=(x1-x0)/N
    col=m.sum(0); bounds=[x0]
    for i in range(1,N):
        c=int(x0+i*cw); r=int(cw*0.25); w=col[c-r:c+r]; bounds.append(c-r+int(np.argmin(w)))
    bounds.append(x1+1)
    frames=[np.zeros_like(m) for _ in range(N)]
    objs=ndimage.find_objects(lab)
    for li,sl in enumerate(objs,1):
        cm=lab[sl]==li; ys,xx=np.where(cm); xx=xx+sl[1].start; ys=ys+sl[0].start
        width=xx.max()-xx.min()
        if width>cw*1.3:  # склеились два тела: режем по границам
            for i in range(N):
                k=(xx>=bounds[i])&(xx<bounds[i+1]); frames[i][ys[k],xx[k]]=True
        else:
            i=int(np.searchsorted(bounds,xx.mean(),side='right')-1); i=min(max(i,0),N-1)
            frames[i][ys,xx]=True
    return frames
def bottom(m):
    r=np.where(m.sum(1)>=25)[0]; return r[-1]
def feet_x(m,rb):
    band=m[rb-70:rb+1]; return band.sum(0).dot(np.arange(band.shape[1]))/band.sum()
base=None; sheets={}
for k,f,N in zip(KEYS,files,NS):
    c,a=keyed(f,False,*((TT,TW) if k in TIGHT else (140,50))); fr=split(a,N); sheets[k]=(c,a,fr)
    ref=fr[REF[k]]; ys=np.where(ref.any(1))[0]; h=ys.max()-ys.min()
    if base is None: base=TARGET_H/h; href=h
    sheets[k]=(c,a,fr,href/h)
    print(k,'ratio',round(href/h,3))
for k,N in zip(KEYS,NS):
    c,a,fr,rt=sheets[k]; sc=base*rt; cells=[]
    for i,m in enumerate(fr):
        rgba=np.dstack([c,(a*255*m).astype(np.uint8)])
        rb=bottom(m); ax=feet_x(m,rb)
        if k in os.environ.get("XC","").split(","): xs_=np.where(m.any(0))[0]; ax=(xs_[0]+xs_[-1])/2
        sx0=ax-AX/sc; sy0=rb-GY/sc
        cx0=int(np.floor(sx0));cy0=int(np.floor(sy0));cx1=int(np.ceil(sx0+W/sc));cy1=int(np.ceil(sy0+H/sc))
        big=Image.new('RGBA',(cx1-cx0,cy1-cy0),(0,0,0,0)); big.paste(Image.fromarray(rgba),(-cx0,-cy0))
        im=big.resize((round((cx1-cx0)*sc),round((cy1-cy0)*sc)),Image.LANCZOS)
        cell=Image.new('RGBA',(W,H),(0,0,0,0));cell.paste(im,(round((cx0-sx0)*sc),round((cy0-sy0)*sc)));cells.append(cell)
    strip=Image.new('RGBA',(W*N,H),(0,0,0,0))
    for i,ce in enumerate(cells): strip.paste(ce,(i*W,0))
    A=np.asarray(strip)[...,3]
    for i in range(N):
        ys,xs=np.where(A[:,i*W:(i+1)*W]>20);print(k,i,'x',xs.min(),xs.max(),'y',ys.min(),ys.max())
    strip.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(OUT+k+'.png',optimize=True)
    print(k,os.path.getsize(OUT+k+'.png'))
cs=Image.new('RGBA',(W*5,H*4),(40,40,80,255))
for r,k in enumerate(KEYS):cs.alpha_composite(Image.open(OUT+k+'.png').convert('RGBA'),(0,r*H))
cs.convert('RGB').save(os.environ.get('CONTACT','/tmp/contact_%s.png'%name))

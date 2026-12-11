# Делает из листов Самоцветного голема версию «кристаллы лопнули»:
# кристаллы сбиты до пеньков (потускнели), сердце стало тёплым (красно-оранжевым).
# python3 tools/golem_broken.py   (читает assets/foe_golem, пишет assets/foe_golem_b)
import numpy as np, os, colorsys
from PIL import Image
from scipy import ndimage as ndi
W,H=300,260
SRC='assets/foe_golem/';OUT='assets/foe_golem_b/';os.makedirs(OUT,exist_ok=True)
def hsv(a):
    r,g,b=[a[...,i]/255. for i in range(3)]
    mx=np.maximum(np.maximum(r,g),b);mn=np.minimum(np.minimum(r,g),b);d=mx-mn
    s=np.where(mx>0,d/np.maximum(mx,1e-6),0)
    h=np.zeros_like(mx)
    m=d>1e-6
    rc=np.where(m&(mx==r),((g-b)/np.maximum(d,1e-6))%6,0)
    gc=np.where(m&(mx==g)&(mx!=r),(b-r)/np.maximum(d,1e-6)+2,0)
    bc=np.where(m&(mx==b)&(mx!=r)&(mx!=g),(r-g)/np.maximum(d,1e-6)+4,0)
    h=(rc+gc+bc)*60
    return h,s,mx
def proc(cell):
    a=np.asarray(cell).astype(np.float32).copy()
    al=a[...,3]>128
    h,s,v=hsv(a[...,:3])
    sat=al&(s>0.27)&(v>0.30)
    op=ndi.binary_opening(sat,structure=np.ones((3,3)))
    lab,n=ndi.label(ndi.binary_dilation(op,iterations=1)&sat,structure=np.ones((3,3)))
    ys,xs=np.where(al)
    if len(ys)==0: return Image.fromarray(a.astype(np.uint8))
    top,bot=ys.min(),ys.max();cx=(xs.min()+xs.max())/2;fh=bot-top;fw=xs.max()-xs.min()
    heart=np.zeros_like(sat)
    best=None
    for i in range(1,n+1):
        m=lab==i;yy,xx=np.where(m)
        if len(yy)<25:continue
        bh,bw=yy.max()-yy.min()+1,xx.max()-xx.min()+1
        ccy=(yy.mean()-top)/fh;ccx=abs(xx.mean()-cx)/max(fw,1)
        cyan=(h[m].mean()>150)&(h[m].mean()<205)
        compact=0.55<bh/bw<1.8 and len(yy)/(bh*bw)>0.45
        score=v[m].mean()-abs(ccx)*0.5
        if cyan and compact and 0.2<ccy<0.7 and ccx<0.25 and 60<=len(yy)<=1200:
            if best is None or score>best[0]:best=(score,i)
    if best: heart=lab==best[1]
    cr=sat&~ndi.binary_dilation(heart,iterations=2)   # кристаллы (и золотые трещинки/глаза: их трогаем ниже)
    # трещинки и глаза тонкие или мелкие: оставляем только крупные куски
    big=np.zeros_like(cr)
    for i in range(1,n+1):
        m=(lab==i)&cr
        if m.sum()>=20: big|=ndi.binary_dilation(m,iterations=1)&al&~heart
    eyes=al&(h>30)&(h<60)&(s>0.45)&(v>0.6)&(np.arange(H)[:,None]<top+fh*0.24)
    el,en=ndi.label(eyes,structure=np.ones((3,3)))
    for i in range(1,en+1):
        m=el==i
        if m.sum()<40: big&=~ndi.binary_dilation(m,iterations=1)
    stone=al&~big
    dist=ndi.distance_transform_edt(~stone)       # расстояние от камня
    stub=big&(dist<=3.2)
    gone=big&~stub
    # цвет камня вокруг: сглаженное среднее по камню
    kw=stone.astype(np.float32)
    def blur(c):return ndi.gaussian_filter(a[...,c]*kw,6)/np.maximum(ndi.gaussian_filter(kw,6),1e-3)
    sc=np.stack([blur(0),blur(1),blur(2)],-1)
    closed=ndi.binary_closing(stone,structure=np.ones((3,3)),iterations=9)|stone
    fill=gone&closed
    out=a.copy()
    out[fill,:3]=sc[fill]*0.92
    out[gone&~closed,3]=0
    # пеньки: тусклые, тёмные
    g=np.array([88,82,96],np.float32)
    out[stub,:3]=out[stub,:3]*0.32+g*0.68
    out[stub,:3]*=0.8
    # сердце: холодный голубой -> тёплый оранжево-красный
    if heart.any():
        hr=out[heart,:3]
        lum=hr.mean(1,keepdims=True)
        out[heart,:3]=np.clip(np.concatenate([lum*1.35+25,lum*0.62,lum*0.28],1),0,255)
    # убираем одиночные «снежинки» прозрачности и ставим альфу 0/255
    # убираем тонкие хвостики и одинокие крупинки на месте сбитых кристаллов
    opened=ndi.binary_opening(out[...,3]>128,structure=np.ones((3,3)))
    out[big&~opened,3]=0
    al2=out[...,3]>128
    cl,cn=ndi.label(al2,structure=np.ones((3,3)))
    for i in range(1,cn+1):
        if (cl==i).sum()<80: out[cl==i,3]=0
    return Image.fromarray(out.astype(np.uint8)),heart.any()
for k,N in [('idle',4),('hurt',4),('attack',5),('lose',5)]:
    im=Image.open(SRC+k+'.png').convert('RGBA')
    strip=Image.new('RGBA',im.size,(0,0,0,0));hs=[]
    for i in range(N):
        r,hh=proc(im.crop((i*W,0,(i+1)*W,H)));strip.paste(r,(i*W,0));hs.append(int(hh))
    strip.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(OUT+k+'.png',optimize=True)
    print(k,'сердце найдено:',hs,os.path.getsize(OUT+k+'.png'))
cs=Image.new('RGBA',(W*5,H*4),(40,40,80,255))
for r,k in enumerate(['idle','hurt','attack','lose']):cs.alpha_composite(Image.open(OUT+k+'.png').convert('RGBA'),(0,r*H))
cs.convert('RGB').save('/tmp/contact_golem_b.png')

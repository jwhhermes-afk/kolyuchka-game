# Перекраска только «своего» цвета тела: python3 tools/recolor_sel.py src dst сдвиг центр_оттенка ширина
# Сдвигаются пиксели с оттенком в пределах ±ширина от центра (мягкий край 10°); глаза, лужа и контур остаются.
import numpy as np, sys, os
from PIL import Image
src,dst,dh,hc,hw=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),float(sys.argv[5])
os.makedirs(dst,exist_ok=True)
def rgb2hsv(a):
    r,g,b=a[...,0],a[...,1],a[...,2];mx=a.max(-1);mn=a.min(-1);d=mx-mn
    h=np.zeros_like(mx);m=d>1e-6
    rc=m&(mx==r);gc=m&(mx==g)&~rc;bc=m&~rc&~gc
    h[rc]=((g-b)[rc]/d[rc])%6;h[gc]=(b-r)[gc]/d[gc]+2;h[bc]=(r-g)[bc]/d[bc]+4
    s=np.where(mx>0,d/np.maximum(mx,1e-6),0);return h/6,s,mx
def hsv2rgb(h,s,v):
    i=np.floor(h*6)%6;f=h*6-np.floor(h*6);p=v*(1-s);q=v*(1-f*s);t=v*(1-(1-f)*s)
    out=np.zeros(h.shape+(3,))
    for k,(r,g,b) in enumerate([(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]):
        m=i==k;out[m,0]=r[m];out[m,1]=g[m];out[m,2]=b[m]
    return out
for k in ['idle','hurt','attack','lose']:
    a=np.asarray(Image.open(os.path.join(src,k+'.png')).convert('RGBA')).astype(float)/255
    h,s,v=rgb2hsv(a[...,:3])
    dist=np.abs(((h*360-hc)+180)%360-180)
    w=np.clip((hw+10-dist)/10,0,1)*np.clip((s-0.15)/0.15,0,1)*(v>0.1)
    a[...,:3]=hsv2rgb((h+dh/360*w)%1.0,s,v)
    Image.fromarray((a*255+0.5).astype(np.uint8),'RGBA').quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(os.path.join(dst,k+'.png'),optimize=True)
print('ok',dst)

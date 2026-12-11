# Перекраска листов врага акта 2, мягче и сильнее, чем recolor.py: серые шкуры тоже получают цвет.
# python3 tools/recolor2.py исходная_папка новая_папка сдвиг_оттенка_градусы цвет_для_серого_градусы насыщенность_серого [затемнение]
# Цветные пиксели (насыщенность > 0.3) сдвигаются по оттенку, серые красятся в «цвет для серого»; белое и очень тёмное (глаза, контур) остаётся.
import numpy as np, sys, os
from PIL import Image
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
src,dst=sys.argv[1],sys.argv[2];dh=float(sys.argv[3]);th=float(sys.argv[4])/360;gs=float(sys.argv[5]);dk=float(sys.argv[6]) if len(sys.argv)>6 else 1.0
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
def sm(x,a,b):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
for k in ['idle','hurt','attack','lose']:
    im=Image.open(os.path.join(src,k+'.png')).convert('RGBA');a=np.asarray(im).astype(float)/255
    h,s,v=rgb2hsv(a[...,:3])
    col=sm(s,0.2,0.4)*(0 if os.environ.get("FORCE") else 1)
    body=sm(v,0.12,0.3)*(1-sm(v,float(os.environ.get("HI","0.88")),float(os.environ.get("HI","0.88"))+0.09)) # тело: не контур и не белые блики
    h1=(h+dh/360*col)%1.0                  # цветные части: сдвиг оттенка
    wg=(1-col)*body                        # серые части: красим
    hh=np.where(wg>0.5,th,h1)
    s2=np.where(wg>0.5,np.maximum(s,gs*(0.6+0.4*sm(v,0.2,0.6))),s)
    s2=np.clip(s2,0,1)
    # мягкий переход между серым и цветным
    s2=s*(1-wg)+s2*wg
    hh=np.where((wg>0)&(wg<=0.5),h1,hh)
    v2=np.clip(v*dk,0,1)
    a[...,:3]=hsv2rgb(hh,s2,v2)
    out=Image.fromarray((a*255+0.5).astype(np.uint8),'RGBA')
    out.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(os.path.join(dst,k+'.png'),optimize=True)
print('ok',dst)

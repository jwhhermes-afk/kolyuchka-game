# Нарезка листа портала из Gemini (6 кадров в строку на магенте) в полосы 6x64:
# assets/portal/in.png (бирюзовый вход) и out.png (оранжевый выход, перекраска кодом).
# Запуск: python3 -I tools/build_portal.py лист.jpg
import sys, colorsys
from PIL import Image
import numpy as np
src = Image.open(sys.argv[1]).convert('RGB'); a = np.array(src).astype(int)
mag = (a[...,0]>200)&(a[...,2]>200)&(a[...,1]<90)
cols = np.where((~mag).sum(0)>3)[0]
# группы столбцов = кадры
groups=[]; s=cols[0]; p=cols[0]
for c in cols[1:]:
    if c-p>20: groups.append((s,p)); s=c
    p=c
groups.append((s,p)); assert len(groups)==6, groups
rows = np.where((~mag).sum(1)>3)[0]; y0,y1 = rows[0], rows[-1]
side = max(max(b-a_ for a_,b in groups), y1-y0)+1
frames=[]
for (x0,x1) in groups:
    cx=(x0+x1)//2; cy=(y0+y1)//2
    box=(cx-side//2-4, cy-side//2-4, cx+side//2+4, cy+side//2+4)
    im=src.crop(box); m=Image.fromarray(((~mag)*255).astype('uint8')).crop(box)
    arr=np.array(im).astype(float); al=np.array(m).astype(float)/255
    # убрать магентовую кайму на краях
    d=np.clip((arr[...,0]+arr[...,2])/2-arr[...,1],0,255)
    edge=(al>0)&(d>90)
    al[edge]=np.clip(1-(d[edge]-90)/100,0,1)
    arr[...,0]=np.where(edge,np.minimum(arr[...,0],arr[...,1]+40),arr[...,0])
    arr[...,2]=np.where(edge,np.minimum(arr[...,2],arr[...,1]+40),arr[...,2])
    o=np.dstack([arr,al*255]).astype('uint8')
    frames.append(Image.fromarray(o,'RGBA').resize((64,64),Image.LANCZOS))
def strip(fs):
    s=Image.new('RGBA',(64*len(fs),64))
    for i,f in enumerate(fs): s.paste(f,(i*64,0))
    return s
def tint(f):
    a=np.array(f).astype(float)/255; out=a.copy()
    for y in range(64):
        for x in range(64):
            r,g,b,al=a[y,x]
            h,s,v=colorsys.rgb_to_hsv(r,g,b); hd=h*360
            if s>0.2 and 150<=hd<=310:
                hn=(40-(hd-190)*0.2)/360; s=min(1,s*1.05); v=min(1,v*1.12)
                out[y,x,:3]=colorsys.hsv_to_rgb(hn%1,s,v)
    return Image.fromarray((out*255).astype('uint8'),'RGBA')
strip(frames).save('assets/portal/in.png'); strip([tint(f) for f in frames]).save('assets/portal/out.png')

# Лист призрака из Gemini (6 кадров в строку, магента) -> assets/board/ghost.png (6x128x128).
# Запуск: python3 -I tools/build_ghost.py лист.jpg
# Ядро (голова) каждого кадра ставится в центр клетки x=90,y=64; хвост тянется влево.
import sys, numpy as np
from PIL import Image
from scipy import ndimage as ndi
im=Image.open(sys.argv[1]).convert('RGB'); a=np.array(im).astype(int)
r,g,b=a[...,0],a[...,1],a[...,2]
bg=(r>170)&(b>170)&(g<130)&(r-g>90)&(b-g>90)
m=~bg
m=ndi.binary_opening(m,iterations=1)|False
H,W=m.shape; fw=W/6
# мягкий альфа-край: пиксели рядом с магентой — убрать розовую кайму
ed=ndi.binary_dilation(bg,iterations=2)
rgba=np.dstack([a,np.where(bg,0,255)]).astype(np.uint8)
# убрать розовый налёт на краю
pk=(r-g>40)&(b-g>40)&ed
rgba[pk,3]=0
S=None
frames=[]
for i in range(6):
    x0,x1=int(i*fw),int((i+1)*fw)
    sub=rgba[:,x0:x1]; mk=sub[...,3]>0
    lab,n=ndi.label(mk); sz=ndi.sum(mk,lab,range(1,n+1))
    keep=np.isin(lab,[j+1 for j,s in enumerate(sz) if s>200])  # без искр-точек
    core=ndi.binary_opening(keep,structure=np.ones((3,3)),iterations=40)
    ys,xs=np.nonzero(core); cx,cy=xs.mean(),ys.mean(); rad=np.sqrt(core.sum()/np.pi)
    sub=sub.copy(); sub[~ndi.binary_dilation(mk,iterations=0),3]=0
    frames.append((sub,cx,cy,rad))
rad=np.mean([f[3] for f in frames]); print('rad',rad)
# масштаб: радиус головы -> ~34 px из 128 (хвост 70 px влево)
k=30/rad
out=Image.new('RGBA',(768,128),(0,0,0,0))
for i,(sub,cx,cy,_) in enumerate(frames):
    im2=Image.fromarray(sub); im2=im2.resize((round(im2.width*k),round(im2.height*k)),Image.NEAREST)
    cell=Image.new('RGBA',(128,128),(0,0,0,0))
    cell.paste(im2,(round(90-cx*k),round(64-cy*k)),im2)
    out.paste(cell,(i*128,0))
out.save('assets/board/ghost.png'); print(out.size)

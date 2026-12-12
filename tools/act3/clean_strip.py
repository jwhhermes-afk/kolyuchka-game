# убирает розовый отсвет фона на тёмных краях и мелкие точки вдали от тела
import sys, numpy as np
from PIL import Image
from scipy import ndimage
W=300
p=sys.argv[1]; a=np.array(Image.open(p).convert('RGBA')).astype(np.float32)
rgb=a[...,:3]/255; mx=rgb.max(-1); mn=rgb.min(-1); d=mx-mn+1e-6
r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
h=np.where(mx==r,((g-b)/d)%6,np.where(mx==g,(b-r)/d+2,(r-g)/d+4))*60
s=d/np.maximum(mx,1e-6)
mag=(h>275)&(h<345)&(s>0.12)&(a[...,3]>0)
gray=rgb.mean(-1,keepdims=True)
rgb=np.where(mag[...,None],gray*np.array([0.97,0.97,1.03]),rgb)
a[...,:3]=np.clip(rgb*255,0,255)
import os
n=0 if os.environ.get("NOSPECK") else a.shape[1]//W; removed=0
for i in range(n):
    m=a[:,i*W:(i+1)*W,3]>20; lab,k=ndimage.label(m,structure=np.ones((3,3)))
    if k<2: continue
    sz=ndimage.sum(m,lab,range(1,k+1)); big=np.isin(lab,1+np.where(sz>=150)[0])
    near=ndimage.binary_dilation(big,iterations=8)
    for j in range(1,k+1):
        if sz[j-1]<150 and not (near&(lab==j)).any():
            cell=a[:,i*W:(i+1)*W]; cell[(lab==j)]=0; removed+=int(sz[j-1])
    # почти прозрачная пыль
    cell=a[:,i*W:(i+1)*W]; faint=(cell[...,3]>0)&(cell[...,3]<=20)&~ndimage.binary_dilation(big,iterations=3); cell[faint]=0
print(p,'magenta px',int(mag.sum()),'specks px',removed)
Image.fromarray(a.astype(np.uint8)).quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(p,optimize=True)

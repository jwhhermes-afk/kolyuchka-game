# масштабирует кадры полосы к заданным высотам (вокруг точки AX,GY)
import numpy as np, sys
from PIL import Image
W,H,AX,GY=300,260,150,236
p=sys.argv[1]; t=[float(v) for v in sys.argv[2].split(',')]
im=Image.open(p).convert('RGBA'); A=np.asarray(im)[...,3]; n=im.width//W
hs=[GY-np.where(A[:,i*W:(i+1)*W].max(1)>20)[0].min() for i in range(n)]
out=Image.new('RGBA',im.size,(0,0,0,0))
for i in range(n):
    c=im.crop((i*W,0,(i+1)*W,H)); s=t[i]/hs[i]
    big=c.resize((max(1,round(W*s)),max(1,round(H*s))),Image.LANCZOS); cell=Image.new('RGBA',(W,H),(0,0,0,0))
    cell.alpha_composite(big,(round(AX-AX*s),round(GY-GY*s))) if s<=1 else cell.paste(big.crop((round(AX*s-AX),round(GY*s-GY),round(AX*s-AX)+W,round(GY*s-GY)+H)),(0,0))
    out.paste(cell,(i*W,0))
A2=np.asarray(out)[...,3]
print(p,hs,'->',[GY-np.where(A2[:,i*W:(i+1)*W].max(1)>20)[0].min() for i in range(n)])
out.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(p,optimize=True)

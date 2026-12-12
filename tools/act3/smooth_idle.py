import numpy as np, sys
from PIL import Image
W,H,AX,GY=300,260,150,236
p=sys.argv[1]; im=Image.open(p).convert('RGBA'); A=np.asarray(im)[...,3]
hs=[GY-np.where(A[:,i*W:(i+1)*W].max(1)>20)[0].min() for i in range(4)]
t=[hs[0],hs[0]*1.03,hs[0]*1.06,hs[0]*1.03]; out=Image.new('RGBA',im.size,(0,0,0,0))
for i in range(4):
    c=im.crop((i*W,0,(i+1)*W,H)); s=t[i]/hs[i]
    big=c.resize((round(W*s),round(H*s)),Image.LANCZOS); cell=Image.new('RGBA',(W,H),(0,0,0,0))
    if s<=1: cell.alpha_composite(big,(round(AX-AX*s),round(GY-GY*s)))
    else: cell.paste(big.crop((round(AX*s-AX),round(GY*s-GY),round(AX*s-AX)+W,round(GY*s-GY)+H)),(0,0))
    out.paste(cell,(i*W,0))
out.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(p,optimize=True)
A=np.asarray(out)[...,3];print(hs,'->',[GY-np.where(A[:,i*W:(i+1)*W].max(1)>20)[0].min() for i in range(4)])

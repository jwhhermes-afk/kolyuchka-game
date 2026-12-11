import numpy as np, sys, base64, re
from PIL import Image
src,old,out=sys.argv[1:4]
im=np.asarray(Image.open(src).convert('RGB')).astype(float)
H,W,_=im.shape
d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
a=np.clip((d-70)/90,0,1)
rgba=np.dstack([im.astype(np.uint8),(a*255).astype(np.uint8)])
S=128;O=Image.open(old).convert('RGBA');assert O.size==(1280,128)
strip=Image.new('RGBA',(S*17,S),(0,0,0,0));strip.paste(O,(0,0))
for i in range(7):
    r,c=divmod(i,4);x0,x1=int(c*W/4),int((c+1)*W/4);y0,y1=int(r*H/2),int((r+1)*H/2)
    cell=Image.fromarray(rgba[y0:y1,x0:x1]);bb=cell.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
    cell=cell.crop(bb);k=(S-8)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    strip.paste(cell,((10+i)*S+(S-cell.width)//2,(S-cell.height)//2))
strip.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(out,optimize=True)

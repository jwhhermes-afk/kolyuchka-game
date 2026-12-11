# Нарезка листа реликвий 5x2 (магента фон) -> assets/relics/relics.png (старые 10; новые 7 добавлены отдельно), полоса 10 ячеек по 128px
import numpy as np, sys
from PIL import Image
im=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(float)
H,W,_=im.shape
d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
a=np.clip((d-70)/90,0,1)
rgba=np.dstack([im.astype(np.uint8),(a*255).astype(np.uint8)])
S=128;out=Image.new('RGBA',(S*10,S),(0,0,0,0))
for i in range(10):
    r,c=divmod(i,5);x0,x1=int(c*W/5),int((c+1)*W/5);y0,y1=int(r*H/2),int((r+1)*H/2)
    cell=Image.fromarray(rgba[y0:y1,x0:x1]);bb=cell.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
    cell=cell.crop(bb);k=(S-8)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    out.paste(cell,(i*S+(S-cell.width)//2,(S-cell.height)//2))
out.quantize(colors=128,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/relics/relics.png',optimize=True)

# Нарезка 3 листов новых реликвий (магента фон) -> assets/relics/relics2.png, полоса 20 ячеек по 128px
# python3 tools/build_relics2.py лист1.jpg лист2.jpg лист3.jpg   (лист1: 4x2, листы 2 и 3: 3x2)
import numpy as np, sys
from PIL import Image
S=128;out=Image.new('RGBA',(S*20,S),(0,0,0,0));n=0
for path,cols in zip(sys.argv[1:4],[4,3,3]):
    im=np.asarray(Image.open(path).convert('RGB')).astype(float);H,W,_=im.shape
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
    a=np.clip((d-85)/110,0,1)
    rgba=np.dstack([im.astype(np.uint8),(a*255).astype(np.uint8)])
    for r in range(2):
        for c in range(cols):
            x0,x1=int(c*W/cols),int((c+1)*W/cols);y0,y1=int(r*H/2),int((r+1)*H/2)
            cell=Image.fromarray(rgba[y0:y1,x0:x1]);bb=cell.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
            cell=cell.crop(bb);k=(S-8)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
            out.paste(cell,(n*S+(S-cell.width)//2,(S-cell.height)//2));n+=1
print(n)
out.quantize(colors=160,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/relics/relics2.png',optimize=True)

# Нарезка картинок новых сумок из Gemini (магента фон) -> assets/bags_new/bags2.png, полоса 2 ячейки по 128px: Пророческая, Бомбовая
# python3 -I tools/build_bags2.py пророческая.jpg бомбовая.jpg
import numpy as np, sys
from PIL import Image
S=128;out=Image.new('RGBA',(S*2,S),(0,0,0,0))
for n,path in enumerate(sys.argv[1:3]):
    im=np.asarray(Image.open(path).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
    a=np.clip((d-85)/110,0,1)
    # убрать розовый отсвет на полупрозрачных краях
    rgb=im.copy();m=a<1
    rgb[m,1]=np.maximum(rgb[m,1],0)
    rgba=np.dstack([rgb.astype(np.uint8),(a*255).astype(np.uint8)])
    cell=Image.fromarray(rgba);bb=cell.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
    cell=cell.crop(bb);k=(S-8)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    out.paste(cell,(n*S+(S-cell.width)//2,(S-cell.height)//2))
out.save('assets/bags_new/bags2.png',optimize=True)
print('ok',out.size)

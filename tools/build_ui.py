# Нарезка листов интерфейса (магента фон) -> assets/ui/*.png
# python3 tools/build_ui.py bags status menu btnA btnB panels medals
import numpy as np, sys
from PIL import Image
def load(p):
    im=np.asarray(Image.open(p).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
    a=np.clip((d-70)/90,0,1)
    return Image.fromarray(np.dstack([im.astype(np.uint8),(a*255).astype(np.uint8)]))
def bbox(c):
    return c.getchannel('A').point(lambda v:255 if v>60 else 0).getbbox()
def cells(img,cols,rows):
    W,H=img.size
    for r in range(rows):
        for c in range(cols):
            yield img.crop((int(c*W/cols),int(r*H/rows),int((c+1)*W/cols),int((r+1)*H/rows)))
def fit(cell,S,k=None):
    cell=cell.crop(bbox(cell));k=k or (S-4)/max(cell.size)
    cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    o=Image.new('RGBA',(S,S),(0,0,0,0));o.paste(cell,((S-cell.width)//2,(S-cell.height)//2));return o
def save(img,p):
    img.quantize(colors=256,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save(p,optimize=True)
bags,status,menu,btnA,btnB,panels,medals=[load(p) for p in sys.argv[1:8]]
# иконки 96px: 0 монета 1 сердце 2 семечко 3 щит 4 ожог 5 яд 6 слабость 7 мороз | 8 шестерня 9 звук 10 тихо 11 назад 12 замок 13 галочка 14 крест 15 вибрация 16 семена 17 книга 18 лампочка 19 заново
ic=[fit(c,96) for c in list(cells(status,4,2))+list(cells(menu,4,3))]
s=Image.new('RGBA',(96*20,96));[s.paste(x,(i*96,0)) for i,x in enumerate(ic)];save(s,'assets/ui/icons.png')
b=[fit(c,128) for c in cells(bags,4,1)];s=Image.new('RGBA',(128*4,128));[s.paste(x,(i*128,0)) for i,x in enumerate(b)];save(s,'assets/ui/bags.png')
mc=list(cells(medals,5,1));k=(96-4)/max(max(bbox(c)[2]-bbox(c)[0],bbox(c)[3]-bbox(c)[1]) for c in mc)
m=[fit(c,96,k) for c in mc];s=Image.new('RGBA',(96*5,96));[s.paste(x,(i*96,0)) for i,x in enumerate(m)];save(s,'assets/ui/medals.png')
def strip(c,w,h):
    return c.crop(bbox(c)).resize((w,h),Image.LANCZOS)
# кнопки 256x64: 0-2 оранжевая норм/нажата/выкл, 3-5 фиолетовая, 6 вкладка выбр, 7 вкладка, 8 вкл, 9 выкл
bt=list(cells(btnA,1,6))+list(cells(btnB,1,4))
s=Image.new('RGBA',(256,64*10));[s.paste(strip(c,256,64),(0,i*64)) for i,c in enumerate(bt)];save(s,'assets/ui/btn.png')
# рамки 256x128: 0 карточка 1 выбрана 2 закрыта 3 проклятая 4 окно | 5 полоска здоровья 256x32 (последняя)
pc=list(cells(panels,2,3));s=Image.new('RGBA',(256,128*5+32))
for i in range(5):s.paste(strip(pc[i],256,128),(0,i*128))
s.paste(strip(pc[5],256,32),(0,640));save(s,'assets/ui/panels.png')

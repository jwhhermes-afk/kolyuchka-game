# Нарезка листов 6-8 (окна реликвий, карточки награды, плитки, метки, окна итога, шкалы) -> assets/uxi/*.png, затем вшивание: python3 -I tools/build_uxi.py
# python3 -I tools/cut_uxi2.py лист6.jpg лист7.jpg лист8.jpg
import sys,os,numpy as np
from PIL import Image
from scipy import ndimage
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cut import keyed
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','uxi')
NAMES=[['relW','relC','rwG','rwC','tileS','tileU','stepP'],
       ['tagV','tagC','prz','przH','hint','resV','resD'],
       ['gauge','zoneG','zoneY','ndl','ptr']]
for path,names in zip(sys.argv[1:4],NAMES):
    c,a=keyed(path,thr=140,wid=50)
    m=ndimage.binary_dilation(a>0.5,iterations=14)   # склеить части одного элемента (свечение, шипы)
    lab,n=ndimage.label(m)
    objs=ndimage.find_objects(lab)
    items=[(sl[0].start,sl[1].start,sl) for sl in objs if (sl[0].stop-sl[0].start)>20 and (sl[1].stop-sl[1].start)>20]
    # порядок: строки сверху вниз, внутри слева направо
    items.sort(key=lambda t:(round(t[0]/150),t[1]))
    print(path,len(items),names)
    assert len(items)==len(names),len(items)
    for (y,x,sl),nm in zip(items,names):
        rgba=np.dstack([c,(a*255).astype(np.uint8)])[sl]
        am=rgba[...,3]>8
        ys,xs=np.where(am);rgba=rgba[ys.min():ys.max()+1,xs.min():xs.max()+1]
        im=Image.fromarray(rgba,'RGBA')
        im=im.resize((max(1,round(im.width/4)),max(1,round(im.height/4))),Image.BOX)
        im.save(os.path.join(OUT,nm+'.png'),optimize=True);print(nm,im.size)

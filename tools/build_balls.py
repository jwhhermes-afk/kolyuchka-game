import numpy as np, sys
from PIL import Image
sys.path.insert(0,'/home/user/g/tools')
from cut import keyed
src=sys.argv[1]; out=sys.argv[2]
c,a=keyed(src,False)
rgba=Image.fromarray(np.dstack([c,(a*255).astype(np.uint8)]))
cw=rgba.width//4
sheet=Image.new('RGBA',(256,64),(0,0,0,0))
for i in range(4):
    cell=rgba.crop((i*cw,0,(i+1)*cw,rgba.height))
    bb=cell.getchannel('A').point(lambda v:255 if v>128 else 0).getbbox()
    cell=cell.crop(bb)
    tgt=64 if i==2 else 58
    s=tgt/max(cell.size)
    cell=cell.resize((max(1,round(cell.width*s)),max(1,round(cell.height*s))),Image.LANCZOS)
    sheet.paste(cell,(i*64+(64-cell.width)//2,(64-cell.height)//2 if i!=2 else 64-cell.height),cell)
sheet.save(out)

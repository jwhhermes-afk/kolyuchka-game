import sys,base64,io
sys.path.insert(0,'tools')
import numpy as np
from PIL import Image
from cut import keyed
U='/mnt/user-data/uploads/hearth/'
def rgba(path):
    c,a=keyed(path,True,140,50)
    return Image.fromarray(np.dstack([c,(a*255).astype(np.uint8)]),'RGBA')
def sheet(path,n,cell=128):
    im=rgba(path);w=im.width//n;out=Image.new('RGBA',(cell*n,cell))
    for i in range(n):
        out.paste(im.crop((i*w,0,(i+1)*w,im.height)).resize((cell,cell),Image.LANCZOS),(i*cell,0))
    return out
bag=rgba(U+'c88d659a-8671-4a00-b88b-63313ecd72e9/c88d659a-8671-4a00-b88b-63313ecd72e9.jpg')
bb=bag.getbbox();bag=bag.crop(bb);s=max(bag.size);sq=Image.new('RGBA',(s,s));sq.paste(bag,((s-bag.width)//2,(s-bag.height)//2));sq=sq.resize((120,120),Image.LANCZOS)
o=Image.new('RGBA',(128,128));o.paste(sq,(4,4));o.save('assets/storm/bag.png')
sheet(U+'5594f596-3932-4da5-92c8-f3862c8030e6/5594f596-3932-4da5-92c8-f3862c8030e6.jpg',6).save('assets/storm/relics4.png')
sheet(U+'1c2d2f41-30bb-4f22-a470-a6b61d94c02d/1c2d2f41-30bb-4f22-a470-a6b61d94c02d.jpg',6).save('assets/storm/zapball.png')

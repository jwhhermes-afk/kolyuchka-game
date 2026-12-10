# Нарезка листов Gemini: python3 tools/build_pegs.py pegs.jpg obs.jpg
# -> assets/board/items2.png (8 штырей по 64px: spring,egg,egg_cracked,zap,coin,skull,portal_violet,portal_teal)
# -> assets/obs/obs.png (4 полосы 512x96: ветка, ветка светится, плита, кристальная лопасть)
import numpy as np, sys, os
from PIL import Image
def key(f):
    im=np.asarray(Image.open(f).convert('RGB')).astype(float)
    d=np.sqrt((im[...,0]-255)**2+im[...,1]**2+(im[...,2]-255)**2)
    a=np.clip((d-70)/90,0,1)
    return np.dstack([im.astype(np.uint8),(a*255).astype(np.uint8)])
os.makedirs('assets/board',exist_ok=True);os.makedirs('assets/obs',exist_ok=True)
r=key(sys.argv[1]);H,W,_=r.shape;S=64;out=Image.new('RGBA',(S*8,S),(0,0,0,0))
for i in range(8):
    rr,c=divmod(i,4);x0,x1,y0,y1=int(c*W/4),int((c+1)*W/4),int(rr*H/2),int((rr+1)*H/2)
    cell=Image.fromarray(r[y0:y1,x0:x1]);bb=cell.getchannel('A').point(lambda v:255 if v>100 else 0).getbbox();cell=cell.crop(bb)
    k=(S-4)/max(cell.size);cell=cell.resize((max(1,round(cell.width*k)),max(1,round(cell.height*k))),Image.LANCZOS)
    out.paste(cell,(i*S+(S-cell.width)//2,(S-cell.height)//2))
out.quantize(colors=128,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/board/items2.png',optimize=True)
r=key(sys.argv[2]);H,W,_=r.shape;sh=H//4;out=Image.new('RGBA',(512,96*4),(0,0,0,0))
for i in range(4):
    strip=r[i*sh:(i+1)*sh];core=(strip[...,3]>200);ys,xs=np.where(core);x0,x1=xs.min(),xs.max();cy=(ys.min()+ys.max())//2;L=x1-x0
    w=int(L*1.12);h=int(w*96/512);cx=(x0+x1)//2
    box=Image.fromarray(strip).crop((cx-w//2,cy-h//2,cx+w//2,cy+h//2)).resize((512,96),Image.LANCZOS);out.paste(box,(0,i*96))
out.quantize(colors=160,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/obs/obs.png',optimize=True)

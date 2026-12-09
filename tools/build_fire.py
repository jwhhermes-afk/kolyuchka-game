import numpy as np, sys
from PIL import Image
sys.path.insert(0,'/home/user/g/tools')
from cut import keyed
src,out=sys.argv[1],sys.argv[2]
c,a=keyed(src,False)
rgba=np.dstack([c,(a*255).astype(np.uint8)])
cw=rgba.shape[1]/6
sheet=Image.new('RGBA',(768,128),(0,0,0,0))
SC=0.26;PX,PY=98,64
for i in range(6):
    x0,x1=int(i*cw),int((i+1)*cw)
    al=a[:,x0:x1]>0.5
    ys,xs=np.where(al);xr=xs.max()
    col=np.where(al[:,xr-100])[0];cy=(col.min()+col.max())/2;cx=xr-100
    print(i,xr,cx,cy,col.max()-col.min())
    fr=Image.fromarray(rgba[:,x0:x1])
    w,h=fr.size
    fr=fr.resize((round(w*SC),round(h*SC)),Image.LANCZOS)
    cell=Image.new('RGBA',(128,128),(0,0,0,0))
    cell.paste(fr,(round(PX-cx*SC),round(PY-cy*SC)),fr)
    sheet.paste(cell,(i*128,0))
sheet.save(out)

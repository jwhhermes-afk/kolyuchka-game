# Титульный экран: python3 -I tools/build_title.py кадр.jpg лист_пламени.jpg
# Кадр -> assets/intro/8.jpg (600x1066), лист пламени (8 кадров на магенте) -> assets/intro/flame.webp (8 ячеек, прозрачный фон),
# затем вшивает оба в index.html (последний элемент INTRO_SRC и константа TFLAME).
import sys,re,base64,io
from PIL import Image
import numpy as np
fr,fl=sys.argv[1],sys.argv[2]
im=Image.open(fr).convert('RGB').resize((600,1066),Image.LANCZOS);im.save('assets/intro/8.jpg',quality=86)
sh=Image.open(fl).convert('RGB');n=8;cw=sh.width//n
a=np.asarray(sh).astype(float);R,G,B=a[...,0],a[...,1],a[...,2]
m=np.minimum(R,B)-G
al=1-np.clip((m-50)/110,0,1)
B2=np.minimum(B,np.maximum(G+25,0)+0);B2=np.where(m>0,np.minimum(B,G+30),B)
out=np.dstack([R,G,B2,al*255]).astype(np.uint8)
rgba=Image.fromarray(out,'RGBA')
cells=[rgba.crop((i*cw,0,(i+1)*cw,sh.height)) for i in range(n)]
bb=None
for c in cells:
    b=c.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox()
    if b: bb=b if bb is None else (min(bb[0],b[0]),min(bb[1],b[1]),max(bb[2],b[2]),max(bb[3],b[3]))
print('bbox',bb)
w=bb[2]-bb[0];h=bb[3]-bb[1];S=360/w;cw2=round(w*S);ch2=round(h*S)
sheet=Image.new('RGBA',(cw2*n,ch2))
for i,c in enumerate(cells):sheet.paste(c.crop(bb).resize((cw2,ch2),Image.LANCZOS),(i*cw2,0))
sheet.save('assets/intro/flame.webp',quality=75,method=6);print('cell',cw2,ch2)
s=open('index.html',encoding='utf-8').read()
b64=base64.b64encode(open('assets/intro/8.jpg','rb').read()).decode()
mm=re.search(r'const INTRO_SRC=\[(.*?)\]\.map',s,re.S)
parts=mm.group(1).split('","');parts[-1]=b64+'"' if False else b64
parts=[p.strip('"') for p in parts];parts[-1]=b64
s=s[:mm.start(1)]+'"'+'","'.join(parts)+'"'+s[mm.end(1):]
fb=base64.b64encode(open('assets/intro/flame.webp','rb').read()).decode()
s=re.sub(r'const TFLAME=\{.*?\};\n','',s,flags=re.S)
s=s.replace('const TFX={','const TFLAME={w:%d,h:%d,n:%d,src:"data:image/webp;base64,%s"};\nconst TFX={'%(cw2,ch2,n,fb),1)
open('index.html','w',encoding='utf-8').write(s)

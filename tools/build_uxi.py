# Элементы интерфейса из Gemini (окно, ползунок, стрелки, карточки, кнопки комнат...) -> assets/uxi/*.png и вшивание в index.html
# python3 -I tools/build_uxi.py ПАПКА_С_ВЫРЕЗАННЫМИ_PNG   (имена файлов: win.png, trk.png, ... как в game/gemini-code-ui-prompts.md)
# Без аргумента берёт уже готовые assets/uxi/*.png и только заново вшивает их в index.html между метками /*UXI*/ и /*UXI_END*/.
import sys,os,io,base64,re,glob
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
OUT=os.path.join(D,'assets','uxi')
if len(sys.argv)>1:
    for f in glob.glob(os.path.join(sys.argv[1],'*.png')):
        im=Image.open(f).convert('RGBA');n=os.path.basename(f)
        im=im.resize((max(1,round(im.width/4)),max(1,round(im.height/4))),Image.BOX)
        im.save(os.path.join(OUT,n),optimize=True)
parts=[]
for f in sorted(glob.glob(os.path.join(OUT,'*.png'))):
    b=io.BytesIO();Image.open(f).save(b,'PNG',optimize=True)
    parts.append("'%s':'%s'"%(os.path.basename(f)[:-4],base64.b64encode(b.getvalue()).decode()))
blk="/*UXI*/const UXS={"+",".join(parts)+"};/*UXI_END*/"
p=os.path.join(D,'index.html');s=open(p,encoding='utf8').read()
s=re.sub(r'/\*UXI\*/.*?/\*UXI_END\*/',lambda m:blk,s,flags=re.S)
open(p,'w',encoding='utf8').write(s)
print(len(parts),'картинок,',len(blk)//1024,'КБ')

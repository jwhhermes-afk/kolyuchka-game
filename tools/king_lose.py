# Листа «поражение» Горного короля нет: собираем его кодом из листа урона.
# Король откидывается назад и оседает (поворот вокруг ног), под конец тускнеет.
# python3 tools/king_lose.py   (читает assets/foe_mking/hurt.png, пишет lose.png)
from PIL import Image, ImageEnhance
W,H,AX,GY=300,260,150,236
hurt=Image.open('assets/foe_mking/hurt.png').convert('RGBA')
src=hurt.crop((W*1,0,W*2,H))   # кадр с самой сильной отдачей
steps=[(0,0,1.0),(-5,0,1.0),(-12,1,0.97),(-22,2,0.93),(-32,3,0.88)]
out=Image.new('RGBA',(W*5,H),(0,0,0,0))
for i,(ang,dy,br) in enumerate(steps):
    f=src.rotate(ang,resample=Image.BICUBIC,center=(AX,GY),translate=(0,dy))
    if br<1:
        r,g,b,a=f.split(); rgb=ImageEnhance.Brightness(Image.merge('RGB',(r,g,b))).enhance(br); f=Image.merge('RGBA',(*rgb.split(),a))
    out.paste(f,(i*W,0))
out.quantize(colors=96,method=Image.Quantize.FASTOCTREE,dither=Image.Dither.NONE).save('assets/foe_mking/lose.png',optimize=True)

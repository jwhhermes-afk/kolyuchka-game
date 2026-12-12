# Вшивает assets/intro/intro.mp4 в index.html между метками /*INTROVID*/"..."/*INTROVID_END*/.
# Запуск из корня репозитория: python3 -I tools/intro_video/embed.py
# Повторный запуск безопасен. Ролик собирается tools/intro_video/build.py из исходника Kling
# (исходник лежит в файлах проекта: game/intro-video/source.mp4).
import base64,re
s=open('index.html',encoding='utf-8').read()
b=base64.b64encode(open('assets/intro/intro.mp4','rb').read()).decode()
s2,n=re.subn(r'/\*INTROVID\*/"[^"]*"/\*INTROVID_END\*/',lambda m:'/*INTROVID*/"'+b+'"/*INTROVID_END*/',s)
assert n==1,n
open('index.html','w',encoding='utf-8').write(s2);print('ok',len(b))

# Склеивает 7 клипов вступления (по 8 с, 720x1280, по одному на кадр текста 1-7) в один ролик для игры:
# 432x768, без звука (музыка вступления своя, THEME), ключевые кадры на стыках.
# Исходные клипы лежат в файлах проекта: game/intro-video/clips/clip1.mp4 ... clip7.mp4
# Запуск: python3 -I tools/intro_video/build.py папка_с_клипами assets/intro/intro.mp4
# Потом: python3 -I tools/intro_video/embed.py. Если длина клипов другая, поправь v:[начало,длина] у кадров INTRO.
import subprocess,sys,os
D,OUT=sys.argv[1],sys.argv[2];N=7;L=8
args=[]
for i in range(1,N+1):args+=['-i',os.path.join(D,f'clip{i}.mp4')]
fc=''.join(f'[{i}:v]' for i in range(N))+f'concat=n={N}:v=1:a=0,scale=432:768:flags=lanczos,format=yuv420p[v]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-map','[v]','-an','-c:v','libx264','-profile:v','main','-crf','30','-preset','slow',
  '-force_key_frames',','.join(str(i*L) for i in range(N)),'-movflags','+faststart',OUT],check=True)

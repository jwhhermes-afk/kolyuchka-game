# Собирает вертикальный замедленный ролик вступления (7 кусков под кадры текста 1-7, 480x720, без звука).
# Запуск: python3 -I tools/intro_video/build.py source.mp4 assets/intro/intro.mp4 29
# Печатает начала кусков: их надо вписать в поле v:[начало,длина] у кадров INTRO в index.html.
# Узкое вертикальное окно заодно отрезает уголки исходника с надписями генератора.
import subprocess,sys,json,os,tempfile
F,OUT=sys.argv[1],sys.argv[2];CRF=sys.argv[3] if len(sys.argv)>3 else '29'
CW=480;FPS=24
SEGS=[(0.00,0.70,0.46,0.50,4.0),(0.70,2.00,0.50,0.42,6.0),(2.00,2.55,0.44,0.44,3.5),(2.55,3.00,0.48,0.48,4.0),
      (3.00,3.35,0.40,0.41,3.5),(3.35,3.80,0.40,0.42,3.5),(3.80,5.04,0.44,0.46,6.0)]
td=tempfile.mkdtemp();parts=[];starts=[];t=0
for i,(a,b,c0,c1,T) in enumerate(SEGS):
    d=b-a;k=T/d;n=int(round(T*FPS));o=os.path.join(td,f'p{i}.mkv');parts.append(o)
    vf=(f"trim=start={a}:end={b},setpts=PTS-STARTPTS,crop={CW}:720:x='({c0}+({c1}-{c0})*t/{d:.3f})*1280-{CW//2}':y=0,"
        f"setpts={k:.4f}*PTS,minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
        f"tpad=stop_mode=clone:stop_duration=5,setpts=N/{FPS}/TB,format=yuv420p")
    subprocess.run(['ffmpeg','-v','error','-y','-i',F,'-vf',vf,'-frames:v',str(n),'-an','-c:v','ffv1',o],check=True)
    starts.append(round(t,3));t+=n/FPS
args=[]
for p in parts: args+=['-i',p]
fc=''.join(f'[{i}:v]' for i in range(len(parts)))+f'concat=n={len(parts)}:v=1:a=0[v]'
subprocess.run(['ffmpeg','-v','error','-y',*args,'-filter_complex',fc,'-map','[v]','-an','-r',str(FPS),'-c:v','libx264','-profile:v','main','-preset','slow','-crf',CRF,
  '-force_key_frames',','.join(map(str,starts)),'-movflags','+faststart',OUT],check=True)
print(json.dumps({'starts':starts,'lens':[s[4] for s in SEGS]}))

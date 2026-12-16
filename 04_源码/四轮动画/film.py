from opening import *
r=Renderer(W,H)
proc=subprocess.Popen(['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',str(W)+'x'+str(H),'-framerate',str(FPS),'-i','-','-i','cues.wav','-map','0:v','-map','1:a','-c:v','libx264','-threads','6','-preset','veryfast','-crf','16','-vf','scale=out_color_matrix=bt709,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-g','60','-c:a','aac','-b:a','128k','-ar','48000','-movflags','+faststart','-metadata','title=四轮移动花盆｜寻光与避光模拟','four-wheels.mp4'],stdin=subprocess.PIPE)
st=time.perf_counter()
for i in range(round(FPS*(5+END))):
 im=frame(r,i/FPS)
 proc.stdin.write(im.tobytes())
 if i%150==0:print('render',i,round(time.perf_counter()-st,2),flush=True)
proc.stdin.close()
if proc.wait()!=0:raise SystemExit('encode failed')
print('done',round(time.perf_counter()-st,2))

from scene import *
import subprocess
preview='--preview' in sys.argv
if preview:
 sheet=Image.new('RGB',(1080,1440))
 for j,sec in enumerate([6,28,39,51,58,76,93,111,116,142,150,161]):
  sheet.paste(frame(sec*30,270),(270*(j%4),480*(j//4)))
 sheet.save(root/'media/tau01_check.png')
 for f in range(0,4920,8):frame(f,180)
else:
 path=root/'exports/tau01.mp4'
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE) as proc:
  last=None
  for f in range(4920):
   if True:
    last=frame(f,1080).tobytes()
   proc.stdin.write(last)
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg render failed')




from scene import *
import subprocess
preview='--preview' in sys.argv
if preview:
 sheet=Image.new('RGB',(1080,1920))
 for j,sec in enumerate([1,17,27,49,70,77,88,93,109,129,138,144,152,156,163,174]):
  sheet.paste(frame(sec*30,270),(270*(j%4),480*(j//4)))
 sheet.save(root/'media/bhinfo01_check.png')
 for f in range(0,5280,8):frame(f,180)
else:
 path=root/'exports/bhinfo01.mp4'
 with subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',path],stdin=subprocess.PIPE) as proc:
  last=None
  for f in range(5280):
   if True:
    last=frame(f,1080).tobytes()
   proc.stdin.write(last)
   if f%1200==0:print(f,flush=True)
  proc.stdin.close()
  if proc.wait():raise RuntimeError('FFmpeg render failed')









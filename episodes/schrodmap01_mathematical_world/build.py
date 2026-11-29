"""Render selected independent scenes, cache by input hash, assemble exact CFR."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(p)],text=True))['streams'][0]
def main():
 p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--scene',nargs='+');p.add_argument('--ending',choices=['standalone','join'],default='standalone');a=p.parse_args()
 data=json.loads((HERE/'script.json').read_text(encoding='utf-8'))
 for key in ['sentences','scenes']:
  assert data[key][0]['start']==0 and data[key][-1]['end']==178
  assert all(s['start']==data[key][i-1]['end'] and s['end']>s['start'] for i,s in enumerate(data[key]) if i)
 media=ROOT/'media/schrodmap01'/('preview' if a.preview else 'final');media.mkdir(parents=True,exist_ok=True)
 clips=[];checks=[]
 for s in data['scenes']:
  name='Shot'+s['id'];clip=media/(s['id']+'.mp4');stamp=media/(s['id']+'.sha256')
  digest=hashlib.sha256(b''.join(f.read_bytes() for f in [HERE/'scene.py',HERE/'script.json',ROOT/'quantum_series/shared/theme.py',ROOT/'episodes/energy01_force_gradient/tex_compat.py'])+str(a.preview).encode()+s['id'].encode()).hexdigest()
  if a.scene and s['id'] not in a.scene:continue
  if not (clip.exists() and stamp.exists() and stamp.read_text()==digest):
   env=os.environ.copy();env.update(VIDEO_WIDTH='360' if a.preview else '1080',VIDEO_HEIGHT='640' if a.preview else '1920',PYTHONIOENCODING='utf-8',MAP_AUDIT=str(media/'audit'))
   print('Render',s['id'],flush=True)
   with (media/(s['id']+'.log')).open('w',encoding='utf-8') as log:
    r=subprocess.run([sys.executable,'-m','manim','render',str(HERE/'scenes'/s['id']/'scene.py'),name,'--media_dir',str(media),'--verbosity','WARNING','--progress_bar','none','--disable_caching'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
   if r.returncode:raise RuntimeError((media/(s['id']+'.log')).read_text(encoding='utf-8')[-6000:])
   import shutil
   source=max((media/'videos').rglob(name+'.mp4'),key=lambda f:f.stat().st_mtime);shutil.copy2(source,clip);stamp.write_text(digest)
  info=probe(clip);expected=30*(s['end']-s['start'])
  # Manim floating point wait boundaries can omit a terminal frame.
  actual=int(info['nb_read_frames']);assert abs(actual-expected)<=2,(s['id'],actual,expected)
  if actual!=expected:
   fixed=clip.with_name(clip.stem+'_cfr.mp4')
   subprocess.run(['ffmpeg','-v','error','-y','-i',str(clip),'-vf','tpad=stop_mode=clone:stop_duration=0.1,setpts=N/(30*TB)','-frames:v',str(expected),'-r','30','-c:v','libx264','-crf','18','-pix_fmt','yuv420p',str(fixed)],check=True)
   fixed.replace(clip)
  assert int(probe(clip)['nb_read_frames'])==expected
  clips.append(clip);checks.append(dict(id=s['id'],frames=expected,sha256=digest))
 if a.scene:return
 audits=[row for path in (media/'audit').glob('*.json') for row in json.loads(path.read_text())]
 assert set(row['sentence'] for row in audits)==set(range(len(data['sentences']))),'Missing rendered caption'
 assert all(row['bottom']>-7.65 and row['top']<-4.65 for row in audits),'Caption bounds'
 listing=media/'concat.txt';listing.write_text('\n'.join("file '"+str(c).replace('\\','/')+"'" for c in clips),encoding='utf-8')
 output=ROOT/'exports'/('schrodmap01'+('_preview' if a.preview else '')+'.mp4');output.parent.mkdir(exist_ok=True)
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-vf','setpts=N/(30*TB)','-r','30','-fps_mode','cfr','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(output)],check=True)
 info=probe(output);assert int(info['nb_read_frames'])==5340;assert (info['width'],info['height'])==((360,640) if a.preview else (1080,1920))
 subprocess.run(['ffmpeg','-v','error','-i',str(output),'-f','null','-'],check=True)
 (HERE/('render_report_preview.json' if a.preview else 'render_report_final.json')).write_text(json.dumps(dict(output=str(output),duration=178,frames=5340,fps=30,silent=True,ending=a.ending,scenes=checks,stream=info),ensure_ascii=False,indent=2),encoding='utf-8')
 print(output,flush=True)
if __name__=='__main__':main()

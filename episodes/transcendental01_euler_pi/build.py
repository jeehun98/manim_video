"""Render only requested scenes, then concatenate and validate exact frames."""
import argparse,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent;W=R.parents[1];STEM='transcendental01_euler_pi_173s'
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)]))['streams'][0]
def scene_digest(scene,timing,wh,fps):
 relevant=dict(scene=scene,lines=[dict(start=r['start'],end=r['end'],text=r['text']) for r in timing['lines'] if scene['start']<=r['start']<scene['end']])
 return hashlib.sha256((R/'visuals.py').read_bytes()+(W/'longforms/transcendental_numbers/chapter_01/visuals.py').read_bytes()+(W/'longforms/transcendental_numbers/chapter_04/visuals.py').read_bytes()+(R/'scenes'/f"{scene['id']:02d}"/'scene.py').read_bytes()+json.dumps(relevant,ensure_ascii=False,sort_keys=True).encode()+str((wh,fps)).encode()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--scene',type=int);a=p.parse_args()
 fps=30;wh=(360,640) if a.preview else (1080,1920);kind='preview' if a.preview else 'final'
 timing=json.loads((R/'timing.json').read_text(encoding='utf-8'));media=W/'media'/STEM/kind;media.mkdir(parents=True,exist_ok=True);targets=[];reports=[]
 for key in ['lines','scenes']:
  rows=timing[key];assert rows[0]['start']==0 and rows[-1]['end']==173 and all(x['end']==y['start'] for x,y in zip(rows,rows[1:]))
 for s in timing['scenes']:
  i=s['id'];name=f'Transcendental{i:02d}';d=R/'scenes'/f'{i:02d}';target=media/f'{name}.mp4';targets.append(target)
  if a.scene and i!=a.scene:continue
  digest=scene_digest(s,timing,wh,fps);stamp=target.with_suffix('.sha256')
  if not target.exists() or not stamp.exists() or stamp.read_text()!=digest:
   log=media/f'{name}.log'
   with log.open('w',encoding='utf-8') as handle:
    result=subprocess.run([sys.executable,'-m','manim','--resolution',f'{wh[0]},{wh[1]}','--fps',str(fps),'--verbosity','ERROR','--progress_bar','none','--disable_caching','--media_dir',str(media/name),str(d/'scene.py'),name],cwd=W,env={**os.environ,'PYTHONIOENCODING':'utf-8'},stdout=handle,stderr=subprocess.STDOUT)
   if result.returncode:raise RuntimeError(log.read_text(encoding='utf-8',errors='replace')[-5500:])
   output,=list((media/name).rglob(name+'.mp4'));shutil.copyfile(output,target)
   info=probe(target)
   if info['avg_frame_rate']!=f'{fps}/1':
    tmp=target.with_name(name+'_cfr.mp4');subprocess.run(['ffmpeg','-v','error','-y','-i',str(target),'-vf',f'setpts=N/({fps}*TB)','-r',str(fps),'-fps_mode','cfr','-c:v','libx264','-preset','fast','-crf','18','-an',str(tmp)],check=True);tmp.replace(target)
   stamp.write_text(digest)
  info=probe(target);assert int(info['nb_frames'])==(s['end']-s['start'])*fps,(i,info);assert (info['width'],info['height'])==wh and info['avg_frame_rate']==f'{fps}/1'
  reports.append(dict(id=i,sha256=digest,frames=info['nb_frames']));print(f'VERIFIED {kind} {i:02d}',flush=True)
 if a.scene:return
 concat=media/'concat.txt';concat.write_text('\n'.join("file '"+t.as_posix()+"'" for t in targets),encoding='utf-8')
 out=W/'exports'/f'{STEM}{"_preview" if a.preview else ""}.mp4';out.parent.mkdir(exist_ok=True)
 meta=media/'chapters.txt';meta.write_text(';FFMETADATA1\n[CHAPTER]\nTIMEBASE=1/1000\nSTART=0\nEND=173000\ntitle=오일러 공식과 원주율의 초월성\n',encoding='utf-8')
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(concat),'-i',str(meta),'-map','0:v:0','-map_metadata','1','-map_chapters','1','-c','copy','-movflags','+faststart',str(out)],check=True)
 info=probe(out);assert int(info['nb_frames'])==173*fps and abs(float(info['duration'])-173)<.001
 subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(out),'-f','null','-'],check=True)
 shutil.copyfile(R/'captions.srt',out.with_suffix('.srt'))
 (R/f'verification_{kind}.json').write_text(json.dumps(dict(output=str(out),silent=True,video=info,scenes=reports,sentence_ends=[r['end'] for r in timing['lines']]),ensure_ascii=False,indent=2),encoding='utf-8');print('COMPLETE',out,flush=True)
if __name__=='__main__':main()

"""Render selected shots with source-hash caching, concatenate, audit exact frames."""
import argparse,ast,hashlib,json,os,shutil,subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parent;W=R.parents[2]
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-count_frames','-show_streams','-of','json',str(p)]))['streams']
def main():
 p=argparse.ArgumentParser();p.add_argument('--preview',action='store_true');p.add_argument('--scene',type=int);a=p.parse_args()
 wh=(854,480) if a.preview else (1920,1080);fps=30;kind='preview' if a.preview else 'final'
 if not (R/'experiments.npz').exists():subprocess.run([sys.executable,str(R/'prepare.py')],check=True)
 manifest=json.loads((R/'manifest.json').read_text(encoding='utf-8'));media=W/'media'/'random_matrix_ch10'/kind;media.mkdir(parents=True,exist_ok=True)
 reports=[];targets=[]
 for m in manifest:
  target=media/f'{m["id"]}.mp4';targets.append(target)
  if a.scene and a.scene!=int(m['id']):continue
  source=R/m['directory']/'scene.py';stamp=target.with_suffix('.sha256')
  tree=ast.parse((R/'visuals.py').read_text(encoding='utf-8'));parts=[]
  for node in tree.body:
   if isinstance(node,ast.ClassDef) and node.name=='Chapter':
    parts.extend(ast.dump(f,include_attributes=False) for f in node.body if not isinstance(f,ast.FunctionDef) or not f.name.startswith('shot') or f.name==f'shot{int(m["id"])}')
   else:parts.append(ast.dump(node,include_attributes=False))
  digest=hashlib.sha256('\n'.join(parts).encode()+b''.join((R/f).read_bytes() for f in ['../chapter_00/visuals.py','experiments.npz','timing.json','manifest.json'])+source.read_bytes()+str((wh,fps)).encode()).hexdigest()
  if not target.exists() or not stamp.exists() or stamp.read_text()!=digest:
   log=media/f'{m["id"]}.log'
   with log.open('w',encoding='utf-8') as f:
    result=subprocess.run([sys.executable,'-m','manim','--resolution',f'{wh[0]},{wh[1]}','--fps',str(fps),'--verbosity','ERROR','--progress_bar','none','--disable_caching','--media_dir',str(media/m['id']),str(source),m['class_name']],cwd=W,env={**os.environ,'PYTHONIOENCODING':'utf-8','OPENBLAS_NUM_THREADS':'1'},stdout=f,stderr=subprocess.STDOUT)
   if result.returncode:raise RuntimeError(log.read_text(encoding='utf-8',errors='replace')[-6000:])
   files=list((media/m['id']).rglob(m['class_name']+'.mp4'));assert len(files)==1,files
   shutil.copyfile(files[0],target);stamp.write_text(digest)
  v=probe(target)[0];assert int(v['nb_read_frames'])==m['duration_seconds']*fps,(m,v)
  assert (v['width'],v['height'])==wh
  assert v['r_frame_rate']=='30/1' and v['codec_name']=='h264',v
  audit=json.loads((R/m['directory']/'layout_audit.json').read_text())
  assert all(x['left']>=-6.2 and x['right']<=6.2 and x['bottom']>=-3.85 and x['top']<=-2.85 for x in audit),audit
  reports.append(dict(id=m['id'],sha256=digest,frames=int(v['nb_read_frames']),caption_bounds=audit));print('VERIFIED',kind,m['id'],flush=True)
 if a.scene:return
 listing=media/'concat.txt';listing.write_text('\n'.join("file '"+x.as_posix()+"'\nduration "+str(m['duration_seconds']) for x,m in zip(targets,manifest)),encoding='utf-8')
 out=W/'exports'/f'random_matrix_ch10_130s_{kind}.mp4';out.parent.mkdir(exist_ok=True)
 # Rebuild presentation timestamps from frame indices: concat-copy can inherit
 # rounded MP4 edit-list durations and end a few milliseconds before the specified duration.
 subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-vf','setpts=N/(30*TB)','-r','30','-fps_mode','cfr','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-an','-video_track_timescale','30000','-movflags','+faststart',str(out)],check=True)
 streams=probe(out);v=streams[0];assert len(streams)==1
 assert int(v['nb_read_frames'])==3900 and abs(float(v['duration'])-130)<.001,v
 assert v['avg_frame_rate']=='30/1' and (v['width'],v['height'])==wh,v
 lines=json.loads((R/'timing.json').read_text(encoding='utf-8'))['lines']
 assert [x['end'] for x in lines]==[4,17,26,31,38,48,51,62,69,75,82,88,100,105,111,119,130] and lines[0]['start']==0
 assert all(x['end']==y['start'] for x,y in zip(lines,lines[1:]))
 shutil.copyfile(R/'captions.srt',out.with_suffix('.srt'))
 (R/f'verification_{kind}.json').write_text(json.dumps(dict(output=str(out),duration=130,silent=True,resolution=wh,fps=fps,frames=3900,sentence_end_times=[x['end'] for x in lines],scenes=reports),ensure_ascii=False,indent=2),encoding='utf-8')
 print('COMPLETE',out,flush=True)
if __name__=='__main__':main()

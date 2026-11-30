"""Mux each numbered voice first, then join the five voiced chapters."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess
R=Path(__file__).resolve().parent
W=R.parents[2]
E=W/'exports'
FPS=30
DURATIONS=[196,268,185,170,223]
TITLES=['다항식으로 수를 표현한다는 것','대부분의 실수는 왜 초월수일까?','너무 정확하게 근사할 수 있는 수','원주율은 왜 초월수일까?','하나의 수가 무한한 차원을 만들어 낸다?']
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p)]))
def run(args,name):
 with (R/name).open('w',encoding='utf-8') as f:subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-nostdin',*args],check=True,stdout=f,stderr=f)
def pair(i):
 video=E/f'transcendental_numbers_chapter_{i:02d}_{DURATIONS[i-1]}s.mp4';audio=E/f'초월_{i}.mp3'
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 vd=float(v['duration']);ad=float(ap['format']['duration']);frames=math.ceil(max(vd,ad)*FPS-1e-8);duration=frames/FPS
 out=E/f'transcendental_numbers_chapter_{i:02d}_voiced.mp4';stamp=R/f'{i:02d}.sha256'
 signature=hashlib.sha256(video.read_bytes()+audio.read_bytes()+b'1080p30-crf18-aac192k48k-last-frame-hold-v1').hexdigest()
 if not out.exists() or not stamp.exists() or stamp.read_text()!=signature:
  temp=out.with_suffix('.building.mp4')
  run(['-y','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
       '-vf',f'fps=30,tpad=stop_mode=clone:stop_duration={duration-vd+1:.9f}',
       '-af',f'aresample=48000,apad,atrim=end_sample={frames*1600},asetpts=N/SR/TB',
       '-t',f'{duration:.9f}','-c:v','libx264','-preset','veryfast','-crf','18','-threads','4','-pix_fmt','yuv420p','-r','30','-video_track_timescale','60000',
       '-x264-params','keyint=30:min-keyint=30:scenecut=0','-c:a','aac','-b:a','192k','-ar','48000','-ac','1','-movflags','+faststart',str(temp)],f'pair_{i:02d}.log')
  temp.replace(out);stamp.write_text(signature)
 data=probe(out);vs=next(s for s in data['streams'] if s['codec_type']=='video');aus=next(s for s in data['streams'] if s['codec_type']=='audio')
 assert (vs['width'],vs['height'],vs['r_frame_rate'])==(1920,1080,'30/1') and int(vs['nb_frames'])==frames
 assert abs(float(vs['duration'])-duration)<.002 and abs(float(aus['duration'])-duration)<.025
 assert duration>=ad and duration>=vd
 print(f'PAIRED {i}/5: {duration:.6f}s; hold {duration-vd:.6f}s',flush=True)
 return dict(number=i,title=TITLES[i-1],video=str(video),audio=str(audio),output=str(out),source_video_duration=vd,source_audio_duration=ad,frames=frames,duration=duration,hold_seconds=duration-vd,sha256=signature)
def main():
 R.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:parts=list(pool.map(pair,range(1,6)))
 offset=0;meta=[';FFMETADATA1','title=대부분의 실수는 방정식으로 표현할 수 없다 | 초월수']
 for p in parts:
  p['start_seconds']=offset/FPS
  meta+=['[CHAPTER]','TIMEBASE=1/30',f'START={offset}',f"END={offset+p['frames']}",f"title={p['number']}장 · {p['title']}"]
  offset+=p['frames']
 metadata=R/'chapters.ffmetadata';metadata.write_text('\n'.join(meta)+'\n',encoding='utf-8')
 concat=R/'concat.txt';concat.write_text(''.join("file '"+Path(p['output']).as_posix()+"'\nduration "+format(p['duration'],'.12f')+'\n' for p in parts),encoding='utf-8')
 # Copy already paired picture streams. Decode each paired audio separately,
 # trim AAC padding to its exact frame-aligned sample count, then concatenate.
 inputs=['-f','concat','-safe','0','-i',str(concat)]
 for p in parts:inputs+=['-i',p['output']]
 inputs+=['-i',str(metadata)]
 filters=[]
 for j,p in enumerate(parts,1):
  n=p['frames']*1600
  filters.append(f'[{j}:a:0]aresample=48000,apad=whole_len={n},atrim=end_sample={n},asetpts=N/SR/TB[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(1,6))+'concat=n=5:v=0:a=1[voice]')
 final=E/'transcendental_numbers_full_01_05_longform.mp4';temp=final.with_suffix('.building.mp4')
 run(['-y',*inputs,'-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]','-map_metadata','6','-map_chapters','6','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','1','-t',f'{offset/FPS:.9f}','-movflags','+faststart',str(temp)],'concat.log')
 temp.replace(final);data=probe(final);v=next(s for s in data['streams'] if s['codec_type']=='video');a=next(s for s in data['streams'] if s['codec_type']=='audio')
 assert int(v['nb_frames'])==offset and (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1')
 assert abs(float(v['duration'])-offset/FPS)<.002 and abs(float(a['duration'])-offset/FPS)<.025
 assert len(data['chapters'])==5
 for p,c in zip(parts,data['chapters']):assert abs(p['start_seconds']-float(c['start_time']))<.002
 run(['-v','error','-xerror','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],'decode_check.log')
 assert not (R/'decode_check.log').read_text().strip()
 # Only description-ready chapter captions; no new transcript or SRT.
 def yt(t):
  n=int(t);return f'{n//60:02d}:{n%60:02d}'
 entries=[(0,'도입 · 다항식으로 표현할 수 없는 수'),(51,'1장 · '+TITLES[0])]+[(p['start_seconds'],f"{p['number']}장 · {p['title']}") for p in parts[1:]]
 text='\n'.join(yt(t)+' '+title for t,title in entries)+'\n'
 captions=E/'transcendental_numbers_youtube_chapters.txt';captions.write_text(text,encoding='utf-8')
 (R/'verification.json').write_text(json.dumps(dict(output=str(final),chapters=parts,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,decode_check_passed=True,youtube_chapters=str(captions),method='pair each numbered original; hold last frame; concatenate voiced picture and exact per-part decoded audio samples'),ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.6f}s; FRAMES {offset}\n{text}',flush=True)
if __name__=='__main__':main()

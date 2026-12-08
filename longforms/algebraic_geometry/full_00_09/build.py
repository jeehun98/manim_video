"""Pair numbered originals, preserve complete voice tracks, then assemble one longform."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EXPORT=ROOT/'exports'
FPS=30
RATE=48000
TITLES=['직선과 원에서 시작하는 대수기하학','왜 다항식을 사용하는가?','다항식으로 만드는 기하학적 공간','공간을 표현하는 이데알과 좌표환','기하학적 문제를 계산하는 방법','공간을 구성하는 수 체계의 변화','타원곡선 위에서 새로운 연산을 정의한다','유한한 기하학적 공간을 이용한 암호학','대수적 구조로부터 공간을 구성한다','대수와 기하 사이에서 발견하는 수학적 구조']
TITLE='대수기하학이란 무엇인가?｜직선과 원에서 타원곡선, 암호학과 스킴까지'


def probe(p):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-show_chapters','-of','json',str(p)]))

def run(args,log):
 with log.open('w',encoding='utf-8') as f:
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-nostdin',*args],check=True,stdout=f,stderr=f)

def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 return h.hexdigest()

def pair(i):
 video=EXPORT/f'algebraic_geometry_{i:02}_long.mp4';audio=EXPORT/f'대수기하_{i}.mp3'
 assert video.is_file() and audio.is_file(),(video,audio)
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1')
 original_frames=int(v['nb_frames']);nominal=original_frames/FPS;ad=float(ap['format']['duration'])
 frames=math.ceil(max(nominal,ad)*FPS-1e-8);duration=frames/FPS
 out=EXPORT/f'algebraic_geometry_{i:02}_voiced.mp4'
 hashes=dict(video=digest(video),audio=digest(audio))
 signature=hashlib.sha256(json.dumps([hashes,frames,'hold-last-nvenc-p2-cq18-30fps-48k-mono-aac192-v1'],sort_keys=True).encode()).hexdigest()
 stamp=HERE/f'{i:02}.sha256'
 if not out.exists() or not stamp.exists() or stamp.read_text()!=signature:
  temp=out.with_name(out.stem+'.building.mp4')
  # Use the actual frame count, including the source with a slightly rounded container timestamp.
  run(['-y','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0',
       '-vf',f'fps={FPS},tpad=stop_mode=clone:stop_duration={duration-nominal+1:.9f}',
       '-frames:v',str(frames),'-af',f'aresample={RATE},apad,atrim=end_sample={frames*1600},asetpts=PTS-STARTPTS',
       '-t',f'{duration:.9f}','-c:v','h264_nvenc','-preset','p2','-rc','vbr','-cq','18','-b:v','0',
       '-pix_fmt','yuv420p','-r',str(FPS),'-video_track_timescale','60000',
       '-g','30',
       '-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1','-movflags','+faststart',str(temp)],HERE/f'pair_{i:02}.log')
  temp.replace(out);stamp.write_text(signature)
 result=probe(out);vo=next(s for s in result['streams'] if s['codec_type']=='video');ao=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (vo['width'],vo['height'],vo['r_frame_rate'],int(vo['nb_frames']))==(1920,1080,'30/1',frames)
 assert abs(float(vo['duration'])-duration)<.002
 assert abs(float(ao['duration'])-duration)<.025,(i,ao['duration'],duration)
 assert duration>=ad and duration>=nominal
 print(f'PAIRED chapter {i}: {duration:.3f}s; last-frame hold {duration-nominal:.3f}s',flush=True)
 return dict(number=i,title=TITLES[i],video=str(video),audio=str(audio),output=str(out),source_hashes=hashes,source_video_duration=float(v['duration']),source_video_frames=original_frames,source_audio_duration=ad,frames=frames,duration=duration,hold_seconds=duration-nominal)

def timecode(t):
 ms=round(t*1000)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def yt(t):
 n=int(t);return f'{n//60:02}:{n%60:02}'

def write_delivery(chapters,final,total):
 cues=[]
 for c in chapters:
  source=EXPORT/f"algebraic_geometry_{c['number']:02}_long.srt"
  blocks=source.read_text(encoding='utf-8').strip().split('\n\n')
  local=[]
  def seconds(t):
   h,m,s=t.replace(',','.').split(':');return int(h)*3600+int(m)*60+float(s)
  for j,block in enumerate(blocks):
   rows=block.splitlines();a,b=rows[1].split(' --> ');a=seconds(a);b=seconds(b)
   if j==len(blocks)-1:b=c['duration']
   text='\n'.join(rows[2:]);local.append((a,b,text));cues.append((c['start_seconds']+a,c['start_seconds']+b,text))
  Path(c['output']).with_suffix('.srt').write_text('\n\n'.join(f'{j}\n{timecode(a)} --> {timecode(b)}\n{text}' for j,(a,b,text) in enumerate(local,1))+'\n',encoding='utf-8')
 assert all(a<b for a,b,_ in cues)
 assert all(abs(a[1]-b[0])<.00001 for a,b in zip(cues,cues[1:]))
 assert abs(cues[-1][1]-total)<.00001
 captions=final.with_suffix('.srt')
 captions.write_text('\n\n'.join(f'{i}\n{timecode(a)} --> {timecode(b)}\n{text}' for i,(a,b,text) in enumerate(cues,1))+'\n',encoding='utf-8')
 chapter_text='\n'.join(yt(c['start_seconds'])+' '+c['title'] for c in chapters)+'\n'
 (HERE/'chapters.txt').write_text(chapter_text,encoding='utf-8')
 description='직선과 원의 방정식에서 출발해, 공간이라는 개념 자체를 확장하는 대수기하학의 세계를 살펴봅니다.\n\n다항식으로 공간을 표현하면 무엇을 계산할 수 있을까요? 공간 위의 점들에 새로운 덧셈을 정의할 수 있을까요? 나아가 수의 대수적 구조 자체에서 공간을 만들어 낼 수도 있을까요?\n\n이 영상은 다항식과 대수곡선, 이데알과 좌표환, 그뢰브너 기저를 통한 계산에서 시작해 유한체 위의 타원곡선과 키 교환, 환의 스펙트럼과 스킴으로 이어집니다. 대수학과 기하학이 서로의 구조를 이해하는 도구가 되는 과정을 하나의 흐름으로 연결합니다.\n\n타임스탬프\n'+chapter_text.rstrip()+'\n\n영상 속 작은 유한체와 타원곡선은 원리를 설명하기 위한 예시입니다. 실제 암호의 안전성은 적절한 매개변수와 구현 조건에 달려 있습니다.\n\n#대수기하학 #수학 #기하학 #타원곡선\n'
 (HERE/'youtube_description.txt').write_text(description,encoding='utf-8')
 shutil.copyfile(HERE/'youtube_description.txt',EXPORT/'algebraic_geometry_youtube_description.txt')
 shutil.copyfile(HERE/'chapters.txt',EXPORT/'algebraic_geometry_chapters.txt')
 return len(cues)

def main():
 HERE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:chapters=list(pool.map(pair,range(10)))
 # Isolate the already-paired pictures so AAC priming timestamps cannot offset
 # the concat demuxer's video timeline by 1024/48000 seconds.
 join_dir=ROOT/'media/algebraic_geometry_full_00_09';join_dir.mkdir(parents=True,exist_ok=True)
 for c in chapters:
  picture=join_dir/f"picture_{c['number']:02}.mp4"
  run(['-y','-i',c['output'],'-map','0:v:0','-c:v','copy','-an',str(picture)],HERE/f"picture_{c['number']:02}.log")
  c['join_video']=str(picture)
 manifest=HERE/'concat.txt'
 manifest.write_text(''.join("file '"+Path(c['join_video']).as_posix()+"'\nduration "+format(c['duration'],'.12f')+'\n' for c in chapters),encoding='utf-8')
 meta=[';FFMETADATA1','title='+TITLE];offset=0
 for c in chapters:
  c['start_seconds']=offset/FPS
  meta+=['[CHAPTER]',f'TIMEBASE=1/{FPS}',f'START={offset}',f'END={offset+c["frames"]}',f'title={c["title"]}']
  offset+=c['frames']
 metadata=HERE/'chapters.ffmetadata';metadata.write_text('\n'.join(meta)+'\n',encoding='utf-8')
 final=EXPORT/'algebraic_geometry_full_00_09_longform.mp4';temp=final.with_name(final.stem+'.building.mp4')
 inputs=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for c in chapters:inputs+=['-i',c['audio']]
 filters=[]
 for j,c in enumerate(chapters):
  filters.append(f'[{j+2}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={c["frames"]*1600},asetpts=PTS-STARTPTS[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(10))+'concat=n=10:v=0:a=1[voice]')
 # Picture is joined from the ten voiced chapter files. Encode the original
 # voices once for the final soundtrack to avoid AAC splice padding and extra loss.
 run(inputs+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]',
             '-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1',
             '-t',f'{offset/FPS:.9f}','-movflags','+faststart',str(temp)],HERE/'concat.log')
 temp.replace(final)
 result=probe(final);v=next(s for s in result['streams'] if s['codec_type']=='video');a=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',offset)
 assert abs(float(v['duration'])-offset/FPS)<.002
 assert abs(float(a['duration'])-offset/FPS)<.025
 assert len(result['chapters'])==10
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],HERE/'decode_check.log')
 assert not (HERE/'decode_check.log').read_text().strip()
 count=write_delivery(chapters,final,offset/FPS)
 report=dict(output=str(final),chapters=chapters,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,caption_cues=count,full_decode='passed',method='Pair each numbered source without speed changes or voice cuts; hold last picture to preserve complete voice; join normalized voiced pictures and one-pass original soundtrack with exact 48k sample boundaries.')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.3f}s; {offset} frames; {count} captions; full audio/video decode passed',flush=True)

if __name__=='__main__':main()

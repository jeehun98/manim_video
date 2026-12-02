"""Pair numbered originals, preserve complete voice tracks, then assemble one longform."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
EXPORT=ROOT/'exports'
FPS=60
RATE=48000
TITLES=['수 체계의 확장과 산술적 구조','가우스 정수와 노름','소수의 분해와 이차 잉여','수 체계의 확장과 유일분해의 실패','이데알과 유일분해의 복원','동치 관계와 불변량','복소 원환면']
TITLE='소수는 언제 분해될까? — 가우스 정수에서 이데알과 복소 원환면까지'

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
 video=EXPORT/f'prime_geometry_{i:02}_v2_long.mp4';audio=EXPORT/f'대수적_정수론_{i}.mp3'
 assert video.is_file() and audio.is_file(),(video,audio)
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'60/1')
 original_frames=int(v['nb_frames']);nominal=original_frames/FPS;ad=float(ap['format']['duration'])
 frames=math.ceil(max(nominal,ad)*FPS-1e-8);duration=frames/FPS
 out=EXPORT/f'prime_geometry_{i:02}_v2_voiced.mp4'
 hashes=dict(video=digest(video),audio=digest(audio))
 signature=hashlib.sha256(json.dumps([hashes,frames,'hold-last-nvenc-p2-cq18-60fps-48k-mono-aac192-v1'],sort_keys=True).encode()).hexdigest()
 stamp=HERE/f'{i:02}.sha256'
 if not out.exists() or not stamp.exists() or stamp.read_text()!=signature:
  temp=out.with_name(out.stem+'.building.mp4')
  # Use the actual frame count, including the source with a slightly rounded container timestamp.
  run(['-y','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0',
       '-vf',f'fps={FPS},tpad=stop_mode=clone:stop_duration={duration-nominal+1:.9f}',
       '-frames:v',str(frames),'-af',f'aresample={RATE},apad,atrim=end_sample={frames*800},asetpts=PTS-STARTPTS',
       '-t',f'{duration:.9f}','-c:v','h264_nvenc','-preset','p2','-rc','vbr','-cq','18','-b:v','0',
       '-pix_fmt','yuv420p','-r',str(FPS),'-video_track_timescale','60000',
       '-g','60',
       '-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1','-movflags','+faststart',str(temp)],HERE/f'pair_{i:02}.log')
  temp.replace(out);stamp.write_text(signature)
 result=probe(out);vo=next(s for s in result['streams'] if s['codec_type']=='video');ao=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (vo['width'],vo['height'],vo['r_frame_rate'],int(vo['nb_frames']))==(1920,1080,'60/1',frames)
 assert abs(float(vo['duration'])-duration)<.002
 assert abs(float(ao['duration'])-duration)<.025,(i,ao['duration'],duration)
 assert duration>=ad and duration>=nominal
 print(f'PAIRED {i}/7: {duration:.3f}s; last-frame hold {duration-nominal:.3f}s',flush=True)
 return dict(number=i,title=TITLES[i-1],video=str(video),audio=str(audio),output=str(out),source_hashes=hashes,source_video_duration=float(v['duration']),source_video_frames=original_frames,source_audio_duration=ad,frames=frames,duration=duration,hold_seconds=duration-nominal)

def timecode(t):
 ms=round(t*1000)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def yt(t):
 n=int(t);return f'{n//60:02}:{n%60:02}'

def write_delivery(chapters,final,total):
 cues=[]
 for c in chapters:
  source=EXPORT/f"prime_geometry_{c['number']:02}_v2_long.srt"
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
 description=TITLE+'\n\n정수에서 더 이상 분해되지 않는 소수도, 수의 범위를 넓히면 분해될 수 있습니다.\n5=(2+i)(2−i)라는 계산은 어떻게 격자와 이차 형식, 이데알, 그리고 복소 원환면으로 이어질까요?\n\n이 영상에서는 소수의 분해를 격자점과 노름으로 바라보는 데서 출발합니다. 이차 잉여와 이차 상호법칙을 통해 분해의 규칙을 살펴보고, Z[√(−5)]에서 유일분해가 실패하는 이유를 확인합니다. 이어 원소 대신 이데알을 연산의 대상으로 삼아 유일분해를 복원하고, 동치 관계와 불변량으로 산술적 구조를 분류합니다. 마지막에는 격자의 반복을 하나의 복소공간 C/Λ로 표현합니다.\n\n챕터\n'+ '\n'.join(yt(c['start_seconds'])+' '+c['title'] for c in chapters)+'\n\n주요 내용\n• 가우스 정수 Z[i]와 노름 N(a+bi)=a²+b²\n• 두 제곱수의 합, 소수의 분해와 이차 잉여\n• 이차 상호법칙과 소수의 분해 조건\n• 6=2·3=(1+√(−5))(1−√(−5))와 유일분해의 실패\n• 주이데알·비주이데알과 이데알의 소이데알 분해\n• 이차 형식의 판별식 Δ=B²−4AC, 축소와 유수\n• 격자와 기본 영역, 경계의 동일시와 복소 원환면\n• τ=v/u와 복소구조에 남아 있는 산술적 정보\n\n영상에서 h_K=2는 K=Q(√(−5))의 정수환에 대한 이데알류의 개수입니다. 모든 복소 원환면이 두 종류라는 뜻은 아닙니다. 도넛 모형은 위상적 형태를 보여주며, 복소구조의 차이는 격자와 복소좌표를 통해 설명합니다.\n\n기존의 방법으로 풀기 어려운 문제를 새로운 구조 속에 표현하고, 그 구조의 성질을 통해 다시 연구하는 과정. 대수적 정수론의 접근 방식을 기하학적으로 따라가 봅니다.\n\n#대수적정수론 #정수론 #소수 #가우스정수 #이데알 #복소원환면 #수학\n'
 (HERE/'youtube_description.txt').write_text(description,encoding='utf-8')
 shutil.copyfile(HERE/'youtube_description.txt',EXPORT/'prime_geometry_youtube_description.txt')
 return len(cues)

def main():
 HERE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:chapters=list(pool.map(pair,range(1,8)))
 # Isolate the already-paired pictures so AAC priming timestamps cannot offset
 # the concat demuxer's video timeline by 1024/48000 seconds.
 join_dir=ROOT/'media/prime_geometry_full_01_07';join_dir.mkdir(parents=True,exist_ok=True)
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
 final=EXPORT/'prime_geometry_full_01_07_longform.mp4';temp=final.with_name(final.stem+'.building.mp4')
 inputs=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for c in chapters:inputs+=['-i',c['audio']]
 filters=[]
 for j,c in enumerate(chapters):
  filters.append(f'[{j+2}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={c["frames"]*800},asetpts=PTS-STARTPTS[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(7))+'concat=n=7:v=0:a=1[voice]')
 # Picture is joined from the seven voiced chapter files. Encode the original
 # voices once for the final soundtrack to avoid AAC splice padding and extra loss.
 run(inputs+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]',
             '-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1',
             '-t',f'{offset/FPS:.9f}','-movflags','+faststart',str(temp)],HERE/'concat.log')
 temp.replace(final)
 result=probe(final);v=next(s for s in result['streams'] if s['codec_type']=='video');a=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'60/1',offset)
 assert abs(float(v['duration'])-offset/FPS)<.002
 assert abs(float(a['duration'])-offset/FPS)<.025
 assert len(result['chapters'])==7
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],HERE/'decode_check.log')
 assert not (HERE/'decode_check.log').read_text().strip()
 count=write_delivery(chapters,final,offset/FPS)
 report=dict(output=str(final),chapters=chapters,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,caption_cues=count,full_decode='passed',method='Pair each numbered source without speed changes or voice cuts; hold last picture to preserve complete voice; join normalized voiced pictures and one-pass original soundtrack with exact 48k sample boundaries.')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.3f}s; {offset} frames; {count} captions; full audio/video decode passed',flush=True)

if __name__=='__main__':main()

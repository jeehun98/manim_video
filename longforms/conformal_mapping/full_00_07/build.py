"""Pair numbered originals, preserve complete voice tracks, then assemble one longform."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EXPORT=ROOT/'exports'
FPS=30
RATE=48000
TITLES=['공간을 바꾸어 문제를 푸는 수학','공간의 변환과 기하학적 왜곡','복소미분과 등각사상','일차분수변환과 영역의 변환','복소 삼각함수와 새로운 좌표계','공간이 변해도 보존되는 방정식','복잡한 영역의 온도 분포 구하기','리만 사상 정리와 공간을 바꾸어 문제를 푸는 수학']
TITLE='공간을 바꾸어 문제를 푸는 수학 | 등각사상과 리만 사상 정리'
VIDEOS=['conformal_mapping_01_long.mp4']+[f'conformal_mapping_chapter{i:02}_long.mp4' for i in range(1,8)]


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
 video=EXPORT/VIDEOS[i];audio=EXPORT/f'등각사상_{i}.mp3'
 assert video.is_file() and audio.is_file(),(video,audio)
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1')
 original_frames=int(v['nb_frames']);nominal=original_frames/FPS;ad=float(ap['format']['duration'])
 assert nominal==[60,98,128,142,145,134,128,105][i],(i,video,nominal)
 assert 0<=ad-nominal<1.1,(i,ad,nominal)
 frames=math.ceil(max(nominal,ad)*FPS-1e-8);duration=frames/FPS
 out=EXPORT/f'conformal_mapping_{i:02}_voiced.mp4'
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
 print(f'PAIRED {i}/7: {duration:.3f}s; last-frame hold {duration-nominal:.3f}s',flush=True)
 return dict(number=i,title=TITLES[i],video=str(video),audio=str(audio),output=str(out),source_hashes=hashes,source_video_duration=float(v['duration']),source_video_frames=original_frames,source_audio_duration=ad,frames=frames,duration=duration,hold_seconds=duration-nominal)

def timecode(t):
 ms=round(t*1000)
 return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

def yt(t):
 n=int(t);return f'{n//60:02}:{n%60:02}'

def write_delivery(chapters,final,total):
 cues=[]
 for c in chapters:
  source=(EXPORT/VIDEOS[c['number']]).with_suffix('.srt')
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
 description=TITLE+'\n\n복잡한 곡선으로 둘러싸인 영역의 온도는 어떻게 구할 수 있을까요?'+'\n방정식을 그 자리에서 직접 푸는 대신, 문제를 더 단순한 공간으로 옮겨 봅니다.\n\n복소미분이 각도를 보존하는 이유에서 출발해 일차분수변환과 복소 사인함수가 만드는 새로운 좌표계를 살펴봅니다. 이어 등각사상 아래에서 라플라스 방정식이 유지되는 구조를 확인하고, 직사각형에서 구한 온도 분포를 곡선 영역으로 옮깁니다. 마지막에는 리만 사상 정리를 통해 이러한 관점을 일반적인 평면 영역으로 확장합니다.\n\n챕터\n'+'\n'.join(yt(c['start_seconds'])+' '+c['title'] for c in chapters)+'\n\n주요 내용\n• 복소미분과 국소적인 회전·확대, 각도 보존\n• 일차분수변환과 직선·원의 변환\n• 복소 사인함수와 타원·쌍곡선 좌표\n• 코시–리만 방정식과 라플라스 방정식의 보존\n• 등온선, 열 흐름선, 단열 경계와 열유속\n• 역함수를 이용한 곡선 영역의 온도 계산\n• 단일연결성, 구멍이 있는 영역, 리만 사상 정리\n\n온도 분포 예시는 열전도율이 일정하고 내부에 열원이 없는 평면의 정상상태를 다룹니다. 아래·위 경계의 온도는 각각 0°C·100°C이며 양쪽 경계는 단열입니다. 선택한 영역에서 U(w)=100 Im(arcsin w)로 온도를 계산합니다. 등각사상은 각도와 조화성을 보존하지만 열유속의 크기까지 보존하지는 않습니다.\n\n리만 사상 정리는 비어 있지 않은 단일연결 평면 영역이 복소평면 전체가 아닐 때 단위원판과 일대일 등각대응함을 보장합니다. 변환 함수를 항상 쉽게 계산할 수 있거나, 옮겨진 경계조건도 단순해진다는 뜻은 아닙니다.\n\n문제를 어떻게 풀 것인가에서, 그 문제를 어떤 공간에서 바라볼 것인가로. 복소해석학의 기하학적 관점을 따라갑니다.\n\n#등각사상 #복소해석학 #복소수 #리만사상정리 #라플라스방정식 #수학\n'
 (HERE/'youtube_description.txt').write_text(description,encoding='utf-8')
 shutil.copyfile(HERE/'youtube_description.txt',EXPORT/'conformal_mapping_youtube_description.txt')
 return len(cues)

def main():
 HERE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:chapters=list(pool.map(pair,range(8)))
 # Isolate the already-paired pictures so AAC priming timestamps cannot offset
 # the concat demuxer's video timeline by 1024/48000 seconds.
 join_dir=ROOT/'media/conformal_mapping_full_00_07';join_dir.mkdir(parents=True,exist_ok=True)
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
 final=EXPORT/'conformal_mapping_full_00_07_longform.mp4';temp=final.with_name(final.stem+'.building.mp4')
 inputs=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for c in chapters:inputs+=['-i',c['audio']]
 filters=[]
 for j,c in enumerate(chapters):
  filters.append(f'[{j+2}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={c["frames"]*1600},asetpts=PTS-STARTPTS[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(8))+'concat=n=8:v=0:a=1[voice]')
 # Picture is joined from the eight voiced chapter files. Encode the original
 # voices once for the final soundtrack to avoid AAC splice padding and extra loss.
 run(inputs+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]',
             '-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1',
             '-t',f'{offset/FPS:.9f}','-movflags','+faststart',str(temp)],HERE/'concat.log')
 temp.replace(final)
 result=probe(final);v=next(s for s in result['streams'] if s['codec_type']=='video');a=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',offset)
 assert abs(float(v['duration'])-offset/FPS)<.002
 assert abs(float(a['duration'])-offset/FPS)<.025
 assert len(result['chapters'])==8
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],HERE/'decode_check.log')
 assert not (HERE/'decode_check.log').read_text().strip()
 count=write_delivery(chapters,final,offset/FPS)
 report=dict(output=str(final),chapters=chapters,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,caption_cues=count,full_decode='passed',method='Pair each numbered source without speed changes or voice cuts; hold last picture to preserve complete voice; join normalized voiced pictures and one-pass original soundtrack with exact 48k sample boundaries.')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.3f}s; {offset} frames; {count} captions; full audio/video decode passed',flush=True)

if __name__=='__main__':main()

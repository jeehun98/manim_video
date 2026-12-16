"""Pair numbered originals, preserve complete voice tracks, then assemble one longform."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EXPORT=ROOT/'exports'
FPS=30
RATE=48000
TITLES=['노이즈는 어떻게 이미지가 되는가?', '확률분포와 확률밀도의 기울기', '로그 확률밀도와 스코어', '기울기를 따라가는 것만으로 충분할까?', '노이즈를 이용한 확률분포의 변환', '노이즈 수준과 스코어 벡터장', '노이즈를 예측하는 학습 문제', '조건부 기댓값과 노이즈 예측', '노이즈 예측에서 스코어 함수로', '확산 과정을 역전시키는 수학', '확률분포에서 새로운 표본 생성하기', '이미지 생성과 고차원 확률공간']
TITLE='노이즈는 어떻게 이미지가 되는가? | 확률분포의 기울기와 확산 모델의 수학'
VIDEOS=[f'score_diffusion_{i:02}_long.mp4' for i in range(12)]
DESCRIPTION_INTRO='무작위 잡음은 어떻게 하나의 이미지가 될까요?\n확률밀도함수를 직접 알지 못해도, 데이터가 분포하는 방향을 배울 수 있을까요?\n\n두 군집으로 이루어진 간단한 데이터에서 출발해 확산 모델의 수학을 따라갑니다. 확률밀도의 기울기와 로그밀도의 기울기가 어떻게 다른지, 노이즈를 예측하는 학습이 왜 조건부 기댓값을 추정하는지 살펴봅니다. 이어 그 예측값에 스코어가 담기는 이유를 유도하고, 시간에 따라 달라지는 벡터장으로 새로운 표본을 생성합니다.\n\n실제로 학습한 작은 신경망이 새로운 난수에서 두 군집을 만들어내는 실험을 거쳐, 이미지 한 장을 786,432개의 좌표를 가진 점으로 바라보는 고차원 관점까지 연결합니다.'
DESCRIPTION_END='주요 내용\n• 확률분포, 확률밀도와 로그밀도의 기울기\n• 스코어 상승 운동이 분포 재현에 충분하지 않은 이유\n• 가우시안 노이즈와 시간별 분포의 변화\n• 평균제곱오차, 조건부 기댓값과 최적 노이즈 예측\n• 노이즈 예측에서 스코어를 얻는 수학적 관계\n• 역방향 SDE와 확률 흐름 ODE의 차이\n• 실제 신경망 학습과 두 군집의 표본 생성\n• 픽셀 공간과 잠재공간에서 바라보는 이미지 생성\n\n실험과 시각화 안내\n9장의 비교는 해석적으로 계산한 정확한 스코어를 이용한 수치 실험입니다. 10장은 24,000개의 2차원 데이터로 노이즈 예측 신경망을 실제로 학습하고, 새로운 표준정규 난수 6,000개에서 출발해 생성한 결과입니다. 유한한 표본, 학습 오차와 수치 적분 오차로 목표 분포와 차이가 남습니다.\n11장의 이미지 전환과 고차원 공간 표현은 설명용 개념도이며, 실제 고해상도 이미지 생성 모델을 실행한 결과는 아닙니다. 이미지 한 장은 공간 위의 한 점에 해당하고, 여러 이미지가 분포를 이룹니다. 새로운 난수에서 출발한다는 사실만으로 학습 데이터의 암기가 배제되지는 않습니다.\n\n참고 자료\nSong et al., Score-Based Generative Modeling through Stochastic Differential Equations\nhttps://arxiv.org/abs/2011.13456\nHo et al., Denoising Diffusion Probabilistic Models\nhttps://arxiv.org/abs/2006.11239\nRombach et al., High-Resolution Image Synthesis with Latent Diffusion Models\nhttps://arxiv.org/abs/2112.10752\n\n#확산모델 #스코어 #생성형AI #확률분포 #딥러닝 #수학'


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
 video=EXPORT/VIDEOS[i];audio=EXPORT/f'확률분포기울기_{i}.mp3'
 assert video.is_file() and audio.is_file(),(video,audio)
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1')
 original_frames=int(v['nb_frames']);nominal=original_frames/FPS;ad=float(ap['format']['duration'])
 assert nominal==[53,71,86,76,74,60,69,97,98,110,76,105][i],(i,video,nominal)
 assert 0<=ad-nominal<1.1,(i,ad,nominal)
 frames=math.ceil(max(nominal,ad)*FPS-1e-8);duration=frames/FPS
 out=EXPORT/f'score_diffusion_{i:02}_voiced.mp4'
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
 print(f'PAIRED {i}/11: {duration:.3f}s; last-frame hold {duration-nominal:.3f}s',flush=True)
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
 description=TITLE+'\n\n'+DESCRIPTION_INTRO+'\n\n챕터\n'+'\n'.join(yt(c['start_seconds'])+' '+c['title'] for c in chapters)+'\n\n'+DESCRIPTION_END+'\n'
 (HERE/'youtube_description.txt').write_text(description,encoding='utf-8')
 shutil.copyfile(HERE/'youtube_description.txt',EXPORT/'score_diffusion_youtube_description.txt')
 return len(cues)

def main():
 HERE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:chapters=list(pool.map(pair,range(12)))
 # Isolate the already-paired pictures so AAC priming timestamps cannot offset
 # the concat demuxer's video timeline by 1024/48000 seconds.
 join_dir=ROOT/'media/score_diffusion_full_00_11';join_dir.mkdir(parents=True,exist_ok=True)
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
 final=EXPORT/'score_diffusion_full_00_11_longform.mp4';temp=final.with_name(final.stem+'.building.mp4')
 inputs=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for c in chapters:inputs+=['-i',c['audio']]
 filters=[]
 for j,c in enumerate(chapters):
  filters.append(f'[{j+2}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={c["frames"]*1600},asetpts=PTS-STARTPTS[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(12))+'concat=n=12:v=0:a=1[voice]')
 # Picture is joined from the twelve voiced chapter files. Encode the original
 # voices once for the final soundtrack to avoid AAC splice padding and extra loss.
 run(inputs+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]',
             '-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','192k','-ar',str(RATE),'-ac','1',
             '-t',f'{offset/FPS:.9f}','-movflags','+faststart',str(temp)],HERE/'concat.log')
 temp.replace(final)
 result=probe(final);v=next(s for s in result['streams'] if s['codec_type']=='video');a=next(s for s in result['streams'] if s['codec_type']=='audio')
 assert (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',offset)
 assert abs(float(v['duration'])-offset/FPS)<.002
 assert abs(float(a['duration'])-offset/FPS)<.025
 assert len(result['chapters'])==12
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],HERE/'decode_check.log')
 assert not (HERE/'decode_check.log').read_text().strip()
 count=write_delivery(chapters,final,offset/FPS)
 report=dict(output=str(final),chapters=chapters,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,caption_cues=count,full_decode='passed',method='Pair each numbered source without speed changes or voice cuts; hold last picture to preserve complete voice; join normalized voiced pictures and one-pass original soundtrack with exact 48k sample boundaries.')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.3f}s; {offset} frames; {count} captions; full audio/video decode passed',flush=True)

if __name__=='__main__':main()

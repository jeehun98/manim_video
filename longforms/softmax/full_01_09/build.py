"""Pair numbered originals, preserve complete voice tracks, then assemble one longform."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
EXPORT=ROOT/'exports'
FPS=30
RATE=48000
TITLES=['왜 지수함수로 확률을 만들까?', '점수의 차이를 확률의 비율로', '불확실성을 나타내는 엔트로피', '확률분포를 선택하는 최적화', '물리학의 열평형과 볼츠만 분포', '온도가 확률분포를 바꾸는 방식', '최적값과 LogSumExp의 미분', '확률분포를 학습한다는 것', '인공지능과 물리학에서 발견한 공통 구조']
TITLE='왜 소프트맥스는 지수함수를 사용할까? | 확률·최적화·물리학·신경망 학습의 연결'
VIDEOS=[f'softmax_{i:02}_long.mp4' for i in range(1,10)]
DESCRIPTION_INTRO='인공지능은 왜 점수를 확률로 바꿀 때 지수함수를 사용할까요?\n\n세 후보의 점수 3, 2, 1에서 출발해 소프트맥스에 담긴 수학을 따라갑니다. 점수의 차이가 확률의 비율로 바뀌는 대수적 관계, 높은 점수와 엔트로피 사이의 균형을 찾는 최적화, 물리학의 열평형에서 나타나는 볼츠만 분포가 하나의 구조로 연결됩니다.\n\n이어 최적값을 나타내는 LogSumExp를 미분하면 소프트맥스가 나오는 이유와, 교차 엔트로피의 기울기 p − q가 신경망의 학습으로 이어지는 과정을 살펴봅니다. 소프트맥스를 계산 공식에서 확률분포를 선택하는 최적화 문제의 답으로 바라보는 영상입니다.'
DESCRIPTION_END='주요 내용\n• 점수의 공통 이동과 확률 비율의 불변성\n• 점수 차이와 로그 확률 비율의 관계\n• 엔트로피와 기대 점수의 균형\n• 볼츠만 분포와 자유에너지\n• 온도에 따른 확률분포의 변화\n• LogSumExp와 소프트맥스의 미분 관계\n• 교차 엔트로피와 학습 기울기 p − q\n\n영상 속 수학\np_i = exp(s_i/T) / Σ_j exp(s_j/T)\nlog(p_i/p_j) = (s_i − s_j)/T\np* = argmax_p {Σ_i p_i s_i + T H(p)}\nF_T(s) = T log Σ_i exp(s_i/T), ∇F_T(s) = p*\nT = 1에서 교차 엔트로피의 점수 기울기: ∇L = p − q\n\n8장의 점수 갱신은 세 점수를 직접 바꾸는 설명용 모형입니다. 실제 신경망에서는 이 기울기를 역전파하여 점수를 만들어 내는 내부 파라미터를 갱신합니다.\n\n#소프트맥스 #인공지능 #딥러닝 #엔트로피 #통계역학 #최적화 #수학'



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
 video=EXPORT/VIDEOS[i];audio=EXPORT/f'소프트맥스_{i+1}.mp3'
 assert video.is_file() and audio.is_file(),(video,audio)
 vp=probe(video);ap=probe(audio);v=next(s for s in vp['streams'] if s['codec_type']=='video')
 assert (v['width'],v['height'],v['r_frame_rate'])==(1920,1080,'30/1')
 original_frames=int(v['nb_frames']);nominal=original_frames/FPS;ad=float(ap['format']['duration'])
 assert nominal==[83,79,67,139,79,74,105,116,37][i],(i,video,nominal)
 assert 0<=ad-nominal<1.1,(i,ad,nominal)
 frames=math.ceil(max(nominal,ad)*FPS-1e-8);duration=frames/FPS
 out=EXPORT/f'softmax_{i+1:02}_voiced.mp4'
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
 print(f'PAIRED {i+1}/9: {duration:.3f}s; last-frame hold {duration-nominal:.3f}s',flush=True)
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
 shutil.copyfile(HERE/'youtube_description.txt',EXPORT/'softmax_youtube_description.txt')
 return len(cues)

def main():
 HERE.mkdir(parents=True,exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:chapters=list(pool.map(pair,range(9)))
 # Isolate the already-paired pictures so AAC priming timestamps cannot offset
 # the concat demuxer's video timeline by 1024/48000 seconds.
 join_dir=ROOT/'media/softmax_full_01_09';join_dir.mkdir(parents=True,exist_ok=True)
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
 final=EXPORT/'softmax_full_01_09_longform.mp4';temp=final.with_name(final.stem+'.building.mp4')
 inputs=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for c in chapters:inputs+=['-i',c['audio']]
 filters=[]
 for j,c in enumerate(chapters):
  filters.append(f'[{j+2}:a:0]aresample={RATE},aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={c["frames"]*1600},asetpts=PTS-STARTPTS[a{j}]')
 filters.append(''.join(f'[a{j}]' for j in range(9))+'concat=n=9:v=0:a=1[voice]')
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
 assert len(result['chapters'])==9
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],HERE/'decode_check.log')
 assert not (HERE/'decode_check.log').read_text().strip()
 count=write_delivery(chapters,final,offset/FPS)
 report=dict(output=str(final),chapters=chapters,duration_seconds=offset/FPS,video_frames=offset,video=v,audio=a,caption_cues=count,full_decode='passed',method='Pair each numbered source without speed changes or voice cuts; hold last picture to preserve complete voice; join normalized voiced pictures and one-pass original soundtrack with exact 48k sample boundaries.')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'COMPLETE {final}\nDURATION {offset/FPS:.3f}s; {offset} frames; {count} captions; full audio/video decode passed',flush=True)

if __name__=='__main__':main()

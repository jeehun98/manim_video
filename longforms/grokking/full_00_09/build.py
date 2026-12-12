"""Pair original numbered narration, preserve tails, and assemble the complete Grokking film."""
from pathlib import Path
import concurrent.futures,hashlib,json,math,subprocess,shutil
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];EXPORT=ROOT/'exports';FPS=30;RATE=48000
TITLES=['인공지능은 수학 공식을 발견할 수 있을까?','계산 방법 없이 계산을 학습시키기','정답을 암기하던 인공지능의 변화','신경망 내부에서 발견된 원형 구조','덧셈을 회전으로 바꾸는 수학','삼각함수로 구현된 계산 회로','푸리에 성분으로 정답을 찾아내기','일반화 이전부터 형성되는 계산 구조','암기보다 규칙을 선호하게 만드는 조건','인공지능이 수학을 발견한다는 것']
# First scene of every logical chapter, as implemented by the four source renderers.
CHAPTERS=[(0,'01'),(0,'06'),(0,'16'),(1,'23'),(1,'31'),(1,'43'),(2,'53'),(2,'71'),(3,'83'),(3,'94')]
def probe(p):return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_chapters','-show_format','-of','json',str(p)]))
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(args,name):
 with (HERE/(name+'.log')).open('w',encoding='utf-8') as f:subprocess.run(['ffmpeg','-hide_banner','-loglevel','warning','-nostdin',*args],stdout=f,stderr=f,check=True)
def pair(i):
 video=EXPORT/f'grokking_part_{i+1:02}_long.mp4';audio=EXPORT/f'인공지능공식_{i}.mp3';vp=probe(video);ap=probe(audio)
 v=next(s for s in vp['streams'] if s['codec_type']=='video');nominal=int(v['nb_frames'])/FPS;ad=float(ap['format']['duration']);assert (v['width'],v['height'],v['avg_frame_rate'])==(1920,1080,'30/1');assert 0<=ad-nominal<1.1
 frames=math.ceil(max(ad,nominal)*FPS-1e-8);duration=frames/FPS;output=EXPORT/f'grokking_part_{i+1:02}_voiced.mp4';hashes=dict(video=digest(video),audio=digest(audio));signature=digest(Path(__file__))+'-'+json.dumps(hashes,sort_keys=True);stamp=HERE/f'pair_{i}.signature'
 if not output.exists() or not stamp.exists() or stamp.read_text()!=signature:
  tmp=output.with_suffix('.building.mp4')
  run(['-y','-i',str(video),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-vf',f'fps=30,tpad=stop_mode=clone:stop_duration={duration-nominal+1:.9f}','-frames:v',str(frames),'-af',f'aresample=48000,apad,atrim=end_sample={frames*1600},asetpts=PTS-STARTPTS','-t',f'{duration:.9f}','-c:v','h264_nvenc','-preset','p2','-rc','vbr','-cq','18','-b:v','0','-pix_fmt','yuv420p','-r','30','-g','30','-video_track_timescale','60000','-c:a','aac','-b:a','192k','-ar','48000','-ac','1','-movflags','+faststart',str(tmp)],f'pair_{i}')
  tmp.replace(output);stamp.write_text(signature)
 r=probe(output);v=next(s for s in r['streams'] if s['codec_type']=='video');a=next(s for s in r['streams'] if s['codec_type']=='audio');assert int(v['nb_frames'])==frames;assert abs(float(v['duration'])-duration)<.002;assert abs(float(a['duration'])-duration)<.025
 print(f'PAIRED {i}: {duration:.3f}s; hold {duration-nominal:.3f}s',flush=True)
 return dict(number=i,source_video=str(video),audio=str(audio),output=str(output),source_hashes=hashes,original_duration=nominal,audio_duration=ad,frames=frames,duration=duration,hold_seconds=duration-nominal)
def stamp(t):
 n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def main():
 with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:parts=list(pool.map(pair,range(4)))
 media=ROOT/'media/grokking_full_00_09';media.mkdir(parents=True,exist_ok=True);offset=0;timings=[]
 for p in parts:
  p['start_seconds']=offset/FPS;offset+=p['frames'];timings.append(json.loads((HERE.parent/f"part_{p['number']+1:02}/timing.json").read_text(encoding='utf-8')))
  picture=media/f"picture_{p['number']}.mp4";run(['-y','-i',p['output'],'-map','0:v:0','-an','-c:v','copy',str(picture)],f"picture_{p['number']}");p['picture']=str(picture)
 total=offset/FPS;chapters=[]
 for title,(i,scene) in zip(TITLES,CHAPTERS):
  start=parts[i]['start_seconds']+next(s['start'] for s in timings[i]['scenes'] if s['id']==scene);chapters.append(dict(title=title,start_seconds=start,start_frame=round(start*FPS)))
 meta=[';FFMETADATA1','title=인공지능은 수학 공식을 발견할 수 있을까? — Grokking']
 for i,c in enumerate(chapters):
  end=chapters[i+1]['start_frame'] if i+1<len(chapters) else offset
  meta+=['[CHAPTER]','TIMEBASE=1/30',f"START={c['start_frame']}",f'END={end}',f"title={c['title']}"]
 metadata=HERE/'chapters.ffmetadata';metadata.write_text('\n'.join(meta)+'\n',encoding='utf-8');manifest=HERE/'concat.txt';manifest.write_text(''.join("file '"+Path(p['picture']).as_posix()+"'\nduration "+format(p['duration'],'.12f')+'\n' for p in parts),encoding='utf-8')
 args=['-y','-f','concat','-safe','0','-i',str(manifest),'-i',str(metadata)]
 for p in parts:args+=['-i',p['audio']]
 filters=[f'[{i+2}:a:0]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=mono,apad,atrim=end_sample={p["frames"]*1600},asetpts=PTS-STARTPTS[a{i}]' for i,p in enumerate(parts)];filters+=['[a0][a1][a2][a3]concat=n=4:v=0:a=1[voice]']
 final=EXPORT/'grokking_full_00_09_longform.mp4';tmp=final.with_suffix('.building.mp4')
 run(args+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[voice]','-map_metadata','1','-map_chapters','1','-c:v','copy','-c:a','aac','-b:a','192k','-ar','48000','-ac','1','-t',f'{total:.9f}','-movflags','+faststart',str(tmp)],'concat');tmp.replace(final)
 result=probe(final);v=next(s for s in result['streams'] if s['codec_type']=='video');a=next(s for s in result['streams'] if s['codec_type']=='audio');assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',offset);assert abs(float(v['duration'])-total)<.002;assert abs(float(a['duration'])-total)<.025;assert len(result['chapters'])==10
 for actual,c in zip(result['chapters'],chapters):assert abs(float(actual['start_time'])-c['start_seconds'])<.001
 cues=[]
 for p,d in zip(parts,timings):
  local=[]
  for j,r in enumerate(d['sentences']):
   end=p['duration'] if j==len(d['sentences'])-1 else r['end'];local.append((r['start'],end,r['text']));cues.append((p['start_seconds']+r['start'],p['start_seconds']+end,r['text']))
  Path(p['output']).with_suffix('.srt').write_text('\n\n'.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{s}' for j,(a,b,s) in enumerate(local,1))+'\n',encoding='utf-8')
 assert all(abs(a[1]-b[0])<1e-6 for a,b in zip(cues,cues[1:]));assert abs(cues[-1][1]-total)<1e-6
 final.with_suffix('.srt').write_text('\n\n'.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{s}' for j,(a,b,s) in enumerate(cues,1))+'\n',encoding='utf-8')
 lines=[f"{int(c['start_seconds'])//60:02}:{int(c['start_seconds'])%60:02} {c['title']}" for c in chapters]
 description='인공지능은 수학 공식을 발견할 수 있을까?\n\n문제와 정답만 알려준 신경망 안에서 원형 표현, 삼각함수, 푸리에 계산 구조가 나타납니다. 나머지 덧셈을 학습하는 신경망을 따라가며, 암기 이후에 일반화가 일어나는 Grokking과 그 내부의 점진적인 변화를 살펴봅니다.\n\n구간 안내\n'+'\n'.join(lines)+'\n\n영상의 12진 나머지 덧셈과 학습 곡선은 원리를 설명하기 위한 예시·개념도입니다. 연구의 실제 설정과 구분해 설명하며, 이미 알려진 수학적 구조가 학습된 계산 안에서 나타난다는 의미로 다룹니다.\n\n참고 연구\nNanda et al., Progress measures for grokking via mechanistic interpretability\nhttps://arxiv.org/abs/2301.05217\n\n#인공지능 #Grokking #딥러닝 #푸리에변환 #수학\n'
 (HERE/'youtube_description.txt').write_text(description,encoding='utf-8');(EXPORT/'grokking_youtube_description.txt').write_text(description,encoding='utf-8');(HERE/'youtube_chapters.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
 run(['-v','error','-i',str(final),'-map','0:v:0','-map','0:a:0','-f','null','-'],'decode_check');assert not (HERE/'decode_check.log').read_text().strip()
 report=dict(output=str(final),output_sha256=digest(final),duration_seconds=total,video_frames=offset,resolution=[1920,1080],fps=30,audio_codec=a['codec_name'],audio_sample_rate=a['sample_rate'],parts=parts,chapters=chapters,caption_cues=len(cues),caption_continuity=True,complete_audio_preserved=True,full_decode='passed')
 (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8');print(f'COMPLETE {final}\n{total:.3f}s; {offset} frames; {len(cues)} captions\n'+'\n'.join(lines),flush=True)
if __name__=='__main__':main()

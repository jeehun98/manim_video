"""Assemble chapters 0–9 with their complete narration, retaining all original frames."""
from pathlib import Path
import json,subprocess,math,hashlib,sys
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
OUT=ROOT/'exports'
WORK=ROOT/'media/inner_product_full'
WORK.mkdir(parents=True,exist_ok=True)
FPS=30;SR=48000
def run(args):
 subprocess.run(args,check=True)
def probe(path):
 return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def clock(t):
 n=int(t);return f'{n//3600}:{n//60%60:02}:{n%60:02}' if n>=3600 else f'{n//60:02}:{n%60:02}'
def srt_time(t):
 n=round(t*1000);return f'{n//3600000:02}:{n//60000%60:02}:{n//1000%60:02},{n%1000:03}'
def main():
 titles=['내적에서 시작하는 수학적 질문','내적과 공간의 기하학적 구조','함수를 벡터로 바라보기','내적을 이용한 정보의 분해와 추출','무한차원 공간과 힐베르트 공간','확률변수의 기하학적 구조','복소수 공간에서의 내적','양자 상태의 분해와 측정','연산자와 물리량의 기댓값','내적에서 발견한 공통 구조']
 rows=[];offset_frames=0;captions=[]
 for i in range(10):
  video=OUT/f'inner_product_{i:02}_long.mp4';audio=OUT/f'내적_{i}.mp3'
  vp=probe(video);vs=vp['streams'][0]
  assert (vs['width'],vs['height'],vs['avg_frame_rate'])==(1920,1080,'30/1')
  pcm=WORK/f'{i:02}_narration.wav'
  run(['ffmpeg','-v','error','-y','-i',str(audio),'-ar',str(SR),'-ac','2','-c:a','pcm_s16le',str(pcm)])
  import wave
  with wave.open(str(pcm),'rb') as wav:audio_samples=wav.getnframes()
  frames=max(int(vs['nb_frames']),math.ceil(audio_samples*FPS/SR))
  duration=frames/FPS;start=offset_frames/FPS;offset_frames+=frames
  voiced=OUT/f'inner_product_{i:02}_voiced.mp4'
  signature=hashlib.sha256((sha(video)+sha(audio)+str(frames)+'assemble-v1').encode()).hexdigest()
  marker=WORK/f'{i:02}_cache.json'
  if not voiced.exists() or not marker.exists() or json.loads(marker.read_text()).get('signature')!=signature:
   print(f'Mux chapter {i}: {duration:.3f}s, hold {(frames-int(vs["nb_frames"]))/FPS:.3f}s',flush=True)
   run(['ffmpeg','-v','error','-y','-i',str(video),'-i',str(pcm),
        '-map','0:v:0','-map','1:a:0','-vf',f'tpad=stop_mode=clone:stop_duration=2,trim=end_frame={frames},setpts=N/(30*TB)',
        '-af',f'apad,atrim=end_sample={frames*1600},asetpts=N/SR/TB',
        '-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-r','30',
        '-c:a','aac','-b:a','192k','-ar',str(SR),'-movflags','+faststart',str(voiced)])
   marker.write_text(json.dumps(dict(signature=signature)))
  info=probe(voiced);v=next(s for s in info['streams'] if s['codec_type']=='video')
  assert int(v['nb_frames'])==frames and len(info['streams'])==2
  padded=WORK/f'{i:02}_padded.wav'
  run(['ffmpeg','-v','error','-y','-i',str(pcm),'-af',f'apad,atrim=end_sample={frames*1600},asetpts=N/SR/TB','-c:a','pcm_s16le',str(padded)])
  data=json.loads((HERE/f'chapter_{i:02}/timing.json').read_text(encoding='utf-8'))
  cards=[]
  for s in data['sentences']:
   for j,card in enumerate(s['cards']):
    a=s['start']+(s['end']-s['start'])*j/len(s['cards'])
    b=s['start']+(s['end']-s['start'])*(j+1)/len(s['cards'])
    cards.append([a,b,card])
  cards[-1][1]=duration
  local=[]
  for a,b,card in cards:
   captions.append(f'{len(captions)+1}\n{srt_time(start+a)} --> {srt_time(start+b)}\n{card}\n')
   local.append(f'{len(local)+1}\n{srt_time(a)} --> {srt_time(b)}\n{card}\n')
  voiced.with_suffix('.srt').write_text('\n'.join(local),encoding='utf-8')
  rows.append(dict(chapter=i,title=titles[i],start=start,end=offset_frames/FPS,frames=frames,original_frames=int(vs['nb_frames']),audio_samples=audio_samples,hold_seconds=(frames-int(vs['nb_frames']))/FPS,video=str(video),audio=str(audio),voiced=str(voiced),padded=str(padded),video_sha256=sha(video),audio_sha256=sha(audio)))
 def manifest(name,paths):
  f=WORK/name;f.write_text(''.join(f"file '{Path(p).as_posix()}'\n" for p in paths),encoding='utf-8');return f
 vm=manifest('video_concat.txt',[r['voiced'] for r in rows]);am=manifest('audio_concat.txt',[r['padded'] for r in rows])
 fullvideo=WORK/'full_video.mp4';fullaudio=WORK/'full_audio.wav'
 run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(vm),'-map','0:v:0','-an','-c:v','copy',str(fullvideo)])
 run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(am),'-c:a','pcm_s16le',str(fullaudio)])
 meta=WORK/'chapters.ffmetadata'
 meta.write_text(';FFMETADATA1\ntitle=내적이라는 연산에서 발견하는 수학적 세계\n'+''.join(f"[CHAPTER]\nTIMEBASE=1/30\nSTART={round(r['start']*30)}\nEND={round(r['end']*30)}\ntitle={r['title']}\n" for r in rows),encoding='utf-8')
 output=OUT/'inner_product_full.mp4'
 run(['ffmpeg','-v','error','-y','-i',str(fullvideo),'-i',str(fullaudio),'-i',str(meta),'-map','0:v:0','-map','1:a:0','-map_metadata','2','-map_chapters','2','-c:v','copy','-c:a','aac','-b:a','192k','-ar',str(SR),'-movflags','+faststart',str(output)])
 output.with_suffix('.srt').write_text('\n'.join(captions),encoding='utf-8')
 description='내적이라는 익숙한 연산은 어떻게 함수, 확률변수, 양자 상태를 연결할까요?\n좌표별 곱의 합에서 출발해 직교성, 정사영, 성분 추출이라는 공통 구조를 따라갑니다.\n\n'+ '\n'.join(f"{clock(r['start'])} {r['title']}" for r in rows)+'\n\n벡터와 함수의 내적, 푸리에 성분 추출, 힐베르트 공간, 조건부 기댓값, 양자 측정 확률과 물리량의 기댓값을 하나의 기하학적 관점에서 살펴봅니다.\n'
 (OUT/'inner_product_youtube_description.txt').write_text(description,encoding='utf-8')
 report=dict(output=str(output),duration=offset_frames/FPS,frames=offset_frames,resolution=[1920,1080],fps=30,sample_rate=SR,caption_cards=len(captions),chapters=rows)
 (HERE/'assembly_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'Assembled {output}, {offset_frames/FPS:.3f}s',flush=True)
if __name__=='__main__':main()

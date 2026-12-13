from pathlib import Path
import subprocess as sp
import json
import math
import numpy as np

here = Path(__file__).resolve().parent
root = here.parents[2]
out = root / 'exports'
work = root / 'media/tensor_geometry_full'
work.mkdir(exist_ok=True)
titles = ['한 비트를 세 점이 공유하면 비용은 얼마일까?', '랭크의 기하평균이 실패하는 이유', '텐서 대수와 평균 폭을 잇는 존재 정리', '삼각형으로 행렬 곱셈의 하한 구하기', '계산의 기하학에서 수의 기하학으로']

def ff(*args):
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-y',*args],check=True)

def audio(path):
    return np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',path,'-map','0:a:0','-ar','44100','-ac','1','-f','f32le','-']),dtype='f')

def verify(path,frames,reference):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    v,a=data['streams'][:2]
    assert (v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==(1920,1080,'30/1',frames)
    assert a['codec_name']=='aac' and abs(float(a['duration'])-frames/30)<.03
    ff('-i',path,'-f','null','-')
    decoded=audio(path)[:len(reference)]
    assert len(decoded)==len(reference)
    for start in range(0,len(reference),441000):
        x=reference[start:start+441000]
        y=decoded[start:start+441000]
        if np.max(abs(x))>.01:
            assert np.corrcoef(x,y)[0,1]>.97, (path,start)
    print(path.name,frames,flush=True)

def stamp(frames):
    seconds,ms=divmod(round(frames*1000/30),1000)
    return f'00:{seconds//60:02}:{seconds%60:02},{ms:03}'

def subtitles(path,rows):
    assert all(a[1]==b[0] for a,b in zip(rows,rows[1:]))
    path.write_text(''.join(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n\n' for i,(a,b,text) in enumerate(rows,1)),encoding='utf8')

total=0
cues=[]
tracks=[]
clips=[]
chapters=[]
meta=';FFMETADATA1\n'
for i,title in enumerate(titles,1):
    base=f'tensor_geometry_{i:02}'
    src=out/f'{base}_long.mp4'
    mp3=out/f'ai수학_{i}.mp3'
    timing=json.loads((here.parent/f'chapter_{i:02}/timing.json').read_text(encoding='utf8'))
    samples=audio(mp3)
    frames=max(timing['duration']*30,math.ceil(len(samples)/1470))
    track=np.pad(samples,(0,frames*1470-len(samples)))
    tracks.append(track)
    clip=out/f'{base}_voiced.mp4'
    tmp=work/clip.name
    ff('-i',src,'-i',mp3,'-vf',f"tpad=stop_mode=clone:stop={frames-timing['duration']*30}",
       '-af',f'apad=whole_len={len(track)}','-c:v','libx264','-preset','veryfast','-crf','15',
       '-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',tmp)
    verify(tmp,frames,track)
    tmp.replace(clip)
    clips.append(clip)
    rows=[(s['start']*30,s['end']*30,s['text']) for s in timing['sentences']]
    rows[-1]=(rows[-1][0],frames,rows[-1][2])
    subtitles(clip.with_suffix('.srt'),rows)
    cues.extend((a+total,b+total,text) for a,b,text in rows)
    sec=round(total/30)
    chapters.append(f'{sec//60:02}:{sec%60:02} {title}')
    meta+=f'[CHAPTER]\nTIMEBASE=1/30\nSTART={total}\nEND={total+frames}\ntitle={title}\n'
    total+=frames

manifest=work/'clips.txt'
manifest.write_text(''.join(f"file '{p.as_posix()}'\nduration {len(t)/44100:.9f}\n" for p,t in zip(clips,tracks)),encoding='utf8')
pcm=np.concatenate(tracks)
pcm.tofile(work/'audio.f32')
(work/'meta.txt').write_text(meta,encoding='utf8')
full=out/'tensor_geometry_full_01_05.mp4'
tmp=work/full.name
ff('-f','concat','-safe','0','-i',manifest,'-f','f32le','-ar','44100','-ac','1','-i',work/'audio.f32',
   '-f','ffmetadata','-i',work/'meta.txt','-map','0:v','-map','1:a','-map_chapters','2',
   '-c:v','copy','-c:a','aac','-b:a','160k','-movflags','+faststart',tmp)
verify(tmp,total,pcm)
tmp.replace(full)
subtitles(full.with_suffix('.srt'),cues)
(here/'youtube_chapters.txt').write_text('\n'.join(chapters)+'\n',encoding='utf8')

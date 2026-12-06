"""Render and verify the independently replaceable landscape clips."""
import ast
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = json.loads((HERE / 'timing.json').read_text(encoding='utf-8'))
FPS = 30


def verify(path, seconds, dimensions):
    result = json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)]))
    video, = result['streams']
    assert video['codec_type'] == 'video', path
    assert (video['width'], video['height']) == dimensions, path
    assert video['avg_frame_rate'] == f'{FPS}/1', path
    assert int(video['nb_frames']) == seconds * FPS, path
    assert abs(float(result['format']['duration']) - seconds) < .017, path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('--scenes', help='Comma-separated independent scene IDs')
    parser.add_argument('--scene', choices=[s['id'] for s in DATA['scenes']])
    args = parser.parse_args()
    mode = 'preview' if args.preview else 'final'
    dimensions = (640, 360) if args.preview else (1920, 1080)
    media = ROOT / 'media/geometry_statistics_05' / mode
    media.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, QCS_LAYOUT='shorts', QCS_PREVIEW=str(int(args.preview)),
               QCS_AUDIT_DIR=str(media / 'audit'), PYTHONIOENCODING='utf-8')
    dependency_bytes = b''.join(f.read_bytes() for f in [HERE/'build.py',HERE.parent/'chapter_00/scene.py',HERE.parent/'chapter_01/scene.py',HERE.parent/'chapter_02/scene.py'])
    clips = []
    for shot in DATA['scenes']:
        tree = ast.parse((HERE / 'scene.py').read_text(encoding='utf-8-sig'))
        if (args.scene and shot['id'] != args.scene) or (args.scenes and shot['id'] not in args.scenes.split(',')):
            continue
        name = shot['class']
        relevant = ast.Module(body=[n for n in tree.body if not isinstance(n, ast.ClassDef) or not n.name.startswith('Shot') or n.name == name], type_ignores=[])
        for node in relevant.body:
            if isinstance(node, ast.ClassDef) and node.name == 'IntroScene':
                node.body = [m for m in node.body if not isinstance(m, ast.FunctionDef) or not (m.name.startswith('s') and m.name[1:].isdigit()) or m.name == 's'+shot['id']]
        scene_data = dict(scene=shot, sentences=[r for r in DATA['sentences'] if r['start'] < shot['end'] and r['end'] > shot['start']])
        digest = hashlib.sha256(dependency_bytes + ast.dump(relevant).encode() + json.dumps(scene_data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()
        cache = media / digest / name
        cache.mkdir(parents=True, exist_ok=True)
        clip = cache / f'{name}.mp4'
        duration = shot['end'] - shot['start']
        if not clip.exists():
            print(f'Render {mode} {name}', flush=True)
            log = cache / 'render.log'
            with log.open('w', encoding='utf-8') as stream:
                result = subprocess.run(
                    [sys.executable, '-m', 'manim', 'render', str(HERE / 'scene.py'), name,
                     '--media_dir', str(cache), '--disable_caching', '--verbosity', 'WARNING',
                     '--progress_bar', 'none'], cwd=ROOT, env=env, stdout=stream, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(log.read_text(encoding='utf-8')[-3000:])
            rendered, = (cache / 'videos').rglob(f'{name}.mp4')
            # Manim partial clips can accumulate sub-frame timestamp offsets.
            # Preserve every frame and assign exact 30fps timestamps.
            subprocess.run(['ffmpeg','-v','error','-y','-i',str(rendered),
                '-vf','setpts=N/(30*TB)','-r','30','-fps_mode','cfr',
                '-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p',
                '-an','-movflags','+faststart',str(clip)],check=True)
            verify(clip, duration, dimensions)
        verify(clip, duration, dimensions)
        clips.append(clip)
    if args.scene or args.scenes:
        print(*clips, sep="\n")
        return
    manifest = media / 'concat.txt'
    manifest.write_text(''.join(f"file '{clip.as_posix()}'\n" for clip in clips), encoding='utf-8')
    suffix = '_preview' if args.preview else ''
    output = ROOT / 'exports' / f'geometry_statistics_05_long{suffix}.mp4'
    output.parent.mkdir(exist_ok=True)
    temporary = output.with_suffix('.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
                    '-i', str(manifest), '-c', 'copy', '-movflags', '+faststart', str(temporary)], check=True)
    verify(temporary, DATA['duration'], dimensions)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', str(temporary), '-f', 'null', '-'], check=True)
    temporary.replace(output)
    import shutil
    shutil.copyfile(HERE/'captions.srt',output.with_suffix('.srt'))
    import numpy as np
    x=np.array([1.,2,3]);y=np.array([1.,3,2]);u=x-x.mean();v=y-y.mean()
    r=lambda a,b:float(a@b/np.linalg.norm(a)/np.linalg.norm(b))
    assert np.isclose(r(u,v),.5) and np.isclose(r(u,2*v),.5)
    for q in np.linspace(0,1,101):
        a=u*((1-q)+q/np.linalg.norm(u));b=2*v*((1-q)+q/np.linalg.norm(2*v))
        assert np.isclose(r(a,b),.5)
    sx=np.linalg.norm(u)/np.sqrt(2);sy=np.linalg.norm(v)/np.sqrt(2)
    assert np.isclose((u@v/2)/(sx*sy),r(u,v))
    yn=(x-2)**2;vn=yn-yn.mean();assert np.isclose(u@vn,0) and np.isclose(r(u,vn),0)
    x2=np.array([1.,3]);y2=np.array([1.,2]);u2=x2-x2.mean();v2=y2-y2.mean()
    assert np.isclose(r(u2,v2),1) and np.isclose(r(u2,-v2),-1)
    for n in [2,3,5]:
        h=np.eye(n)-np.ones((n,n))/n;assert np.linalg.matrix_rank(h)==n-1
    assert DATA['sentences'][0]['start']==0 and DATA['sentences'][-1]['end']==117
    assert all(a['end']==b['start'] for a,b in zip(DATA['sentences'],DATA['sentences'][1:]))
    captions=[json.loads((media/'audit'/f"{row['id']}.json").read_text(encoding='utf-8')) for row in DATA['scenes']]
    assert all(c['caption_bottom']>-4.4 and c['caption_top']<-2.85 and c['caption_width']<=14.501 for c in captions)
    report=dict(output=str(output),duration=117,frames=3510,dimensions=dimensions,fps=30,audio=False,
                caption_coverage=[0,117],full_decode=True,baseline_correlation=.5,nonlinear_correlation=0.,
                two_observation_correlations=[1.,-1.],normalization_preserves_angle=True,captions=captions,
                sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ['scene.py','build.py','timing.json','captions.srt']})
    (HERE/('verification_preview.json' if args.preview else 'verification.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Verified {output}')


if __name__ == '__main__':
    main()


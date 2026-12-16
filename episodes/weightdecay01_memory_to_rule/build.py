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
ROOT = HERE.parents[1]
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
    dimensions = (360, 640) if args.preview else (1080, 1920)
    media = ROOT / 'media/weightdecay01' / mode
    media.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, GK_PREVIEW=str(int(args.preview)),
               GK_AUDIT=str(media / 'audit'), PYTHONIOENCODING='utf-8')
    dependency_bytes = b''.join(f.read_bytes() for f in [HERE/'build.py',ROOT/'longforms/grokking/part_01/scene.py',ROOT/'longforms/grokking/part_02/scene.py',ROOT/'longforms/grokking/part_03/scene.py',HERE/'model.npz',ROOT/'quantum_series/shared/theme.py'])
    clips = []
    for shot in DATA['scenes']:
        tree = ast.parse((HERE / 'scene.py').read_text(encoding='utf-8-sig'))
        if (args.scene and shot['id'] != args.scene) or (args.scenes and shot['id'] not in args.scenes.split(',')):
            continue
        name = shot['class']
        relevant = ast.Module(body=[n for n in tree.body if not isinstance(n, ast.ClassDef) or not n.name.startswith('Shot') or n.name == name], type_ignores=[])
        for node in relevant.body:
            if isinstance(node, ast.ClassDef) and node.name == 'WeightDecayFilm':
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
    output = ROOT / 'exports' / f'weightdecay01{suffix}.mp4'
    output.parent.mkdir(exist_ok=True)
    temporary = output.with_suffix('.tmp.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0',
                    '-i', str(manifest), '-c', 'copy', '-movflags', '+faststart', str(temporary)], check=True)
    verify(temporary, DATA['duration'], dimensions)
    subprocess.run(['ffmpeg', '-v', 'error', '-i', str(temporary), '-f', 'null', '-'], check=True)
    temporary.replace(output)
    import shutil
    shutil.copyfile(HERE/'captions.srt',output.with_suffix('.srt'))
    audits = [json.loads((media/'audit'/(s['id']+'.json')).read_text(encoding='utf-8')) for s in DATA['scenes']]
    assert sum(round(a['duration']*FPS) for a in audits)==DATA['duration']*FPS
    assert len(DATA['sentences'])==23
    assert DATA['sentences'][0]['start']==0 and DATA['sentences'][-1]['end']==174
    assert all(a['end']==b['start'] for a,b in zip(DATA['sentences'],DATA['sentences'][1:]))
    report=dict(output=str(output),duration=174,frames=5220,resolution=dimensions,fps=FPS,audio=False,scenes=len(audits),sentences=23,caption_continuity=True,caption_and_body_bounds=True,source_sha256=hashlib.sha256((HERE/'scene.py').read_bytes()).hexdigest())
    (HERE/'verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'Verified {output}')


if __name__ == '__main__':
    main()


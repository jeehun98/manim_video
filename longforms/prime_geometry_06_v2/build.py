"""Render the 226-second equivalence and invariants chapter, with frame checks before and after concatenation."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import textwrap

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[1]
TIMING = json.loads((ROOT / "timing.json").read_text(encoding="utf-8"))
STEM = "prime_geometry_06_v2_long"


def verify(path, width, height, frames):
    data = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path),
    ])
    video, = json.loads(data)["streams"]
    assert video["codec_type"] == "video"
    assert (video["width"], video["height"]) == (width, height)
    assert video["avg_frame_rate"] == "60/1", (path, video["avg_frame_rate"])
    assert int(video["nb_frames"]) == frames, (path, video["nb_frames"], frames)
    assert abs(float(video["duration"]) - frames / 60) < 0.0001


def timestamp(seconds):
    return f"{seconds // 3600:02d}:{seconds // 60 % 60:02d}:{seconds % 60:02d},000"


def check_timing(records, duration):
    assert records[0]["start"] == 0 and records[-1]["end"] == duration
    assert all(a["end"] == b["start"] for a, b in zip(records, records[1:]))
    assert all(item["start"] < item["end"] for item in records)


def main(root=ROOT, stem=STEM, dependencies=()):
    timing = json.loads((root / "timing.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", action="store_true")
    parser.add_argument("--scene", type=int, choices=[scene["id"] for scene in timing["scenes"]])
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5))
    args = parser.parse_args()
    width, height = (640, 360) if args.preview else (1920, 1080)
    kind = "preview" if args.preview else "final"
    scenes, captions = timing["scenes"], timing["lines"]
    for records in [scenes, captions]:
        check_timing(records, timing["duration"])
    assert {item["start"] for item in scenes} <= {item["start"] for item in captions}

    media = WORKSPACE / "media" / stem / kind
    media.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    tex = WORKSPACE / ".tools" / "TinyTeX" / "TinyTeX" / "bin" / "windows"
    if tex.is_dir() and shutil.which("latex") is None:
        env["PATH"] = str(tex) + os.pathsep + env["PATH"]
    dependencies = (*dependencies, WORKSPACE / "longforms/prime_geometry_05_v2/scene.py", WORKSPACE / "longforms/prime_geometry_03/scene.py", WORKSPACE / "longforms/prime_geometry_02_v2/scene.py", WORKSPACE / "longforms/prime_geometry_01_v2/scene.py", WORKSPACE / "longforms/prime_geometry_00_01/scene.py", WORKSPACE / "longforms/prime_geometry_00/scene.py", WORKSPACE / "longforms/prime_geometry_01/scene.py", WORKSPACE / "longforms/prime_geometry_02/scene.py")
    paths = {root / "scene.py", root / "timing.json", root / "build.py", Path(__file__), *dependencies}
    sources = b"".join(path.read_bytes() for path in sorted(paths))
    version = subprocess.check_output([sys.executable, "-c", "from importlib.metadata import version; print(version('manim'))"])
    def render(scene):
        index = scene["id"]
        env_scene = dict(env, PRIME_ASSET=f"{kind}_{index:02}")
        name = f"Algebra{index:02d}"
        destination = media / f"{name}.mp4"
        stamp = destination.with_suffix(".sha256")
        digest = hashlib.sha256(sources + version + f"{width}x{height}@60/{name}".encode()).hexdigest()
        frames = (scene["end"] - scene["start"]) * 60
        if not destination.exists() or not stamp.exists() or stamp.read_text() != digest:
            render_dir = media / name
            log = media / f"{name}.log"
            with log.open("w", encoding="utf-8") as handle:
                result = subprocess.run([
                    sys.executable, "-m", "manim", "--resolution", f"{width},{height}", "--fps", "60",
                    "--disable_caching", "--progress_bar", "none", "--verbosity", "ERROR",
                    "--media_dir", str(render_dir), str(root / "scene.py"), name,
                ], cwd=WORKSPACE, env=env_scene, stdout=handle, stderr=subprocess.STDOUT)
            if result.returncode:
                raise RuntimeError(log.read_text(encoding="utf-8", errors="replace")[-5500:])
            output, = render_dir.rglob(f"{name}.mp4")
            verify(output, width, height, frames)
            shutil.copyfile(output, destination)
            stamp.write_text(digest)
        verify(destination, width, height, frames)
        print(f"{kind} {name} verified ({frames} frames)", flush=True)
        return destination

    selected = [scene for scene in scenes if args.scene is None or scene["id"] == args.scene]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        targets = list(pool.map(render, selected))

    if args.scene:
        return
    concat = media / "concat.txt"
    concat.write_text("".join(f"file '{target.name}'\n" for target in targets), encoding="utf-8")
    exports = WORKSPACE / "exports"
    exports.mkdir(exist_ok=True)
    output = exports / f"{stem}{'_preview' if args.preview else ''}.mp4"
    temp = output.with_suffix(".tmp.mp4")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(temp),
    ], check=True)
    verify(temp, width, height, timing["duration"] * 60)
    subprocess.run(["ffmpeg", "-v", "error", "-xerror", "-i", str(temp), "-f", "null", "-"], check=True)
    temp.replace(output)

    srt = "\n\n".join(
        f"{index}\n{timestamp(cue['start'])} --> {timestamp(cue['end'])}\n"
        + "\n".join(textwrap.wrap(cue["text"], width=65, break_long_words=False, break_on_hyphens=False))
        for index, cue in enumerate(captions, 1)
    ) + "\n"
    (root / "captions.srt").write_text(srt, encoding="utf-8")
    output.with_suffix(".srt").write_text(srt, encoding="utf-8")
    audits=[]
    for shot in scenes:
        audit_path=WORKSPACE/'media'/'prime_geometry_06_v2_assets'/f"{kind}_{shot['id']:02}"/'audit.json'
        audit=json.loads(audit_path.read_text(encoding='utf-8'))
        assert abs(audit['duration']-(shot['end']-shot['start']))<1/60
        audits.append(audit)
    (root/f'verification_{kind}.json').write_text(json.dumps({
        'output':str(output),'duration':226,'frames':13560,'fps':60,'width':width,'height':height,
        'sentences':40,'audio':'not supplied; silent','decode':'passed',
        'timing':'all supplied sentence boundaries preserved; no gaps or overlaps',
        'source_sha256':hashlib.sha256(sources).hexdigest(),'frame_geometry':audits,
    },ensure_ascii=False,indent=2),encoding='utf-8')
    print(output)


if __name__ == "__main__":
    main()

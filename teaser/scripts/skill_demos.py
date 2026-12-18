#!/usr/bin/env python3
"""Short skill demos for the site's skill-library panel: only the skill executing, front camera, marked x2.

Same look as the teaser's skill shots (make_clips.py r6 slots, e.g. r6_fix_E = teaser 0:17-0:21): the run's front
camera (top-middle 800x450 panel of video.mp4, 4 Hz), the path the model drew in amber on steps it answered, no
cross-fade between sim frames (each output frame shows the latest sim frame), 30 fps, sim time at 2x real time. A
'>> x2' chip is burned into the top-right corner. Read-only on every run folder.

    python skill_demos.py            # every demo
    python skill_demos.py backoff    # one demo

Writes ../../static/video/skills/<name>.mp4 and <name>.jpg (poster = first frame). Needs numpy, Pillow and an ffmpeg
with libx264 (FFMPEG env var, else the Remotion one in teaser/node_modules, else ffmpeg on PATH).
"""
import io, json, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from runs import ABL_EVAL, video_frames
from make_clips import answer_paths, draw_path, mv_frames

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))      # teaser/
OUT = os.path.abspath(os.path.join(ROOT, '..', 'static', 'video', 'skills'))
FPS, HZ, W, H = 30, 4.0, 800, 450
FONT = '/mnt/efs/users/rod/cvpr_supp_demos/fonts/Inter-SemiBold.ttf'
CHIP_FG = (194, 65, 12)   # site accent orange (#c2410c)

# t0/t1: sim seconds (HUGSIM steps are 0.25 s, so step k is at k/4 s). Only the execution of the skill.
DEMOS = {
    # V10 / teaser tile E: PandaSet 113-hard-00, ablo09 (adds back-off). The back-off drives steps 23-48 (no model
    # answer in log.jsonl, plan_speeds empty): from the stop behind the white car (5.75 s) until the model takes over
    # again (step 49, 12.25 s), as the oncoming car passes.
    'backoff': dict(run=f"{ABL_EVAL['ablo09']}/113_hard_00", t0=5.75, t1=12.25, speed=2, path=True),
    # KITTI-360 0000_1820_2020-medium-00, ablo11: stops behind the silver car parked into the right of the lane,
    # reverses 2 m (model asks at 43.0 s), then passes it on the left (48.25-53.5 s). Start picked by the user.
    'reverse': dict(run=f"{ABL_EVAL['ablo11']}/0000_1820_2020_medium_00", t0=36.0, t1=54.0, speed=2, path=True),
}


def ffmpeg_bin():
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    rem = os.path.join(ROOT, 'node_modules', '@remotion', 'compositor-linux-x64-gnu', 'ffmpeg')
    return rem if os.path.exists(rem) else shutil.which('ffmpeg')


def chip(speed):
    """'>> x2' pill (white, accent text) as an RGBA image, drawn at 2x and scaled down for clean edges."""
    s = 2
    font = ImageFont.truetype(FONT, 20 * s)
    label = f'×{speed:g}'
    tw = font.getbbox(label)[2]
    tri, gap, padx, h = 10 * s, 6 * s, 10 * s, 30 * s
    w = padx + 2 * tri + gap + tw + padx
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=(255, 255, 255, 235))
    cy, th = h / 2, 7 * s
    for k in range(2):
        x = padx + k * tri
        d.polygon([(x, cy - th), (x + tri, cy), (x, cy + th)], fill=CHIP_FG)
    d.text((padx + 2 * tri + gap, cy), label, font=font, fill=CHIP_FG, anchor='lm')
    return im.resize((w // s, h // s), Image.LANCZOS)


def make(name, spec):
    run = spec['run']
    frames = mv_frames(run) if spec.get('modelview') else video_frames(run)
    paths = answer_paths(run) if spec.get('path') else {}
    badge = chip(spec['speed'])
    n_out = int(round((spec['t1'] - spec['t0']) / spec['speed'] * FPS)) + 1
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, f'{name}.mp4')
    # PNG frames over image2pipe: the Remotion ffmpeg build has no rawvideo demuxer
    cmd = [ffmpeg_bin(), '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '20', '-pix_fmt', 'yuv420p',
           '-profile:v', 'high', '-movflags', '+faststart', mp4]
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(cmd[0]))
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, env=env)
    cache, steps = {}, []
    for j in range(n_out):
        i = min(len(frames) - 1, int(np.floor((spec['t0'] + j * spec['speed'] / FPS) * HZ + 1e-6)))
        if i not in cache:
            im = Image.open(frames[i]).convert('RGB')
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
            if i in paths:
                im = draw_path(im, paths[i])
            im = im.convert('RGBA')
            im.alpha_composite(badge, (W - badge.width - 12, 12))
            rgb = im.convert('RGB')
            buf = io.BytesIO(); rgb.save(buf, format='PNG', compress_level=1)
            cache = {i: (rgb, buf.getvalue())}
        if j == 0:
            cache[i][0].save(os.path.join(OUT, f'{name}.jpg'), quality=90)
        p.stdin.write(cache[i][1])
        steps.append(i)
    p.stdin.close()
    assert p.wait() == 0, f'ffmpeg failed for {name}'
    print(f'{name}: {n_out / FPS:.2f} s out, sim {spec["t0"]}-{spec["t1"]} s (steps {steps[0]}-{steps[-1]}) '
          f'at x{spec["speed"]:g}, path drawn on {sum(s in paths for s in set(steps))} steps -> {mp4}')
    return dict(name=name, run=run, t0=spec['t0'], t1=spec['t1'], speed=spec['speed'], seconds=n_out / FPS)


if __name__ == '__main__':
    only = sys.argv[1:] or list(DEMOS)
    meta = [make(k, DEMOS[k]) for k in only]
    jp = os.path.join(OUT, 'skills.json')
    allm = json.load(open(jp)) if os.path.exists(jp) else {}
    allm.update({m['name']: m for m in meta})
    json.dump(allm, open(jp, 'w'), indent=1)

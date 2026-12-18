#!/usr/bin/env python3
"""Intermediate-goal skill demo for the site's skill-library panel (the 'Subgoal' tile).

Same rollout as V11 of the supplementary videos and the animated distillation figure: HUGSIM
kitti360-1820_2020-medium-01, teacher with the BEV-turn skill (run claude_ablo11_bevturn_c5cf), the right turn
into the side road. Frames are the model's input image (claude_driver/inputs/NNNN_front.png: harness overlay only,
no debug text, no top-down inset) with the path it drew (yellow) and its intermediate goal (magenta), drawn as in
clean_explainer.py's claude_view (distill_anim_data.teacher_view).

Sim time at 2x, from step START to the end of V11 (t1 = 24 s, step 96). It holds twice, with the rest of the frame
dimmed, a pulsing ring and a label: at PAUSE on the intermediate goal ('Intermediate goal'), and at SWITCH, the first
step after the turn where the model drops the intermediate goal and draws its path straight to goal C on the
horizon ('Visible goal'). (Step 59 also has no intermediate goal, a one-step blip inside the turn; not marked.)
Read-only on the run folder.

    python subgoal_demo.py [t ...]   # writes ../../static/video/skills/subgoal.mp4 and subgoal.jpg
                                     # (contact sheet subgoal_sheet.jpg at the given video seconds, if any)
"""
import io, json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from distill_anim_data import RUN, answer, teacher_view
from skill_demos import ffmpeg_bin, chip, OUT

FPS, DT, W, H, SPEED = 30, 0.25, 800, 450, 2.0
FONTS = '/mnt/efs/users/rod/cvpr_supp_demos/fonts'
MAGENTA = (255, 60, 220)        # the intermediate goal's colour in the overlay
LABEL_BG = (176, 24, 148)       # darker magenta, so the white label text reads
START, PAUSE, SWITCH, END = 32, 50, 73, 96  # steps: t = 8.0, 12.5, 18.25, 24.0 s
DIM_IN, HOLD, DIM_OUT = 0.25, 2.2, 0.25
DURATION = 12.0                 # the last play is cut here (it would run to step END, 13.5 s)

LOG = {}
for line in open(RUN / 'claude_driver' / 'log.jsonl'):
    e = json.loads(line)
    if 'attempts' in e:
        LOG[e['step']] = e
_view = {}


def view(step):
    if step not in _view:
        _view[step] = teacher_view(step, LOG[step]).convert('RGBA')
    return _view[step]


CHIP = chip(2)


def label(text, bg, size=30):
    s = 2
    f = ImageFont.truetype(f'{FONTS}/Inter-Bold.ttf', size * s)
    l, t_, r, b = f.getbbox(text)
    padx, pady = 18 * s, 10 * s
    w, h = r - l + 2 * padx, b - t_ + 2 * pady
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=10 * s, fill=bg + (240,))
    d.text((padx - l, pady - t_), text, font=f, fill='white')
    return im.resize((w // s, h // s), Image.LANCZOS)




def goal_c_colour(step):
    """colour of the goal-C marker dot in the input image, sampled at the end of the drawn path."""
    im = Image.open(RUN / 'claude_driver' / 'inputs' / f'{step:04d}_front.png').convert('RGB')
    x, y = answer(LOG[step])['path_px'][-1]
    return im.getpixel((int(x), int(y)))


HOLDS = {
    # step: (point, ring radius, ring colour, label)
    PAUSE: (answer(LOG[PAUSE])['intermediate_goal_px'], 24, MAGENTA, label('Intermediate goal', LABEL_BG)),
    SWITCH: (answer(LOG[SWITCH])['path_px'][-1], 15, goal_c_colour(SWITCH), label('Visible goal', (21, 128, 61))),
}


def paused(step, u, tau):
    """a held step, highlight strength u in [0, 1], tau = seconds since the hold began (drives the pulse)."""
    (gx, gy), r0, col, lab = HOLDS[step]
    im = view(step).copy()
    s = 2
    # dim everything except a soft spotlight around the point
    sr = r0 + 22
    mask = Image.new('L', (W, H), 0)
    ImageDraw.Draw(mask).ellipse([gx - sr, gy - sr, gx + sr, gy + sr], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    shade = np.full((H, W, 4), (10, 12, 20, 0), np.uint8)
    shade[..., 3] = (150 * u * (1 - np.asarray(mask, np.float32) / 255)).astype(np.uint8)
    im.alpha_composite(Image.fromarray(shade))
    # pulsing ring and a leader line to the label, drawn at 2x
    ov = Image.new('RGBA', (W * s, H * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    a = int(255 * u)
    r = r0 + r0 / 4 * (0.5 - 0.5 * math.cos(2 * math.pi * tau / 1.1))
    d.ellipse([(gx - r) * s, (gy - r) * s, (gx + r) * s, (gy + r) * s], outline=tuple(col) + (a,), width=3 * s)
    lx = int(min(max(gx - lab.width // 2, 12), W - 12 - lab.width))
    ly = int(gy - r0 - 88)
    d.line([(gx * s, (ly + lab.height) * s), (gx * s, (gy - r - 4) * s)], fill=(255, 255, 255, a), width=2 * s)
    im.alpha_composite(ov.resize((W, H), Image.LANCZOS))
    lab = lab.copy()
    lab.putalpha(lab.getchannel('A').point(lambda v: int(v * u)))
    im.alpha_composite(lab, (lx, ly))
    return im


def play(first, last):
    out = []
    n = int(round((last - first) * DT / SPEED * FPS))
    for j in range(n):
        k = first + int(math.floor(j * SPEED / FPS / DT + 1e-6))
        out.append(('play', k))
    return out


def hold(step):
    nin, nh, nout = int(DIM_IN * FPS), int(HOLD * FPS), int(DIM_OUT * FPS)
    out = []
    for j in range(nin + nh + nout):
        u = min(1.0, j / nin, (nin + nh + nout - 1 - j) / nout)
        out.append(('pause', step, 3 * u * u - 2 * u ** 3, j / FPS))
    return out


def frames():
    plan = play(START, PAUSE) + hold(PAUSE) + play(PAUSE, SWITCH) + hold(SWITCH) + play(SWITCH, END + 1)
    for p in plan[:int(round(DURATION * FPS))]:
        if p[0] == 'play':
            im = view(p[1]).copy()
            im.alpha_composite(CHIP, (W - CHIP.width - 12, 12))
        else:
            im = paused(*p[1:])
        yield im.convert('RGB')


def main():
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, 'subgoal.mp4')
    cmd = [ffmpeg_bin(), '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', str(FPS), '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-movflags', '+faststart', mp4]
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(cmd[0]))
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, env=env)
    fr = list(frames())
    fr[0].save(os.path.join(OUT, 'subgoal.jpg'), quality=90)
    for im in fr:
        buf = io.BytesIO(); im.save(buf, format='PNG', compress_level=1); p.stdin.write(buf.getvalue())
    p.stdin.close()
    assert p.wait() == 0, 'ffmpeg failed'
    print(f'subgoal: {len(fr)} frames, {len(fr) / FPS:.2f} s -> {mp4}')
    if len(sys.argv) > 1:
        ts = [float(x) for x in sys.argv[1:]]
        cols = 3
        sheet = Image.new('RGB', (W * cols // 2, H * ((len(ts) + cols - 1) // cols) // 2), 'white')
        for i, t in enumerate(ts):
            im = fr[min(len(fr) - 1, int(t * FPS))].resize((W // 2, H // 2), Image.LANCZOS)
            sheet.paste(im, ((i % cols) * W // 2, (i // cols) * H // 2))
        sheet.save(os.environ.get('SHEET', os.path.join(OUT, 'subgoal_sheet.jpg')), quality=88)


if __name__ == '__main__':
    main()

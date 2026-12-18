#!/usr/bin/env python3
"""Short rewind-skill demo for the site's skill-library panel (the 'Rewind' tile).

Run: HUGSIM nuScenes scene-0062 medium_01, nov13_final_rw_9739 (final driver + rewind), trial adam-nov15-fullhugsim.
Try 1 hits a reversing white SUV at t = 2.75 s; the simulator is restored to t = 0 and try 2 steers left of the SUV
and completes the route (rewind.json: one rewind, attempt 1 kept).

Frames: the model's overlay frames (claude_driver/NNNN.jpg: lane lines, goal candidates, drawn path, gap readout) with
the debug and reasoning text and the top-down inset removed (that band is copied from the clean model input
inputs/NNNN_front.png, the same camera image). Sim time at 2x; the video pauses on the collision ('Collision'),
plays try 1 backwards under a 'Rewind' label, then plays try 2 until the video is 8 s long. A schematic BEV diagram in the top-left corner
(no camera projection) draws the recorded sim state of the step on screen (infos.pkl for try 2, attempts.pkl for
try 1): ego and SUV boxes, both tries' paths, the planned route; heading-up and centred on the ego, like the camera. Read-only on the run folder.

    python rewind_demo.py      # writes ../../static/video/skills/rewind.mp4 and rewind.jpg
"""
import io, json, os, pickle, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance

RUN = ('/mnt/efs/data/AgenticDriver/agentic_driver_data/trials/adam-nov15-fullhugsim/reprw/'
       'claude_nov13_final_rw_9739_claude-opus-5-5/scene-0062_medium_01')
CD = f'{RUN}/claude_driver'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))      # teaser/
OUT = os.path.abspath(os.path.join(ROOT, '..', 'static', 'video', 'skills'))
FPS, DT, W, H, SPEED = 30, 0.25, 800, 450, 2.0
FONTS = '/mnt/efs/users/rod/cvpr_supp_demos/fonts'
ACCENT = (194, 65, 12)          # site accent (#c2410c)
RED = (220, 38, 38)
GREEN = (22, 163, 74)
HOLD_COLLISION, REWIND_S, END_S = 1.3, 0.9, 8.0     # END_S: total length of the video


def font(w, size):
    return ImageFont.truetype(f'{FONTS}/Inter-{w}.ttf', size)


def ffmpeg_bin():
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    rem = os.path.join(ROOT, 'node_modules', '@remotion', 'compositor-linux-x64-gnu', 'ffmpeg')
    return rem if os.path.exists(rem) else shutil.which('ffmpeg')


# ---------------------------------------------------------------- run data
rows = [json.loads(l) for l in open(f'{CD}/log_all.jsonl')]
rw = json.load(open(f'{RUN}/rewind.json'))
STEPS = {a: [r['step'] for r in rows if r['attempt'] == a] for a in (0, 1)}
T_COLL = rw['attempts'][0]['end'] * DT                                      # 2.75 s


def boxes(states):
    """[(t, ego (x, y, yaw), SUV (x, y, yaw))] from sim states (x forward, y left, yaw rad, start pose = origin)."""
    return [(st['t'], np.array(st['e'], float)[[0, 1, 6]], np.array(st['o'], float)[[0, 1, 6]]) for st in states]


# Actual sim state at every 0.25 s step. infos.pkl: the kept try (try 2), entry k = state at t = k * 0.25 s, from
# t = 0. attempts.pkl: try 1, frame i = state at t = (i + 1) * 0.25 s (its t = 0 state is the same start, infos[0]).
INFOS = pickle.load(open(f'{RUN}/infos.pkl', 'rb'))
TRY1 = pickle.load(open(f'{RUN}/attempts.pkl', 'rb'))[0]['frames']
ST = {
    0: boxes([dict(t=0.0, e=INFOS[0]['ego_box'], o=INFOS[0]['obj_boxes'][0])] +
             [dict(t=f['time_stamp'], e=f['ego_box'], o=f['obj_boxes'][0]) for f in TRY1]),
    1: boxes([dict(t=x['timestamp'], e=x['ego_box'], o=x['obj_boxes'][0]) for x in INFOS]),
}
assert TRY1[-1]['collision'] and abs(TRY1[-1]['time_stamp'] - T_COLL) < 1e-6
# planned route (world: x right, y up, z forward; same origin as the boxes) -> (forward, left)
_r = np.asarray(INFOS[0]['nav']['route_ahead'], float)
ROUTE = np.stack([_r[:, 2], -_r[:, 0]], 1)[::10]
EGO_LW, CAR_LW = (3.0, 1.6), (3.5, 1.71)


def state(a, t):
    """the recorded state of try a at sim time t (snapped to the 0.25 s step: no interpolation)."""
    k = int(np.clip(round(t / DT), 0, len(ST[a]) - 1))
    return ST[a][k]


def trail_pts(a, t):
    k = int(np.clip(round(t / DT), 0, len(ST[a]) - 1))
    return np.array([s_[1][:2] for s_ in ST[a][:k + 1]])


# ---------------------------------------------------------------- front frames (overlay, no text)
_front = {}


def front(step):
    if step not in _front:
        dbg = Image.open(f'{CD}/{step:04d}.jpg').convert('RGB')
        clean = Image.open(f'{CD}/inputs/{step:04d}_front.png').convert('RGB')
        a, b = np.asarray(dbg, np.int16), np.asarray(clean, np.int16)
        diff = (np.abs(a - b).max(2) > 40)[:215].any(1)                     # text lines and the top-down inset
        cut = int(np.where(diff)[0].max()) + 4 if diff.any() else 0
        out = a.astype(np.uint8).copy()
        out[:cut] = b[:cut]
        _front[step] = Image.fromarray(out)
    return _front[step]


# ---------------------------------------------------------------- overlays
def chip(text, fg, icon='ff', size=20):
    """white pill with a two-triangle icon ('ff' forward, 'rw' rewind) and a label, drawn at 2x then scaled."""
    s = 2
    f = font('SemiBold', size * s)
    tw = f.getbbox(text)[2]
    tri, gap, padx, h = int(size * 0.5) * s, 6 * s, 10 * s, int(size * 1.5) * s
    w = padx + 2 * tri + gap + tw + padx
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=(255, 255, 255, 235))
    cy, th = h / 2, int(size * 0.35) * s
    for k in range(2):
        x = padx + k * tri
        if icon == 'ff':
            d.polygon([(x, cy - th), (x + tri, cy), (x, cy + th)], fill=fg)
        else:
            d.polygon([(x + tri, cy - th), (x, cy), (x + tri, cy + th)], fill=fg)
    d.text((padx + 2 * tri + gap, cy), text, font=f, fill=fg, anchor='lm')
    return im.resize((w // s, h // s), Image.LANCZOS)


def banner(text, bg, size=34):
    s = 2
    f = font('Bold', size * s)
    l, t_, r, b = f.getbbox(text)
    padx, pady = 22 * s, 12 * s
    w, h = r - l + 2 * padx, b - t_ + 2 * pady
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=12 * s, fill=bg + (235,))
    d.text((padx - l, pady - t_), text, font=f, fill='white')
    return im.resize((w // s, h // s), Image.LANCZOS)


CHIP_X2 = chip('×2', ACCENT)
COLL = banner('Collision', RED)


def rewind_banner():
    s = 2
    f = font('Bold', 34 * s)
    label = 'Rewind'
    l, t_, r, b = f.getbbox(label)
    tri, gap, padx, pady = 17 * s, 12 * s, 22 * s, 12 * s
    w, h = padx + 2 * tri + gap + (r - l) + padx, (b - t_) + 2 * pady
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=12 * s, fill=ACCENT + (235,))
    cy, th = h / 2, 13 * s
    for k in range(2):
        x = padx + k * tri
        d.polygon([(x + tri, cy - th), (x, cy), (x + tri, cy + th)], fill='white')
    d.text((padx + 2 * tri + gap - l, pady - t_), label, font=f, fill='white')
    return im.resize((w // s, h // s), Image.LANCZOS)


REW = rewind_banner()

# ---------------------------------------------------------------- schematic top-down diagram
BW, BH, PPM, AHEAD = 220, 290, 9.0, 0.66          # card size, px per metre, ego at 68 % of the height
S2 = 2                                            # supersampling


def to_card(P, ego):
    """world (forward, left) points -> card px, ego-centric and heading-up (like the front camera)."""
    P = np.atleast_2d(np.asarray(P, float))
    dx, dy = P[:, 0] - ego[0], P[:, 1] - ego[1]
    c, s_ = np.cos(ego[2]), np.sin(ego[2])
    fx, ly = c * dx + s_ * dy, -s_ * dx + c * dy
    return np.stack([(BW / 2 - ly * PPM) * S2, (BH * AHEAD - fx * PPM) * S2], 1)


def box_poly(b, lw, ego):
    x, y, yaw = b
    l, w = lw
    c, s_ = np.cos(yaw), np.sin(yaw)
    corners = [(x + c * dx - s_ * dy, y + s_ * dx + c * dy) for dx, dy in ((l / 2, w / 2), (l / 2, -w / 2), (-l / 2, -w / 2), (-l / 2, w / 2))]
    return [tuple(p) for p in to_card(corners, ego)]


def bev(t, a, phase):
    """schematic BEV at the recorded state of try a at sim time t. phase: 'drive' | 'collision' | 'rewind'."""
    im = Image.new('RGBA', (BW * S2, BH * S2), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, BW * S2 - 1, BH * S2 - 1], radius=12 * S2, fill=(17, 24, 39, 200))
    _, ego, car = state(a, t)
    # world grid every 5 m (moves and turns with the car), and the planned route as a dashed line
    for v in np.arange(-30, 160, 5.0):
        p = to_card([[v, -30], [v, 30]], ego); d.line([tuple(p[0]), tuple(p[1])], fill=(255, 255, 255, 16), width=S2)
    for v in np.arange(-30, 31, 5.0):
        p = to_card([[-40, v], [200, v]], ego); d.line([tuple(p[0]), tuple(p[1])], fill=(255, 255, 255, 16), width=S2)
    rp = to_card(ROUTE, ego)
    for i in range(0, len(rp) - 1, 4):
        d.line([tuple(x) for x in rp[i:i + 3]], fill=(255, 255, 255, 70), width=2 * S2)

    def line(P, col, dash=False):
        if len(P) < 2:
            return
        q = [tuple(x) for x in to_card(P, ego)]
        if dash:
            for i in range(0, len(q) - 1, 2):
                d.line(q[i:i + 2], fill=col, width=4 * S2)
        else:
            d.line(q, fill=col, width=4 * S2, joint='curve')

    if a == 0:
        line(trail_pts(0, T_COLL if phase == 'rewind' else t), RED + (255,) if phase != 'drive' else (245, 245, 245, 230))
    else:
        line(trail_pts(0, T_COLL), RED + (170,), dash=True)
        line(trail_pts(1, t), GREEN + (255,))
    d.polygon(box_poly(car, CAR_LW, ego), fill=(203, 213, 225, 255), outline=(255, 255, 255, 255))
    if a == 1 or phase in ('collision', 'rewind'):                         # contact point of try 1
        e = ST[0][-1][1]
        cpt = to_card([[e[0] + np.cos(e[2]) * EGO_LW[0] / 2, e[1] + np.sin(e[2]) * EGO_LW[0] / 2]], ego)[0]
        r = 8 * S2
        d.line([(cpt[0] - r, cpt[1] - r), (cpt[0] + r, cpt[1] + r)], fill=RED + (255,), width=3 * S2)
        d.line([(cpt[0] - r, cpt[1] + r), (cpt[0] + r, cpt[1] - r)], fill=RED + (255,), width=3 * S2)
    ego_col = RED if (a == 0 and phase == 'collision') else ACCENT
    d.polygon(box_poly(ego, EGO_LW, ego), fill=ego_col + (255,), outline=(255, 255, 255, 255))
    f = font('SemiBold', 18 * S2)
    d.text((12 * S2, 9 * S2), 'BEV', font=f, fill=(255, 255, 255, 200))
    tag, tcol = ('Try 1', (255, 255, 255, 230)) if a == 0 else ('Try 2', GREEN + (255,))
    d.text(((BW - 12) * S2, 9 * S2), tag, font=f, fill=tcol, anchor='ra')
    if a == 1:
        fs = font('SemiBold', 15 * S2)
        d.text((12 * S2, (BH - 26) * S2), 'try 1', font=fs, fill=RED + (255,))
    return im.resize((BW, BH), Image.LANCZOS)


# ---------------------------------------------------------------- compose
def compose(step, t, a, phase, tint=None, center=None, show_chip=True):
    im = front(step).copy()
    if tint == 'rewind':
        im = ImageEnhance.Color(im).enhance(0.35)
    im = im.convert('RGBA')
    if tint == 'collision':
        ov = Image.new('RGBA', (W, H), RED + (55,))
        im.alpha_composite(ov)
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, W - 1, H - 1], outline=RED + (255,), width=6)
    im.alpha_composite(bev(t, a, phase), (12, 12))
    if show_chip:
        im.alpha_composite(CHIP_X2, (W - CHIP_X2.width - 12, 12))
    if center is not None:
        im.alpha_composite(center, ((W - center.width) // 2, (H - center.height) // 2 - 20))
    return im.convert('RGB')


def frames():
    """BEV and camera show the same recorded step: t below is always the time of the camera frame on screen."""
    out = []
    # try 1 at 2x up to its last camera frame (step 10, t = 2.5 s); the collision is at t = 2.75 s
    n = int(round(len(STEPS[0]) * DT / SPEED * FPS))
    for j in range(n):
        k = min(int(np.floor(j * SPEED / FPS / DT + 1e-6)), len(STEPS[0]) - 1)
        out.append(compose(STEPS[0][k], k * DT, 0, 'drive'))
    # pause on the collision: last camera frame of try 1, BEV at the recorded contact state
    for j in range(int(HOLD_COLLISION * FPS)):
        out.append(compose(STEPS[0][-1], T_COLL, 0, 'collision', tint='collision', center=COLL, show_chip=False))
    # rewind: try 1 backwards to t = 0
    n = int(REWIND_S * FPS)
    for j in range(n + 1):
        u = j / n
        tt = (len(STEPS[0]) - 1) * DT * (1 - (3 * u * u - 2 * u ** 3))     # ease in/out
        k = int(round(tt / DT))
        out.append(compose(STEPS[0][k], k * DT, 0, 'rewind', tint='rewind', center=REW, show_chip=False))
    # try 2 at 2x until the video reaches END_S
    j = 0
    while len(out) < int(END_S * FPS):
        k = min(int(np.floor(j * SPEED / FPS / DT + 1e-6)), len(STEPS[1]) - 1)
        out.append(compose(STEPS[1][k], k * DT, 1, 'drive'))
        j += 1
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, 'rewind.mp4')
    cmd = [ffmpeg_bin(), '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', str(FPS), '-i', '-',
           '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-pix_fmt', 'yuv420p', '-profile:v', 'high',
           '-movflags', '+faststart', mp4]
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(cmd[0]))
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, env=env)
    fr = frames()
    fr[0].save(os.path.join(OUT, 'rewind.jpg'), quality=90)
    prev = None
    for im in fr:
        if im is not prev:
            buf = io.BytesIO(); im.save(buf, format='PNG', compress_level=1); data = buf.getvalue()
        p.stdin.write(data); prev = im
    p.stdin.close()
    assert p.wait() == 0, 'ffmpeg failed'
    print(f'rewind: {len(fr)} frames, {len(fr) / FPS:.2f} s -> {mp4}')
    if len(sys.argv) > 1:                                                   # contact sheet at the given seconds
        ts = [float(x) for x in sys.argv[1:]]
        cols = 3
        sheet = Image.new('RGB', (W * cols // 2, H * ((len(ts) + cols - 1) // cols) // 2), 'white')
        for i, ts_ in enumerate(ts):
            im = fr[min(len(fr) - 1, int(ts_ * FPS))].resize((W // 2, H // 2), Image.LANCZOS)
            sheet.paste(im, ((i % cols) * W // 2, (i // cols) * H // 2))
        sheet.save(os.environ.get('SHEET', os.path.join(OUT, 'rewind_sheet.jpg')), quality=88)


if __name__ == '__main__':
    main()

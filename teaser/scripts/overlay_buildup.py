#!/usr/bin/env python3
"""Build-up video of the ground-plane overlay for the site's skill-library panel (Overlay tile).

Starts on the raw front-camera frame of one step and adds the overlay's elements one at a time, each announced by a
title in the middle of the frame: car-width guides, distance markers, AHEAD arrow, pixel ruler, goal candidates, then
the path the model drew to the goal it chose. Then a few seconds of the rollout from that step, with the full
overlay redrawn on every step, sped up and marked with a speed chip. The layers are redrawn with the client's own code
(sim/clients/claude_driver/overlay.py, geometry.py) from the step's cam_params and nav in infos.pkl, and the first five
together are checked against the image the model was actually shown (claude_driver/inputs/NNNN_front.png).

    /mnt/ebs/venvs/agentic_driver/bin/python overlay_buildup.py [--run RUN --step N] [--layers-only]

Read-only on the run folder. Writes ../../static/video/skills/overlay.mp4 and overlay.jpg (poster = final frame), and
the layer PNGs into --layers (default: next to the video, overlay_layers/). Needs the AgenticDriver checkout (for cv2
and the overlay code), Pillow, and an ffmpeg with libx264 (FFMPEG env var, else the Remotion one, else PATH).
"""
import argparse, io, json, os, pickle, re, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = '/mnt/ebs/adam/agdrvr/AgenticDriver'
sys.path.insert(0, REPO)
import cv2  # noqa: E402
from sim.clients.claude_driver import geometry, overlay  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))      # teaser/
OUT = os.path.abspath(os.path.join(ROOT, '..', 'static', 'video', 'skills'))
RUN = ('/mnt/efs/data/AgentDriver/agentic_driver_data/trials/adam-nov15-fullhugsim/rep1/'
       'claude_nov13_final_5bed_claude-opus-5-5/0000_10320_10520_easy_00')
STEP = 0
FONT = '/mnt/efs/users/rod/cvpr_supp_demos/fonts/Inter-SemiBold.ttf'
TITLE_Y = 0.3                 # title centre, as a share of the height: above the horizon, where the goals are
FPS, SCALE = 30, 2            # output is the 800x450 view scaled x2, so the titles are sharp
F = cv2.FONT_HERSHEY_SIMPLEX


# ---------- layers: each draws onto an RGB image in place (copied from overlay.draw_goals / draw_debug) ----------

def side_tracks(img, ctx):
    for side in ('left', 'right'):
        line = np.round(ctx['vehicle'][side]).astype(np.int32)
        for i in range(0, len(line) - 6, 12):
            cv2.polylines(img, [line[i:i + 7]], False, (255, 255, 255), 2, cv2.LINE_AA)


def distance_marks(img, ctx):
    for dist, px in ctx['vehicle']['marks']:
        at = (int(round(px[0])) + 6, int(round(px[1])) + 4)
        cv2.circle(img, (int(round(px[0])), int(round(px[1]))), 3, (255, 255, 255), -1, cv2.LINE_AA)
        cv2.putText(img, f'{dist:g} m', at, F, 0.4, (0, 0, 0), 3, cv2.LINE_AA)
        cv2.putText(img, f'{dist:g} m', at, F, 0.4, (255, 255, 255), 1, cv2.LINE_AA)


def ahead_arrow(img, ctx):
    h = img.shape[0]
    centre = ctx['vehicle']['centre']
    tail = tuple(np.round(centre[0]).astype(int))
    tip = tuple(np.round(centre[min(len(centre) - 1, 20)]).astype(int))
    cv2.arrowedLine(img, tail, tip, (0, 0, 0), 6, cv2.LINE_AA, tipLength=0.3)
    cv2.arrowedLine(img, tail, tip, (255, 255, 255), 3, cv2.LINE_AA, tipLength=0.3)
    cv2.putText(img, 'AHEAD', (tail[0] + 12, h - 28), F, 0.45, (0, 0, 0), 3, cv2.LINE_AA)
    cv2.putText(img, 'AHEAD', (tail[0] + 12, h - 28), F, 0.45, (255, 255, 255), 1, cv2.LINE_AA)


def ticks(img, ctx):
    overlay.draw_ticks(img)


def goals(img, ctx):
    overlay.draw_goal_markers(img, [overlay.Goal(g.label, g.offset, g.xz, g.px.copy(), g.in_view) for g in ctx['goals']])


PATH_RGB, PLAN_RGB = (255, 230, 0), (0, 255, 255)   # as draw_debug: drawn path yellow, plan cyan


def drawn_path(img, ctx):
    p = np.asarray(ctx['path_px'], float)
    cv2.polylines(img, [np.round(p).astype(np.int32)], False, (0, 0, 0), 5, cv2.LINE_AA)
    cv2.polylines(img, [np.round(p).astype(np.int32)], False, PATH_RGB, 3, cv2.LINE_AA)
    for q in p:
        cv2.circle(img, (int(round(q[0])), int(round(q[1]))), 4, PATH_RGB, -1, cv2.LINE_AA)
    g = next((g for g in ctx['goals'] if g.label == ctx['goal']), None)    # ring on the goal the model chose
    if g is not None:
        cv2.circle(img, (int(round(g.px[0])), int(round(g.px[1]))), 9, (255, 255, 255), 2, cv2.LINE_AA)


def plan_points(img, ctx):
    px, front = geometry.project_ground(ctx['plan'], ctx['intrinsic'], ctx['cam_height'])
    for p, ok, v in zip(px, front, ctx['speeds']):
        if ok and geometry.in_image(p, ctx['intrinsic'])[0]:
            c = (int(round(p[0])), int(round(p[1])))
            cv2.circle(img, c, 6, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.circle(img, c, 6, PLAN_RGB, 2, cv2.LINE_AA)


LAYERS = [  # (title, draw function); the first five make the model's input image
    ('Car-width guides', side_tracks),
    ('Distance markers', distance_marks),
    ('Heading arrow', ahead_arrow),
    ('Pixel ruler', ticks),
    ('Goal candidates A–E', goals),
    ('Path drawn by the model', drawn_path),
]   # plan_points is left out: a 3 s plan at walking pace ends ~6 m ahead, so only one or two points are in view
N_INPUT = 5


_CACHE = {}


def _load(run):
    if run not in _CACHE:
        infos = pickle.load(open(os.path.join(run, 'infos.pkl'), 'rb'))
        log = {json.loads(l)['step']: json.loads(l) for l in open(os.path.join(run, 'claude_driver', 'log.jsonl'))}
        _CACHE[run] = infos, log
    return _CACHE[run]


def context(run, step):
    infos, log = _load(run)
    info, rec = infos[step], log[step]
    intrinsic = dict(info['cam_params']['CAM_FRONT']['intrinsic'])
    nav = dict(info['nav'])
    fix = json.load(open(os.path.join(run, 'claude_driver', 'variant.json'))).get('cam_height_fix') or {}
    nav['cam_height'] = float(fix.get(f"{nav['cam_height']:g}", nav['cam_height']))   # as Variant.fix_cam_height
    width = float(re.search(r'The car is ([\d.]+) m wide', rec['prompt']).group(1))
    raw = np.array(Image.open(os.path.join(run, 'claude_driver', 'cameras', f'{step:04d}_CAM_FRONT.jpg')).convert('RGB'))
    assert raw.shape[:2] == (intrinsic['H'], intrinsic['W']), (raw.shape, intrinsic['H'], intrinsic['W'])
    gs, _ = overlay.compute_goals(nav, intrinsic)
    vehicle = overlay.vehicle_px(intrinsic, nav['cam_height'], car_width=width)
    att = rec['attempts'][rec.get('accepted_attempt') or 0]['raw'] if rec.get('accepted_attempt') is not None else \
        rec['attempts'][-1]['raw']
    return dict(raw=raw, intrinsic=intrinsic, cam_height=nav['cam_height'], goals=gs, vehicle=vehicle,
                path_px=att['path_px'], plan=np.asarray(rec['plan'], float), speeds=rec['plan_speeds'], goal=rec.get('goal'), rec=rec)


def build_layers(ctx):
    """Cumulative images: [raw, raw+layer1, raw+layer1+2, ...]."""
    img = ctx['raw'].copy()
    out = [img.copy()]
    for _, fn in LAYERS:
        fn(img, ctx)
        out.append(img.copy())
    return out


def check(ctx, run, step, cum):
    ref = np.array(Image.open(os.path.join(run, 'claude_driver', 'inputs', f'{step:04d}_front.png')).convert('RGB'))
    d = np.abs(cum[N_INPUT].astype(int) - ref.astype(int))
    print(f'check vs model input: mean |diff| {d.mean():.3f}, pixels > 8: {(d.max(2) > 8).sum()}')
    return d


# ---------- video ----------

def big(img):
    return Image.fromarray(img).resize((img.shape[1] * SCALE, img.shape[0] * SCALE), Image.LANCZOS)


def title_card(size, text):
    """Centred title: white text on a dark translucent pill, as RGBA."""
    W, H = size
    font = ImageFont.truetype(FONT, 26 * SCALE)
    l, t, r, b = font.getbbox(text)
    padx, pady = 26 * SCALE, 14 * SCALE
    w, h = r - l + 2 * padx, (b - t) + 2 * pady
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cy = int(H * TITLE_Y)
    x0, y0 = (W - w) // 2, cy - h // 2
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=h // 2, fill=(15, 23, 42, 200))
    d.text((W // 2, cy), text, font=font, fill=(255, 255, 255, 255), anchor='mm')
    return im


def fade(a, b, t):
    return Image.blend(a, b, max(0.0, min(1.0, t)))


def with_alpha(card, a):
    c = card.copy()
    c.putalpha(c.getchannel('A').point(lambda v: int(v * max(0.0, min(1.0, a)))))
    return c


def chip(speed):
    """'>> x2' pill, as skill_demos.chip (white, site accent orange), at the output scale, RGBA."""
    s = 2 * SCALE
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
        d.polygon([(x, cy - th), (x + tri, cy), (x, cy + th)], fill=(194, 65, 12))
    d.text((padx + 2 * tri + gap, cy), label, font=font, fill=(194, 65, 12), anchor='lm')
    return im.resize((w // 2, h // 2), Image.LANCZOS)


def drive(run, step0, seconds, speed, hz=4.0):
    """The rollout from step0 on with the full overlay redrawn on every step (each output frame shows the latest
    simulator step), `seconds` of video at `speed` x real time, with the speed chip in the top-right corner."""
    infos, log = _load(run)
    badge = chip(speed)
    cache, seq = {}, []
    for j in range(int(round(seconds * FPS))):
        k = min(step0 + int(np.floor(j * speed / FPS * hz + 1e-6)), len(infos) - 1, max(log))
        if k not in cache:
            cache[k] = big(build_layers(context(run, k))[-1]).convert('RGBA')
        im = cache[k].copy()
        a = min(1.0, j / (0.3 * FPS))                              # chip fades in as the car starts
        im.alpha_composite(with_alpha(badge, a), (im.width - badge.width - 8 * SCALE, 8 * SCALE))
        seq.append(im)
    return seq


def frames(cum, intro=1.0, title_in=0.25, title_hold=0.7, cross=0.35, hold=0.6, end=0.8):
    imgs = [big(c) for c in cum]
    size = imgs[0].size
    n = lambda s: int(round(s * FPS))
    seq = [imgs[0].convert('RGBA')] * n(intro)                    # opening: the raw frame alone, no title
    for k, (title, _) in enumerate(LAYERS, start=1):
        card = title_card(size, title)
        prev, cur = imgs[k - 1].convert('RGBA'), imgs[k].convert('RGBA')
        for i in range(n(title_in + title_hold)):                 # title fades in over the previous state
            seq.append(Image.alpha_composite(prev, with_alpha(card, i / FPS / title_in)))
        for i in range(n(cross)):                                  # layer fades in as the title fades out
            u = (i + 1) / n(cross)
            seq.append(Image.alpha_composite(fade(prev, cur, u), with_alpha(card, 1 - u)))
        seq += [cur] * n(hold)
    seq += [imgs[-1].convert('RGBA')] * n(end)
    return seq


def ffmpeg_bin():
    if os.environ.get('FFMPEG'):
        return os.environ['FFMPEG']
    rem = os.path.join(ROOT, 'node_modules', '@remotion', 'compositor-linux-x64-gnu', 'ffmpeg')
    return rem if os.path.exists(rem) else shutil.which('ffmpeg')


def encode(seq, path):
    ff = ffmpeg_bin()
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(ff))
    p = subprocess.Popen([ff, '-hide_banner', '-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', str(FPS),
                          '-c:v', 'png', '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20',
                          '-movflags', '+faststart', path], stdin=subprocess.PIPE, env=env)
    for im in seq:
        buf = io.BytesIO()
        im.convert('RGB').save(buf, 'PNG', compress_level=1)
        p.stdin.write(buf.getvalue())
    p.stdin.close()
    assert p.wait() == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--run', default=RUN)
    ap.add_argument('--step', type=int, default=STEP)
    ap.add_argument('--out', default=OUT)
    ap.add_argument('--layers', default=None)
    ap.add_argument('--layers-only', action='store_true')
    ap.add_argument('--drive-s', type=float, default=4.0, help='seconds of rollout video after the build-up')
    ap.add_argument('--speed', type=float, default=2.0, help='rollout speed, x real time')
    a = ap.parse_args()
    ctx = context(a.run, a.step)
    cum = build_layers(ctx)
    check(ctx, a.run, a.step, cum)
    ldir = a.layers or os.path.join(a.out, 'overlay_layers')
    os.makedirs(ldir, exist_ok=True)
    for i, c in enumerate(cum):
        Image.fromarray(c).save(os.path.join(ldir, f'{i}.png'))
    if a.layers_only:
        return
    seq = frames(cum)
    poster = seq[-1]                                               # the full overlay on the first step
    seq += drive(a.run, a.step, a.drive_s, a.speed)
    os.makedirs(a.out, exist_ok=True)
    encode(seq, os.path.join(a.out, 'overlay.mp4'))
    poster.convert('RGB').save(os.path.join(a.out, 'overlay.jpg'), quality=88)
    print(f'{len(seq)} frames, {len(seq) / FPS:.1f} s -> {a.out}/overlay.mp4')


if __name__ == '__main__':
    main()

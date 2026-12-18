#!/usr/bin/env python3
"""Path clearance check demo for the site's skill panel: drive in, pause, show how the check moves the path, drive on.

Scenario 'Cars on both sides' (KITTI-360 2800_3000 medium), teacher rep1 (nov13_final_5bed). At step 58 (14.5 s) the
model draws a path that drifts left towards the slow SUV ahead; the check finds a one-sided contact 9.3 m ahead
(log.jsonl skill_debug.clear_track: side -1, one_side 1.0) and moves the drawn points 0.7 m right, which clears it.

The paused part is a schematic of that step, built from logged values only:
  * drawn path = logged drawn ground points (clear_track.drawn_x_m / ground_z_m) and the model's speeds, smoothed
    with the client's own geometry.smooth_path (goal C = last drawn point), cut at the check's 12 m;
  * shifted path = the same points + clear_track.shift_m (the check moves every drawn point by the same amount);
  * corridor = track +- 0.85 m (the check's reach: the collision cube's 0.5 m half width + 0.35 m margin);
  * SUV mask = torchvision Mask R-CNN on the clean front frame (clear_demo_mask_0058.png, made once); the part of
    the SUV drawn red is the mask's columns that fall inside the corridor at the SUV's rear (its box from data.pkl).
The run itself has no semantic/depth renders saved, so the mask stands in for the check's background points.

    python clear_demo.py      # writes ../../static/video/skills/clearance.mp4 and clearance.jpg
"""
import io, json, os, pickle, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, '/mnt/ebs/adam/agdrvr/AgenticDriver')
from runs import TEACHER, video_frames
from make_clips import AMBER, answer_paths, draw_path
from PIL import ImageFilter
from skill_demos import ffmpeg_bin, FONT, CHIP_FG
from sim.clients.claude_driver import geometry

RUN = f"{TEACHER['rep1']}/0000_2800_3000_medium_00"
OUT = os.path.abspath(os.path.join(HERE, '..', '..', 'static', 'video', 'skills'))
FPS, HZ, W, H, SS = 30, 4.0, 800, 450, 2          # SS: overlay supersampling
STEP = 58
SPEED = 2
K = dict(H=450, W=800, cx=413.294057390699, cy=234.99233131122904,
         fovx=np.radians(65.12158487224077), fovy=np.radians(39.515728607991626))   # configs/sim/kitti360_camera.yaml
CAM_H = 1.475                                     # variant cam_height_fix {1.55: 1.475}
REACH = 0.85
FX, FY = geometry.focal(K)

WHITE = (255, 255, 255)
MASK = (255, 140, 0)        # obstacle
BAD = (230, 40, 40)
GOOD = (34, 197, 94)
TOL = 0.1                   # m: the reconstructed SUV edge is ~0.1 m off the real render (box predicts 0.5 m clears)

# timeline (seconds of output video)
T_DRIVE_IN = (50, STEP)      # steps shown before the pause
PAUSE = [  # (name, duration)
    ('path', 1.0), ('mask', 1.0), ('corridor', 1.2), ('hit', 1.3), ('shift', 1.0), ('clear', 1.3)]
T_DRIVE_OUT = (STEP, 70)


_FRAMES = []
_PATHS = {}


def frame(step, path=True):
    """Front camera at `step` (video.mp4 front panel, as the site's teacher clips), with the model's drawn path."""
    if not _FRAMES:
        _FRAMES.extend(video_frames(RUN))
        _PATHS.update(answer_paths(RUN))
    im = Image.open(_FRAMES[step]).convert('RGB')
    if path is True:
        path = _PATHS.get(step)
    return draw_path(im, path) if path else im


# How much of the shift each drawn waypoint takes in the picture: the path leaves the car where it was drawn and
# eases into the shifted far waypoints (the last 3 take all of it). The check itself moves every drawn point; the
# driven track still starts at the car (geometry.smooth_path's fixed start), so this is how the move reads on screen.
SHIFT_WEIGHTS = (0.0, 0.5, 0.9, 1.0, 1.0, 1.0)


def shift_ground(g, shift):
    w = np.asarray(SHIFT_WEIGHTS[:len(g)] + (1.0,) * max(0, len(g) - len(SHIFT_WEIGHTS)))
    return g + np.stack([shift * w, np.zeros(len(g))], 1)


def shifted_px(px, shift):
    """The model's path pixels after the shift (eased in from the car, see SHIFT_WEIGHTS)."""
    g, ok = geometry.backproject_to_ground(px, K, CAM_H, max_range=np.inf)
    return proj(shift_ground(g, shift)).tolist()


def polyline_ground(px, shift, ds=0.05):
    """The drawn path as a dense ground polyline (what the yellow line shows), with its arc length from the car."""
    g, _ = geometry.backproject_to_ground(px, K, CAM_H, max_range=np.inf)
    g = np.vstack([[0.0, 0.0], shift_ground(g, shift)])
    seg = np.linalg.norm(np.diff(g, axis=0), axis=1)
    arc_k = np.concatenate([[0], np.cumsum(seg)])
    arc = np.arange(0, arc_k[-1], ds)
    return arc, np.stack([np.interp(arc, arc_k, g[:, 0]), np.interp(arc, arc_k, g[:, 1])], 1)


def amber_path(ov, pts, frac=1.0, alpha=1.0):
    """make_clips.draw_path's look (glow, dark casing, amber line, waypoint dots) on the 2x overlay, drawn up to
    `frac` of its length."""
    P = np.asarray(pts, float) * SS
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * frac
    n = int(np.searchsorted(cum, L, side='right'))
    Q = [tuple(q) for q in P[:n]]
    if n < len(P) and L > cum[n - 1]:
        t = (L - cum[n - 1]) / max(seg[n - 1], 1e-9)
        Q.append(tuple(P[n - 1] + t * (P[n] - P[n - 1])))
    if len(Q) < 2:
        return
    a = lambda v: int(v * alpha)
    glow = Image.new('RGBA', ov.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).line(Q, fill=AMBER + (a(170),), width=44, joint='curve')
    ov.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(ov)
    d.line(Q, fill=(20, 14, 4, a(210)), width=26, joint='curve')
    d.line(Q, fill=AMBER + (a(255),), width=15, joint='curve')
    for k, (x, y) in enumerate(P[1:], 1):
        if cum[k] <= L + 1e-6:
            d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(255, 226, 170, a(255)))


def proj(xz):
    xz = np.asarray(xz, float)
    return np.stack([FX * xz[:, 0] / xz[:, 1] + K['cx'], FY * CAM_H / xz[:, 1] + K['cy']], 1)


def load():
    rows = [json.loads(l) for l in open(f'{RUN}/claude_driver/log.jsonl')]
    ct = rows[STEP]['skill_debug']['clear_track']
    ground = np.stack([ct['drawn_x_m'], ct['ground_z_m']], 1)
    speeds = np.asarray(rows[STEP]['attempts'][0]['raw']['speeds_mps'], float)
    fr = pickle.load(open(f'{RUN}/data.pkl', 'rb'))[0]['frames'][STEP]
    ex, ey, *_, eyaw = fr['ego_box']
    ox, oy, _, ow, ol, oh, oyaw = fr['obj_boxes'][0]
    c, s = np.cos(eyaw), np.sin(eyaw)
    fwd, left = (ox - ex) * c + (oy - ey) * s, -(ox - ex) * s + (oy - ey) * c
    rear = fwd - ol / 2
    mask = np.asarray(Image.open(os.path.join(HERE, f'clear_demo_mask_{STEP:04d}.png'))) > 127
    return ct, ground, speeds, rear, mask


def track(ground, speeds, shift, check_m):
    g = ground + np.array([shift, 0.0])
    arc, xz, _, _ = geometry.smooth_path(g, speeds, g[-1], None)
    keep = arc <= check_m
    return arc[keep], xz[keep]


def strip(arc, xz, upto, near=4.3):
    """Ground polygon of the corridor (left edge forward, right edge back), from the image bottom to arc `upto`."""
    k = (arc <= upto) & (xz[:, 1] >= near)
    p = xz[k]
    if len(p) < 2:
        return None, None, None
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([t[:, 1], -t[:, 0]], 1)            # right normal
    L, R = p - REACH * n, p + REACH * n
    return p, L, R


def font(sz):
    return ImageFont.truetype(FONT, sz * SS)


def chip(paused):
    s = SS
    f = font(22)
    label = 'paused' if paused else f'×{SPEED}'
    tw = f.getbbox(label)[2]
    icon, gap, padx, h = 20 * s, 7 * s, 12 * s, 34 * s
    w = padx + icon + gap + tw + padx
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=h // 2, fill=(255, 255, 255, 235))
    cy, th = h / 2, 7 * s
    if paused:
        for x in (padx + 2 * s, padx + 10 * s):
            d.rectangle([x, cy - th, x + 4 * s, cy + th], fill=CHIP_FG)
    else:
        for k in range(2):
            x = padx + k * 9 * s
            d.polygon([(x, cy - th), (x + 9 * s, cy), (x, cy + th)], fill=CHIP_FG)
    d.text((padx + icon + gap, cy), label, font=f, fill=CHIP_FG, anchor='lm')
    return im


def caption(d, text, color=(30, 30, 30), alpha=1.0):
    if not text or alpha <= 0:
        return
    f = font(23)
    x0, y0 = 12 * SS, (H - 12) * SS
    tw = d.textlength(text, font=f)
    a = int(235 * alpha)
    d.rounded_rectangle([x0, y0 - 40 * SS, x0 + tw + 28 * SS, y0], radius=9 * SS, fill=(255, 255, 255, a))
    d.text((x0 + 14 * SS, y0 - 20 * SS), text, font=f, fill=color + (int(255 * alpha),), anchor='lm')


def ease(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def compose(base, overlay, paused):
    big = base.resize((W * SS, H * SS), Image.BICUBIC).convert('RGBA')
    big = Image.alpha_composite(big, overlay) if overlay is not None else big
    c = chip(paused)
    big.alpha_composite(c, (W * SS - c.width - 8 * SS, 8 * SS))
    return big.resize((W, H), Image.LANCZOS).convert('RGB')


def paused_overlay(phase, u, ct, ground, speeds, rear, mask):
    """RGBA overlay (supersampled) for pause phase `phase` at progress u in [0, 1]."""
    ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    order = [p for p, _ in PAUSE]
    i = order.index(phase)
    check = float(ct['check_m'])
    shift_total = float(ct['shift_m'])
    shift = shift_total * (ease(u) if phase == 'shift' else (1.0 if i > order.index('shift') else 0.0))
    px = _PATHS[STEP]
    arc, xz = polyline_ground(px, shift)

    # SUV mask (from 'mask' on), red where it sits inside the corridor
    if i >= order.index('mask'):
        a = ease(u) if phase == 'mask' else 1.0
        cols = np.arange(W)
        x_rear = (cols - K['cx']) / FX * rear
        tx = np.interp(rear, xz[:, 1], xz[:, 0])
        inside = np.abs(x_rear - tx) < REACH - TOL
        show_hit = i >= order.index('hit')
        hit_a = (ease(u * 2) if phase == 'hit' else 1.0) if show_hit else 0.0
        rgba = np.zeros((H, W, 4), np.uint8)
        rgba[mask] = MASK + (int(115 * a),)
        if hit_a > 0:
            m2 = mask & inside[None, :]
            if phase == 'shift':
                hit_a *= 1.0
            rgba[m2] = BAD + (int(190 * hit_a + 150 * a * (1 - hit_a)),)
        # outline
        edge = mask & ~(np.roll(mask, 1, 0) & np.roll(mask, -1, 0) & np.roll(mask, 1, 1) & np.roll(mask, -1, 1))
        rgba[edge] = MASK + (int(255 * a),)
        ov.alpha_composite(Image.fromarray(rgba, 'RGBA').resize((W * SS, H * SS), Image.NEAREST))
        any_hit = bool((mask & inside[None, :]).any())
    else:
        any_hit = True

    # corridor
    if i >= order.index('corridor'):
        grow = check * ease(u) if phase == 'corridor' else check
        p, L, R = strip(arc, xz, grow)
        width_label = None
        if p is not None:
            state_col = WHITE
            if i >= order.index('hit'):
                state_col = BAD if any_hit else GOOD
            if phase == 'hit':
                state_col = tuple(int(WHITE[c] + (BAD[c] - WHITE[c]) * ease(u * 2)) for c in range(3))
            poly = np.concatenate([proj(L), proj(R)[::-1]]) * SS
            fill = Image.new('RGBA', ov.size, (0, 0, 0, 0))
            ImageDraw.Draw(fill).polygon([tuple(q) for q in poly], fill=state_col + (70,))
            # the SUV hides the ground strip behind its rear
            occl = Image.fromarray((~mask * 255).astype(np.uint8)).resize(ov.size, Image.NEAREST)
            fill.putalpha(Image.fromarray(np.minimum(np.asarray(fill.getchannel('A')), np.asarray(occl))))
            ov.alpha_composite(fill)
            for e in (L, R):
                pts = proj(e) * SS
                d.line([tuple(q) for q in pts], fill=state_col + (235,), width=3 * SS, joint='curve')
            # width tick across the strip near its start
            j = min(len(p) - 1, int(np.searchsorted(p[:, 1], 6.0)))
            a_, b_ = proj(L[j:j + 1])[0] * SS, proj(R[j:j + 1])[0] * SS
            d.line([tuple(a_), tuple(b_)], fill=state_col + (235,), width=2 * SS)
            width_label = ((b_[0] + 8 * SS, b_[1]), state_col)

    else:
        width_label = None

    # the model's path, drawn as in the site's clips; after the shift, the drawn one stays as a faint ghost
    if phase == 'shift' or i > order.index('shift'):
        amber_path(ov, px, alpha=0.35)
    amber_path(ov, shifted_px(px, shift) if shift else px, frac=ease(u) if phase == 'path' else 1.0)

    if width_label:
        d.text(width_label[0], '1.7 m', font=font(19), fill=width_label[1] + (255,), anchor='lm',
               stroke_width=2 * SS, stroke_fill=(0, 0, 0, 170))

    text = {
        'path': '1  The model draws its path',
        'mask': '2  Obstacles at body height (depth + labels)',
        'corridor': '3  The width the car needs along the path',
        'hit': f"Too close: the SUV is inside it {float(ct['contact_m']):.0f} m ahead",
        'shift': f"4  The path is shifted {abs(shift_total):.1f} m {'right' if shift_total > 0 else 'left'}",
        'clear': 'Clear: the SUV is outside the width the car needs',
    }[phase]
    caption(d, text, color=BAD if phase == 'hit' else (GOOD if phase == 'clear' else (30, 30, 30)),
            alpha=ease(u * 4))
    return ov


def drive(steps, speed):
    """Output frames for sim steps [a, b): each output frame shows the latest sim frame at `speed`x."""
    a, b = steps
    n = int(round((b - a) / HZ / speed * FPS))
    for f in range(n):
        yield a + int(f * speed * HZ / FPS)


def render():
    ct, ground, speeds, rear, mask = load()
    assert ct['cleared'] and ct['side'] == -1 and ct['one_side'] >= 0.85, ct
    frames = []
    for s in drive(T_DRIVE_IN, SPEED):
        frames.append(compose(frame(s), None, False))
    base = frame(STEP, path=None)
    for phase, dur in PAUSE:
        n = int(round(dur * FPS))
        for f in range(n):
            frames.append(compose(base, paused_overlay(phase, f / max(n - 1, 1), ct, ground, speeds, rear, mask), True))
    # drive on: step 58 with the path as the check moved it, then each step's drawn path as in the site's clips
    moved = shifted_px(_PATHS[STEP], float(ct['shift_m']))
    for s in drive(T_DRIVE_OUT, SPEED):
        frames.append(compose(frame(s, path=moved if s == STEP else True), None, False))
    return frames


def encode(frames, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    ff = ffmpeg_bin()
    env = dict(os.environ, LD_LIBRARY_PATH=os.path.dirname(ff))
    p = subprocess.Popen([ff, '-v', 'error', '-y', '-f', 'image2pipe', '-c:v', 'png', '-framerate', str(FPS),
                          '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '20', '-preset', 'slow',
                          '-movflags', '+faststart', path], stdin=subprocess.PIPE, env=env)
    for im in frames:
        buf = io.BytesIO()
        im.save(buf, 'PNG', compress_level=1)
        p.stdin.write(buf.getvalue())
    p.stdin.close()
    assert p.wait() == 0


def main():
    frames = render()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, 'clearance.mp4')
    encode(frames, out)
    # poster: the 'hit' moment
    n_in = len(list(drive(T_DRIVE_IN, SPEED)))
    k = n_in + int(sum(d for _, d in PAUSE[:4]) * FPS) - 5
    frames[k].save(out.replace('.mp4', '.jpg'), quality=88)
    print(out, len(frames), 'frames', f'{len(frames) / FPS:.1f} s')


if __name__ == '__main__':
    main()

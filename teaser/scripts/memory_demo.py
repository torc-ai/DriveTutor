#!/usr/bin/env python3
"""Memory demo for the site's skill panel: drive in, pause on one step, show what the model writes for memory, drive on.

Same source and same pause as clear_demo.py: 'Cars on both sides' (KITTI-360 2800_3000 medium), teacher rep1
(nov13_final_5bed), step 58 (14.5 s). Everything shown comes from that step's logged answer
(log.jsonl attempts[0].raw): contact_px, the lead_vehicle record (distance_m is the harness's back-projection of
contact_px) and the note. The earlier distances in the last phase are the lead distances of steps 54-57 from the same
log, which is what the memory text at step 59 reports.

    python memory_demo.py      # writes ../../static/video/skills/memory.mp4 and memory.jpg
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clear_demo as cd
from clear_demo import SS, W, H, FPS, STEP, SPEED, amber_path, caption, compose, drive, ease, encode, frame, font

MONO = '/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono.ttf'
MONO_B = '/usr/share/fonts/dejavu-sans-mono-fonts/DejaVuSansMono-Bold.ttf'
ACCENT = (242, 169, 59)       # the path's amber
CARD = (18, 18, 20)
INK = (240, 240, 240)
DIM = (165, 165, 170)
KEY = (125, 200, 255)

T_DRIVE_IN = (50, STEP)
T_DRIVE_OUT = (STEP, 70)
PAUSE = [('contact', 1.6), ('record', 2.2), ('note', 2.6), ('history', 2.4)]


def mono(sz, bold=False):
    return ImageFont.truetype(MONO_B if bold else MONO, sz * SS)


def load():
    rows = {r['step']: r for r in map(json.loads, open(f'{cd.RUN}/claude_driver/log.jsonl'))}
    a = rows[STEP]['attempts'][0]['raw']
    past = [(STEP - s, rows[s]['attempts'][0]['raw']['lead_vehicle']['distance_m']) for s in range(STEP - 3, STEP)]
    return a, past


def wrap(d, text, f, width):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=f) > width and cur:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def card(ov, box, title, alpha):
    a = lambda v: int(v * alpha)
    d = ImageDraw.Draw(ov)
    x0, y0, x1, y1 = [v * SS for v in box]
    d.rounded_rectangle([x0, y0, x1, y1], radius=10 * SS, fill=CARD + (a(225),), outline=ACCENT + (a(255),),
                        width=2 * SS)
    d.text((x0 + 14 * SS, y0 + 12 * SS), title, font=mono(17, True), fill=ACCENT + (a(255),), anchor='la')
    return d


def contact_marker(d, xy, u, alpha):
    x, y = xy[0] * SS, xy[1] * SS
    a = int(255 * alpha)
    r = (9 + 10 * (1 - ease(u * 1.5))) * SS
    d.ellipse([x - r, y - r, x + r, y + r], outline=ACCENT + (a,), width=3 * SS)
    d.ellipse([x - 4 * SS, y - 4 * SS, x + 4 * SS, y + 4 * SS], fill=ACCENT + (a,))
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        d.line([(x + dx * 13 * SS, y + dy * 13 * SS), (x + dx * 22 * SS, y + dy * 22 * SS)],
               fill=(255, 255, 255, a), width=2 * SS)


def dashed(d, p, q, fill, width, dash=9, gap=7):
    p, q = np.asarray(p, float), np.asarray(q, float)
    L = np.linalg.norm(q - p)
    t = 0.0
    while t < L:
        a, b = p + (q - p) * t / L, p + (q - p) * min(t + dash * SS, L) / L
        d.line([tuple(a), tuple(b)], fill=fill, width=width)
        t += (dash + gap) * SS


def paused_overlay(phase, u, ans, past):
    ov = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    order = [p for p, _ in PAUSE]
    i = order.index(phase)
    lv = ans['lead_vehicle']
    cx, cy = lv['contact_px']
    dist = float(lv['distance_m'])

    amber_path(ov, cd._PATHS[STEP])

    # 1  contact pixel, and the distance the harness gets from it
    a1 = ease(u * 2.5) if phase == 'contact' else 1.0
    contact_marker(d, (cx, cy), u if phase == 'contact' else 1.0, a1)
    if i > 0 or u > 0.35:
        a_d = ease((u - 0.35) * 3) if phase == 'contact' else 1.0
        ego = (cd.K['cx'] * SS, (H - 2) * SS)
        dashed(d, ego, (cx * SS, (cy + 16) * SS), (255, 255, 255, int(220 * a_d)), 2 * SS)
        d.text(((cx - 26) * SS, (cy + 2) * SS), f'({cx}, {cy})', font=mono(16, True),
               fill=(255, 255, 255, int(255 * a1)), anchor='rm', stroke_width=2 * SS, stroke_fill=(0, 0, 0, 200))
        mid = (ego[0] + 0.7 * (cx * SS - ego[0]) + 16 * SS, ego[1] + 0.7 * ((cy + 16) * SS - ego[1]))
        d.text(mid, f'{dist:.1f} m', font=font(19), fill=(255, 255, 255, int(255 * a_d)), anchor='lm',
               stroke_width=2 * SS, stroke_fill=(0, 0, 0, 200))

    # 2  the lead_vehicle record
    rec_box = (12, 12, 322, 178)
    if i >= order.index('record'):
        a2 = ease(u * 3) if phase == 'record' else 1.0
        dd = card(ov, rec_box, 'lead_vehicle', a2)
        rows = [('present', 'true'), ('contact_px', f'[{cx}, {cy}]'), ('in_my_lane', str(lv['in_my_lane']).lower()),
                ('state', lv['state'])]
        f = mono(16)
        for k, (key, val) in enumerate(rows):
            y = (52 + 29 * k) * SS
            dd.text((26 * SS, y), key, font=f, fill=KEY + (int(255 * a2),), anchor='la')
            dd.text((150 * SS, y), val, font=f, fill=INK + (int(255 * a2),), anchor='la')
        # leader from the card's contact_px row to the marker
        dashed(d, ((rec_box[2] - 6) * SS, 92 * SS), ((cx - 14) * SS, (cy - 12) * SS),
               ACCENT + (int(200 * a2),), 2 * SS, dash=6, gap=6)

    # 3  the note
    note_box = (420, 54, 788, 0)
    if i >= order.index('note'):
        a3 = ease(u * 3) if phase == 'note' else 1.0
        f = font(17)
        lines = wrap(d, ans['note'], f, (note_box[2] - note_box[0] - 28) * SS)
        box = (note_box[0], note_box[1], note_box[2], note_box[1] + 54 + 25 * len(lines))
        dd = card(ov, box, 'note', a3)
        for k, line in enumerate(lines):
            dd.text(((box[0] + 14) * SS, (box[1] + 48 + 25 * k) * SS), line, font=f,
                    fill=INK + (int(255 * a3),), anchor='la')

    # 4  both come back next step, with the earlier distances
    if phase == 'history':
        a4 = ease(u * 3)
        dd = card(ov, (12, 188, 276, 290), 'next step: memory', a4)
        f = mono(15)
        s = '  '.join(f'{v:.1f}' for _, v in past) + f'  {dist:.1f} m'
        dd.text((26 * SS, 226 * SS), 'lead distances, last 1 s', font=font(15), fill=DIM + (int(255 * a4),), anchor='la')
        dd.text((26 * SS, 254 * SS), s, font=f, fill=INK + (int(255 * a4),), anchor='la')

    text = {
        'contact': '1  The model marks where the car ahead meets the road',
        'record': '2  It records the lead vehicle',
        'note': '3  It writes a one-line note',
        'history': 'Both come back next step, with the last distances',
    }[phase]
    caption(d, text, alpha=ease(u * 4))
    return ov


def render():
    ans, past = load()
    frames = [compose(frame(s), None, False) for s in drive(T_DRIVE_IN, SPEED)]
    base = frame(STEP, path=None)
    for phase, dur in PAUSE:
        n = int(round(dur * FPS))
        for f in range(n):
            frames.append(compose(base, paused_overlay(phase, f / max(n - 1, 1), ans, past), True))
    frames += [compose(frame(s), None, False) for s in drive(T_DRIVE_OUT, SPEED)]
    return frames


def main():
    frames = render()
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(cd.OUT, 'memory.mp4')
    encode(frames, out)
    n_in = len(list(drive(T_DRIVE_IN, SPEED)))
    k = n_in + int(sum(d for _, d in PAUSE[:3]) * FPS) - 5      # poster: all three items on screen
    frames[k].save(out.replace('.mp4', '.jpg'), quality=88)
    print(out, len(frames), 'frames', f'{len(frames) / FPS:.1f} s')


if __name__ == '__main__':
    main()

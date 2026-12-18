"""Data for the DistillAnim composition (animated "teacher-student distillation" figure).

Writes the front image the teacher was given (claude_driver/inputs/NNNN_front.png: harness overlay only,
no debug text, no BEV inset) with the path it drew (yellow) and its intermediate goal (magenta) into
public/distill/, drawn as in clean_explainer.py's claude_view (the V11 supplementary video), and writes
src/distillData.ts with each step's reasoning caption and planned speed.

Source: V11 of the supplementary videos (HUGSIM kitti360-1820_2020-medium-01, teacher with the
BEV-turn skill, run claude_ablo11_bevturn_c5cf). Video time 0:09 of V11 is sim time 13.0 s
(the clip starts at t0 = 4.0 s, real time), i.e. step 52 at 4 Hz.

Run with the hugsim venv (needs PIL), e.g. /mnt/ebs/venvs/hugsim/bin/python:
    python scripts/distill_anim_data.py
"""
import json
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

RUN = Path('/mnt/efs/data/AgenticDriver/agentic_driver_data/trials/adam-nov15-ablation/eval/'
           'claude_ablo11_bevturn_c5cf_claude-opus-5-5/0000_1820_2020_medium_01')
HERE = Path(__file__).resolve().parent.parent
OUT_IMG = HERE / 'public' / 'distill'
OUT_TS = HERE / 'src' / 'distillData.ts'

SNAPSHOTS = [20, 36]          # earlier log entries shown after the zoom-out (t = 5.0 s, 9.0 s)
HERO = list(range(52, 71))    # t = 13.0 .. 17.5 s, the clip that plays
STUDENT = list(range(36, 101))  # raw front camera, t = 9.0 .. 25.0 s, played at 2x under "Student Model"
#   (it is the teacher's footage, used only to illustrate a driving policy)


def answer(entry):
    att = entry['attempts'][int(entry.get('accepted_attempt') or 0)]
    raw = att.get('raw') or {}
    return json.loads(raw) if isinstance(raw, str) else raw


def poly(d, pts, color, width):
    pts = [tuple(map(float, p)) for p in pts]
    if len(pts) > 1:
        d.line(pts, fill=color, width=width, joint='curve')
    for x, y in pts:
        d.ellipse([x - width, y - width, x + width, y + width], fill=color, outline=(20, 20, 20))


def teacher_view(step, entry):
    """inputs/NNNN_front.png + drawn path + intermediate goal (same as clean_explainer.claude_view)."""
    im = Image.open(RUN / 'claude_driver' / 'inputs' / f'{step:04d}_front.png').convert('RGB')
    a = answer(entry)
    d = ImageDraw.Draw(im)
    if a.get('path_px'):
        poly(d, a['path_px'], (255, 214, 0), 4)
    if a.get('use_intermediate_goal') and a.get('intermediate_goal_px'):
        x, y = a['intermediate_goal_px']
        for r in (13, 12, 11):
            d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 60, 220), width=2)
        d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 60, 220))
    return im


def reason(entry):
    att = entry['attempts'][int(entry.get('accepted_attempt') or 0)]
    return (att.get('raw') or {})['reason'].strip()


def main():
    log = [json.loads(line) for line in open(RUN / 'claude_driver' / 'log.jsonl')]
    by_step = {int(e['step']): e for e in log}
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    steps = {}
    for s in SNAPSHOTS + HERO:
        e = by_step[s]
        teacher_view(s, e).save(OUT_IMG / f'{s:04d}.jpg', quality=95)
        steps[s] = {'t': float(e['timestamp']), 'reason': reason(e), 'speed': round(float(e['plan_speeds'][0]), 1)}

    (OUT_IMG / 'raw').mkdir(exist_ok=True)
    for s in STUDENT:
        shutil.copyfile(RUN / 'claude_driver' / 'cameras' / f'{s:04d}_CAM_FRONT.jpg', OUT_IMG / 'raw' / f'{s:04d}.jpg')

    ts = ['// Written by scripts/distill_anim_data.py; do not edit by hand.',
          f'// Source run: {RUN}',
          'export type Step = {t: number; reason: string; speed: number};',
          f'export const SNAPSHOTS = {json.dumps(SNAPSHOTS)};',
          f'export const HERO = {json.dumps(HERO)};',
          f'export const STUDENT = {json.dumps(STUDENT)};',
          'export const STEPS: Record<number, Step> = ' + json.dumps(steps, indent=2, ensure_ascii=False) + ';',
          '']
    OUT_TS.write_text('\n'.join(ts))
    print(f'wrote {OUT_TS} and {len(steps)} frames to {OUT_IMG}')


if __name__ == '__main__':
    main()

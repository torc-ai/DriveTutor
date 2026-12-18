// Revision 6: one student slide in two stages. Four pairs from the supplementary student grids
// (v3/videos/s1-students__*__grid.mp4), Original VLA (ReCogDrive-VLM-2B base) | Student VLA (distilled on teacher
// rollouts). Stage 1: the 039 pair plays alone while the other rows wait (dimmed, first frame). Stage 2: 1820, 054b and
// a100665e play together and the scores appear. HUGSIM rows: ft_teacher (the supp grids' student), x2 / x4 marked;
// Alpasim row: recogdrive2bvlmft-texec at 1x (10 Hz). Scores: paper sec 5 l.260/263.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {Badge, Clip, clamp, clipState, sp} from './components';
import {CLIPS} from './clipsMeta';
import {STUDENT_HD} from './numbers';
import {ARROW, C, FX, R, SW, ty} from './theme';
import {EX6} from './timeline4';

const ALPASIM = {base: 53.9, finetuned: 63.6}; // r18: full Alpasim val (curated_val, 441 scenes): base run 0713 53.9; teacher-exec student mean of seeds 42/43/44 = 63.6 +- 0.8 (paper being updated to these)
const G = {x: 40, y: 146, gap: 10, tw: 494, th: 240}; // r20: header 80, taller tiles, scores lower
type Row = {bench: string; base: string; ft: string; fail: string; failAt?: number; ok: string; start: number};
const ROWS: Row[] = [
  {bench: 'HUGSIM', base: 'r6_039_base', ft: 'r7_039_ft', fail: 'collision', ok: 'completed', start: EX6.c1},
  {bench: 'HUGSIM', base: 'r6_1820_base', ft: 'r17_1820_ft', fail: 'collision', ok: 'completed', start: EX6.c2},
  {bench: 'Alpasim', base: 'r15_56bf_base', ft: 'r17_56bf_ft', fail: 'off road', ok: 'takes the roundabout', start: EX6.c2},
  {bench: 'Alpasim', base: 'r15_4951_base', ft: 'r17_4951_ft', fail: 'off road', ok: 'makes the turn', start: EX6.c2},
];

const Tile: React.FC<{r: Row; row: number; base: boolean}> = ({r, row, base}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const slot = base ? r.base : r.ft;
  const endAt = base ? r.failAt ?? r.start + CLIPS[slot].frames - 1 : r.start + CLIPS[slot].frames - 1;
  const ended = f >= endAt;
  const hit = sp(f, endAt, fps, {damping: 13, stiffness: 160});
  const flash = base ? interpolate(f, [endAt, endAt + 5, endAt + 20], [0, 0.55, 0], clamp) : 0;
  const enter = sp(f, EX6.start + row * 3 + (base ? 0 : 2), fps, {damping: 20, stiffness: 110});
  // waiting rows are dimmed until their stage starts
  const wake = row === 0 ? 1 : sp(f, r.start - 8, fps, {damping: 24, stiffness: 200});
  const st = clipState(slot, r.start, f);
  const ff = st.started && !st.ended && st.speed > 1.5;
  const frozen = base && f >= r.start + CLIPS[slot].frames - 1;
  return (
    <div style={{position: 'absolute', left: G.x + (base ? 0 : G.tw + G.gap), top: G.y + row * (G.th + G.gap), width: G.tw, height: G.th, borderRadius: R.tile, overflow: 'hidden', border: `${SW.tile}px solid ${base ? (ended ? C.red : C.frame) : ended ? C.teal : C.frame}`, boxShadow: FX.tileShadow, opacity: enter, transform: `translateY(${(1 - enter) * 40}px)`}}>
      <div style={{position: 'absolute', inset: 0, filter: frozen ? 'grayscale(1)' : undefined}}>
        <Clip slot={slot} start={r.start} position="50% 62%" />
      </div>
      <div style={{position: 'absolute', inset: 0, background: C.wait, opacity: 0.62 * (1 - wake)}} />
      <div style={{position: 'absolute', inset: 0, background: C.red, opacity: flash, mixBlendMode: 'screen'}} />
      {base && <span style={{position: 'absolute', left: 10, top: 10, padding: '4px 10px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow, ...ty('ui', 22), color: C.head}}>{r.bench}</span>}
      {ff && <span style={{position: 'absolute', right: 10, top: 10, padding: '2px 8px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow, ...ty('ui', 18), color: C.amberL}}>▶▶ ×{Math.round(st.speed)}</span>}
      <div style={{position: 'absolute', right: 10, bottom: 10, opacity: ended ? Math.min(1, hit * 2) : 0, transform: `scale(${0.6 + 0.4 * hit})`, transformOrigin: '100% 100%'}}>
        <Badge ok={!base} text={base ? r.fail : r.ok} size={24} />
      </div>
    </div>
  );
};

const Score: React.FC<{label: string; a: number; b: number}> = ({label, a, b}) => (
  <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
    <span style={{...ty('body', 32), color: C.head}}>{label}</span>
    <span style={{...ty('num', 50, 1), color: C.tealL, whiteSpace: 'nowrap'}}>
      <span style={{color: C.muted}}>{a.toFixed(1)}</span> <span style={{fontFamily: ARROW, fontSize: '0.75em'}}>→</span> {b.toFixed(1)}
    </span>
  </div>
);

export const Examples6: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < EX6.start - 4 || f > EX6.out + 24) return null;
  const exit = sp(f, EX6.out, fps, {damping: 22, stiffness: 100});
  const head = sp(f, EX6.start, fps, {damping: 24, stiffness: 200});
  const num = sp(f, EX6.score, fps, {damping: 24, stiffness: 260});
  return (
    <AbsoluteFill style={{opacity: 1 - exit, filter: exit > 0.01 ? `blur(${exit * 14}px)` : undefined}}>
      <div style={{position: 'absolute', left: G.x, width: G.tw, top: 80, ...ty('ui', 38), color: C.head, opacity: head}}>Original VLA</div>
      <div style={{position: 'absolute', left: G.x + G.tw + G.gap, width: G.tw, top: 80, ...ty('ui', 38), color: C.tealL, opacity: head}}>Student VLA</div>
      {ROWS.map((r, i) => (
        <React.Fragment key={i}>
          <Tile r={r} row={i} base />
          <Tile r={r} row={i} base={false} />
        </React.Fragment>
      ))}
      {f >= EX6.score && (
        <div style={{position: 'absolute', left: 44, right: 44, top: 1160, display: 'flex', flexDirection: 'column', gap: 12, opacity: Math.min(1, num * 1.4), transform: `translateY(${(1 - num) * 12}px)`}}>
          <Score label="HUGSIM driving score" a={STUDENT_HD.base} b={STUDENT_HD.finetuned} />
          <Score label="Alpasim score" a={ALPASIM.base} b={ALPASIM.finetuned} />
        </div>
      )}
    </AbsoluteFill>
  );
};

// Revision 4, beat 6: Claude's drives -> two labelled streams (trajectory, reasoning) = the training labels -> student VLA.
// Fact: the 50.9 student (ft_teacher_rewind) was fine-tuned on teacher rollouts with reasoning + executed trajectory.
import React from 'react';
import {AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig} from 'remotion';
import {Clip, clamp, sp} from './components';
import {C, FX, R, SW, ty} from './theme';
import {DIST} from './timeline4';

const G = {x: 40, y: 150, gap: 12, tw: 494, th: 290}; // r20: taller tiles, chips/block/caption moved down
const CHIP = [{x: 110, y: 790, w: 330, label: 'trajectory', col: FX.particle.from}, {x: 640, y: 790, w: 330, label: 'reasoning', col: FX.particle.reason}];
const CH = 76;
const BLOCK = {x: 240, y: 942, w: 600, h: 130};
const mix = (a: number[], b: number[], p: number) => a.map((v, i) => Math.round(v + (b[i] - v) * p));

const TrajIcon: React.FC = () => (
  <svg width="40" height="30" viewBox="0 0 40 30"><path d="M4 26 C 14 24, 18 14, 36 4" stroke={C.amber} strokeWidth="4" fill="none" strokeLinecap="round" /><circle cx="4" cy="26" r="3.5" fill={C.amber} /><circle cx="36" cy="4" r="3.5" fill={C.amber} /></svg>
);
const ReasonIcon: React.FC = () => (
  <svg width="36" height="32" viewBox="0 0 36 32"><path d="M3 4 h30 v18 h-18 l-7 7 v-7 h-5 z" stroke={C.tag} strokeWidth="3.2" fill="none" strokeLinejoin="round" /><path d="M9 11 h18 M9 16 h12" stroke={C.tag} strokeWidth="3" strokeLinecap="round" /></svg>
);

// r23: the heading and a one-line explanation hold big and centred, then the heading slides up to the top-left
// (shrinking to the r22 size) while the explanation fades, and the clips come in.
const Heading: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const inn = sp(f, DIST.label, fps, {damping: 24, stiffness: 160});
  const m = sp(f, DIST.move, fps, {damping: 24, stiffness: 80});
  const fade = Math.min(1, inn * 1.4);
  return (
    <>
      <div style={{position: 'absolute', left: lerp(540, 40, m), top: lerp(548, 84, m), transform: `translateX(${-50 * (1 - m)}%) translateY(${(1 - inn) * 18}px)`, whiteSpace: 'nowrap', ...ty('display', lerp(58, 40, m), 1.15), color: C.amberL, opacity: fade}}>
        Distillation into a VLA student
      </div>
      <div style={{position: 'absolute', left: 60, right: 60, top: 640 - 60 * m, textAlign: 'center', textWrap: 'balance', ...ty('body', 40, 1.3), color: C.text, opacity: fade * (1 - Math.min(1, m * 2.5)), transform: `translateY(${(1 - inn) * 18}px)`}}>
        DriveTutor's demonstrations teach a compact student to drive.
      </div>
    </>
  );
};
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

export const Distill4: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t0 = DIST.start;
  if (f < t0 - 20 || f > DIST.out + 24) return null;
  const enter = sp(f, t0 - 18, fps, {damping: 20, stiffness: 110});
  const exit = sp(f, DIST.out, fps, {damping: 22, stiffness: 100});
  const chipIn = sp(f, DIST.chips, fps, {damping: 20, stiffness: 160});
  const blockIn = sp(f, DIST.block, fps, {damping: 16, stiffness: 110});
  const parts: React.ReactNode[] = [];
  let arrivals = 0;
  for (let c = 0; c < 4; c++) {
    for (let j = 0; j < 12; j++) {
      const k = j % 2; // stream: 0 trajectory, 1 reasoning
      const birth = DIST.chips + 4 + j * 4 + random(`b${c}-${j}`) * 4;
      const life = 44 + random(`l${c}-${j}`) * 10;
      const age = (f - birth) / life;
      if (age >= 1) arrivals += 1;
      if (age < 0 || age >= 1) continue;
      const sx = G.x + (c % 2) * (G.tw + G.gap) + 40 + random(`x${c}-${j}`) * (G.tw - 80);
      const sy = G.y + Math.floor(c / 2) * (G.th + G.gap) + G.th;
      const mx = CHIP[k].x + 40 + random(`m${c}-${j}`) * (CHIP[k].w - 80);
      const my = CHIP[k].y + CH / 2;
      const ex = BLOCK.x + 80 + random(`e${c}-${j}`) * (BLOCK.w - 160);
      const ey = BLOCK.y + 6;
      const e = age * age * (3 - 2 * age);
      const [x, y] = e < 0.5 ? [sx + (mx - sx) * e * 2, sy + (my - sy) * e * 2] : [mx + (ex - mx) * (e - 0.5) * 2, my + (ey - my) * (e - 0.5) * 2];
      const col3 = e < 0.5 ? CHIP[k].col : mix(CHIP[k].col, FX.particle.to, (e - 0.5) * 2);
      const op = interpolate(age, [0, 0.1, 0.9, 1], [0, 1, 1, 0], clamp);
      parts.push(<div key={`${c}-${j}`} style={{position: 'absolute', left: x - 5, top: y - 5, width: 10, height: 10, borderRadius: R.dot, background: `rgb(${col3.join(',')})`, opacity: op, boxShadow: `0 0 14px rgba(${col3.join(',')},${FX.particle.glow})`}} />);
    }
  }
  const absorb = Math.min(1, arrivals / 48);
  const cap = sp(f, DIST.cap, fps, {damping: 24, stiffness: 260});
  return (
    <AbsoluteFill style={{opacity: enter * (1 - exit), filter: enter < 0.99 || exit > 0.01 ? `blur(${(1 - enter) * 12 + exit * 14}px)` : undefined}}>
      <Heading />
      {[1, 2, 3, 4].map((n, c) => {
        const p = sp(f, DIST.tiles - 16 + c * 2, fps, {damping: 18, stiffness: 120});
        return (
          <div key={c} style={{position: 'absolute', left: G.x + (c % 2) * (G.tw + G.gap), top: G.y + Math.floor(c / 2) * (G.th + G.gap), width: G.tw, height: G.th, borderRadius: R.tile, overflow: 'hidden', border: `${SW.tile}px solid ${C.amber}`, boxShadow: FX.tileShadow, opacity: p, transform: `translateY(${(1 - p) * -40}px)`}}>
            <Clip slot={({1: 'r11_dc_1290', 2: 'r11_dc_342571', 4: 'r11_dc_5240'} as Record<number, string>)[n] ?? `r6_distill_${n}`} start={DIST.tiles - 6} />
            <span style={{position: 'absolute', right: 10, top: 10, padding: '2px 8px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow, ...ty('ui', 17), color: C.amberL}}>▶▶ ×2</span>
          </div>
        );
      })}
      {parts}
      {CHIP.map((ch, k) => (
        <div key={k} style={{position: 'absolute', left: ch.x, top: ch.y, width: ch.w, height: CH, borderRadius: R.block, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 16, background: C.panel, border: `${SW.block}px solid ${k === 0 ? C.amber : C.tag}`, boxShadow: FX.scrimShadow, opacity: chipIn, transform: `scale(${0.9 + 0.1 * chipIn})`}}>
          {k === 0 ? <TrajIcon /> : <ReasonIcon />}
          <span style={{...ty('code', 38), color: k === 0 ? C.amberL : C.tag}}>{ch.label}</span>
        </div>
      ))}
      <div
        style={{
          position: 'absolute', left: BLOCK.x, top: BLOCK.y, width: BLOCK.w, height: BLOCK.h, borderRadius: R.block, boxSizing: 'border-box', display: 'flex', alignItems: 'center', justifyContent: 'center',
          background: FX.blockBg(absorb), border: `${SW.block}px solid ${C.teal}`, boxShadow: FX.blockShadow(absorb),
          opacity: blockIn, transform: `scale(${0.88 + 0.12 * blockIn})`,
        }}
      >
        <span style={{...ty('display', 58), color: C.tealL}}>student VLA</span>
      </div>
      <div style={{position: 'absolute', left: 40, right: 40, top: 1112, textAlign: 'center', ...ty('body', 40), fontWeight: 500, color: C.tealL, opacity: Math.min(1, cap * 1.4), transform: `translateY(${(1 - cap) * 12}px)`}}>
        No frontier model at inference.
      </div>
    </AbsoluteFill>
  );
};

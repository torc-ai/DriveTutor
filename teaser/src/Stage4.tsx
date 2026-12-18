// Revision 5, beats 1-5: 1 typed prompt (stays on top) -> 2 base harness (2x2 ablo01 tiles fail) -> skill discovery
// caption + 2 skills: back-off, gap readout (model view) -> full harness, all 10 skills (A and P flip; the pass demo
// of r4 is cut, P's flip is a full-harness teacher run that completes the scene).
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Badge, Clip, Kinetic, clamp, clipState, countTo, sp} from './components';
import {CLIPS} from './clipsMeta';
import {LADDER} from './numbers';
import {ARROW, C, FX, R, SW, ty} from './theme';
import {B1, B2, CPS, DISC, FULL, INTRO, INTRO_LOGO_SPEED, K1, K1x, K3, K3x, PROMPT_LINES, TYPE_END} from './timeline4';
import {LOGO_BABY_SVG} from './logoBaby';

const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const WIN_B1 = {x: 40, y: 18, w: 1000, h: 296}; // r4: prompt sits on top and stays readable through beat 2
const HEAD = {x: 40, y: 40, w: 1000, h: 88};
const GRID = {x: 40, y: 322, gap: 12, tw: 494, th: 278};
const BIG = {x: 40, y: 322, w: 1000, h: 568};
const FOOT_Y = 930;

// text that fades/rises in quickly and then sits still until `out`
const Still: React.FC<{at: number; out?: number; children: React.ReactNode; style?: React.CSSProperties}> = ({at, out, children, style}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = sp(f, at, fps, {damping: 24, stiffness: 260});
  const o = out === undefined ? 0 : sp(f, out, fps, {damping: 24, stiffness: 260});
  if (f < at) return null;
  return <div style={{opacity: Math.min(1, p * 1.4) * (1 - o), transform: `translateY(${(1 - p) * 14}px)`, ...style}}>{children}</div>;
};

// ------------------------------------------------------------------ beat 1 window -> header bar
// The prompt is a faithful abridgement of the actions-only (ablo01) prompt: system prompt "You are the driver of a car.
// You see the image of its front camera ... You control the car with one motion command per answer" and the step
// prompt of scene A step 0 "Navigation command: go straight. The car is moving at 1.0 m/s." Typed fast, then still.
const typedAt = (f: number) => {
  // characters typed per line at frame f (a 4-frame pause after each line)
  let t = Math.max(0, f - B1.typeStart);
  return PROMPT_LINES.map((l) => {
    const need = l.text.length / CPS + 4;
    const n = Math.min(l.text.length, Math.floor(t * CPS));
    t = Math.max(0, t - need);
    return n;
  });
};

const Window: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const m = sp(f, B1.move, fps, {damping: 22, stiffness: 70});
  const g = {x: lerp(WIN_B1.x, HEAD.x, m), y: lerp(WIN_B1.y, HEAD.y, m), w: lerp(WIN_B1.w, HEAD.w, m), h: lerp(WIN_B1.h, HEAD.h, m)};
  const amber = sp(f, K1.start, fps);
  const typed = typedAt(f);
  const cur = typed.findIndex((n, i) => n < PROMPT_LINES[i].text.length);
  const curLine = cur === -1 ? PROMPT_LINES.length - 1 : cur;
  const showCaret = f < TYPE_END + 10;
  const chipP = sp(f, B1.typeStart + PROMPT_LINES[0].text.length / CPS, fps, {damping: 16, stiffness: 220});
  return (
    <div
      style={{
        position: 'absolute', left: g.x, top: g.y, width: g.w, height: g.h, borderRadius: R.win, background: C.panel, overflow: 'hidden',
        border: `${SW.win}px solid ${amber > 0.5 ? C.amber : C.line}`, boxShadow: FX.winShadow(amber),
      }}
    >
      <div style={{height: 84, display: 'flex', alignItems: 'center', padding: '0 28px', ...ty('ui', 32), color: C.head, borderBottom: m < 0.9 ? `1px solid ${C.line2}` : undefined}}>
        Frontier model
      </div>
      {m < 0.98 && (
        <div style={{padding: '10px 24px', opacity: 1 - m}}>
          <div style={{padding: '14px 24px', borderRadius: R.bubble, background: C.bubble, height: 168, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', gap: 6}}>
            {PROMPT_LINES.map((l, i) => {
              if (i > curLine) return null;
              const txt = l.text.slice(0, typed[i]);
              return (
                <div key={i} style={{...(l.mono ? ty('code', 31, 1.4) : ty('body', 32, 1.3)), color: l.mono ? C.muted : C.text, whiteSpace: 'nowrap'}}>
                  {txt}
                  {l.chip && typed[i] >= l.text.length && (
                    <span style={{display: 'inline-block', marginLeft: 14, padding: '2px 12px', borderRadius: R.chip, background: C.tagBg, ...ty('code', 30), color: C.tag, boxShadow: `0 0 0 ${SW.thumb}px ${C.tag}`, opacity: chipP, transform: `scale(${0.7 + 0.3 * chipP})`}}>&lt;front camera image&gt;</span>
                  )}
                  {showCaret && i === curLine && <span style={{color: C.amber, opacity: f > TYPE_END && Math.floor(f / 8) % 2 ? 0 : 1}}>▍</span>}
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
};

const Thumb: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const out = sp(f, B2.rise + 4, fps, {damping: 22, stiffness: 120});
  if (out > 0.99) return null;
  // r21: the image appears with the <front camera image> token (same spring as the chip in the prompt)
  const inn = sp(f, B1.typeStart + PROMPT_LINES[0].text.length / CPS, fps, {damping: 18, stiffness: 140});
  const push = 1; // r7: no push-in
  return (
    <div
      style={{
        position: 'absolute', left: 40, top: 470, width: 1000, height: 640, // r20: full width, fills the space under the prompt
        borderRadius: R.thumb, overflow: 'hidden', border: `${SW.thumb + 1}px solid ${C.tag}`,
        opacity: inn * (1 - out), transform: `scale(${push * (0.94 + 0.06 * inn) * (1 - 0.3 * out)}) translateY(${30 * (1 - inn) - 60 * out}px)`, boxShadow: FX.thumbShadow,
      }}
    >
      <Img src={staticFile('img/cam_front.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    </div>
  );
};

// ------------------------------------------------------------------ captions (skill name + one line)
// propose -> test -> keep cycle, drawn as a small three-arrow loop (no words)
const LoopGlyph: React.FC = () => {
  const f = useCurrentFrame();
  const rot = (f * 1.2) % 360;
  return (
    <svg width="56" height="56" viewBox="0 0 56 56" style={{flex: 'none', transform: `rotate(${rot}deg)`}}>
      {[0, 120, 240].map((a) => (
        <g key={a} transform={`rotate(${a} 28 28)`}>
          <path d="M28 6 A22 22 0 0 1 47 17" stroke={C.amber} strokeWidth="5" fill="none" strokeLinecap="round" />
          <path d="M49 10 L48 19 L40 16" stroke={C.amber} strokeWidth="4.5" fill="none" strokeLinecap="round" strokeLinejoin="round" />
        </g>
      ))}
    </svg>
  );
};
const Captions: React.FC = () => (
  <>
    <Intro />
    <IntroLogo />
    <div style={{position: 'absolute', left: 44, right: 44, top: 930}}>
      <Still at={DISC.at} out={DISC.out}>
        <div style={{display: 'flex', alignItems: 'center', gap: 18}}>
          <LoopGlyph />
          <div style={{...ty('display', 46, 1.15), color: C.text, whiteSpace: 'nowrap'}}>Skill discovery: AI co-scientist loop</div>
        </div>
        <div style={{marginTop: 14, ...ty('body', 36, 1.3), color: C.muted}}>Coding agents propose, test, keep skills.</div>
      </Still>
    </div>
    <div style={{position: 'absolute', left: 44, right: 44, top: 158}}>
      <SkillCaption at={K1.capIn} out={K1x.ret + 14} name="back-off maneuver" line="Backs away from a car coming toward it." />
      <SkillCaption at={K3.capIn} out={K3x.ret + 14} name="gap readout" line="Measures the gap, then squeezes through." />
    </div>
  </>
);
// r23: "DriveTutor" + its definition appear big and centred over the dimmed grid, then slide down into the caption slot
// at the bottom (left-aligned, the r22 size) as the skill beat starts. Each line moves on its own from centred
// (left 540, translateX -50 %) to left-aligned (left 44); the font size shrinks with the move.
const Intro: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < INTRO.at) return null;
  const inn = sp(f, INTRO.at, fps, {damping: 24, stiffness: 160});
  const m = sp(f, INTRO.move, fps, {damping: 24, stiffness: 80});
  const o = sp(f, INTRO.out, fps, {damping: 24, stiffness: 260});
  // r30: both lines are typed out with the prompt's amber caret while the icon animation plays (title, a beat, then the
  // definition); the untyped rest is laid out transparent so the centred lines do not shift as they grow.
  const T0 = INTRO.at + 6;
  const typedN = (start: number, cpf: number, n: number) => Math.max(0, Math.min(n, Math.floor((f - start) * cpf)));
  const TITLE = 'DriveTutor';
  const BODY = 'A harness that equips a frontier model with driving skills.';
  const nT = typedN(T0, 0.5, TITLE.length);
  const B0 = T0 + TITLE.length / 0.5 + 10;
  const nB = typedN(B0, 1.2, BODY.length);
  const typingEnd = B0 + BODY.length / 1.2;
  const caretOn = f < INTRO.move && (f < typingEnd || Math.floor(f / 8) % 2 === 0);
  const typedText = (text: string, n: number, caret: boolean) => (
    <>
      {text.slice(0, n)}
      {caret && <span style={{display: 'inline-block', width: 0, overflow: 'visible', color: C.amber}}>▍</span>}
      <span style={{color: 'transparent'}}>{text.slice(n)}</span>
    </>
  );
  const line = (text: React.ReactNode, role: 'display' | 'body', px0: number, px1: number, y0: number, y1: number, color: string) => (
    <div
      style={{
        position: 'absolute', left: lerp(540, 44, m), top: lerp(y0, y1, m), transform: `translateX(${-50 * (1 - m)}%) translateY(${(1 - inn) * 18}px)`,
        zIndex: 21, whiteSpace: 'nowrap', ...ty(role, lerp(px0, px1, m), role === 'display' ? 1.15 : 1.3), color, opacity: Math.min(1, inn * 1.4) * (1 - o),
      }}
    >
      {text}
    </div>
  );
  return (
    <>
      {line(typedText(TITLE, nT, caretOn && nT < TITLE.length || (caretOn && nB === 0 && f < B0)), 'display', 92, 46, 470, 930, C.amberL)}
      {line(typedText(BODY, nB, caretOn && f >= B0), 'body', 35, 34, 600, 997, C.text)}
    </>
  );
};
// r29: the animated project icon above "DriveTutor" while the intro is centred; it fades out (and rises a little) as the
// two lines slide down to the caption slot. Its CSS animations are paused with delays shifted by --t (logoBaby.ts),
// so every rendered frame is deterministic.
const IntroLogo: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = Math.max(0, (f - INTRO.at) / fps) * INTRO_LOGO_SPEED;
  const inn = sp(f, INTRO.at, fps, {damping: 24, stiffness: 160});
  const m = sp(f, INTRO.move, fps, {damping: 24, stiffness: 80});
  const vis = f >= INTRO.at && m < 0.98;
  if (!vis) return null;
  const size = 300;
  return (
    <div
      style={{
        ['--t' as string]: `${t.toFixed(4)}s`,
        position: 'absolute', left: 540 - size / 2, top: 130, width: size, height: size, zIndex: 21,
        opacity: Math.min(1, inn * 1.4) * Math.max(0, 1 - m * 1.8), transform: `translateY(${(1 - inn) * 18 - 60 * m}px) scale(${1 - 0.15 * m})`,
      }}
      dangerouslySetInnerHTML={{__html: LOGO_BABY_SVG}}
    />
  );
};
// veil over the grid and prompt while the intro is centred
const IntroVeil: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const a = sp(f, INTRO.at - 4, fps, {damping: 24, stiffness: 160}) - sp(f, INTRO.move, fps, {damping: 24, stiffness: 80});
  if (a <= 0.005) return null;
  return <div style={{position: 'absolute', left: 0, right: 0, top: -200, bottom: -200, zIndex: 20, background: C.bg, opacity: 0.86 * a}} />;
};
const SkillCaption: React.FC<{at: number; out: number; name: string; line: string}> = ({at, out, name, line}) => (
  <div style={{position: 'absolute', left: 0, right: 0, top: 0}}>
    <Still at={at} out={out}>
      <div style={{...ty('display', 56, 1.1), color: C.amberL}}>+ {name}</div>
      <div style={{marginTop: 14, ...ty('body', 36), color: C.text}}>{line}</div>
    </Still>
  </div>
);

// ------------------------------------------------------------------ tiles
type Box = {x: number; y: number; w: number; h: number};
type TileSpec = {
  base: string; fix: string; fail: string; col: number; row: number; failAt: number; flip: number; fixStart: number; ok: number;
  focus?: {fly: number; ret: number}; big?: Box; label?: string; ff?: string;
};
const TILES: TileSpec[] = [
  {base: 'r21_base_A090', fix: 'r11_fix_A090', fail: 'stuck', col: 0, row: 0, failAt: B2.failAt.A, flip: FULL.flipA, fixStart: FULL.flipA + 18, ok: FULL.flipA + 20},
  {base: 'r27_base_5980', fix: 'r27_fix_5980', fail: 'collision', // r27: KITTI-360 dev 0000_5980_6180_hard_00 (was eval 113_hard_00, r21_base_E / r6_fix_E)
   col: 1, row: 0, failAt: B2.failAt.E, flip: K1.flip, fixStart: K1x.clip, ok: K1x.ok, focus: {fly: K1.fly, ret: K1x.ret}},
  {base: 'r21_base_P0930', fix: 'r19_fix_P0930', fail: 'collision', // r19: dev scene-0930, bend with guard rail (8440 full-harness run left the drivable area near its end)
   col: 0, row: 1, failAt: B2.failAt.P, flip: FULL.flipP, fixStart: FULL.flipP + 18, ok: FULL.flipP + 20},
  {base: 'r6_base_G', fix: 'r6_fix_gap', fail: 'collision', col: 1, row: 1, failAt: B2.failAt.G, flip: K3.flip, fixStart: K3x.clip, ok: K3x.ok, focus: {fly: K3.fly, ret: K3x.ret}, label: 'model input image'},
];
const focusAt = (f: number, fps: number) =>
  Math.max(...TILES.map((t) => (t.focus ? sp(f, t.focus.fly, fps, {damping: 22, stiffness: 90}) - sp(f, t.focus.ret, fps, {damping: 22, stiffness: 90}) : 0)));

const Tile: React.FC<{t: TileSpec}> = ({t}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const gx = GRID.x + t.col * (GRID.tw + GRID.gap);
  const gy = GRID.y + t.row * (GRID.th + GRID.gap);
  const rise = sp(f, B2.rise + (t.row * 2 + t.col) * 4, fps, {damping: 20, stiffness: 80});
  const fz = t.focus ? Math.max(0, sp(f, t.focus.fly, fps, {damping: 22, stiffness: 90}) - sp(f, t.focus.ret, fps, {damping: 22, stiffness: 90})) : 0;
  const anyFocus = focusAt(f, fps);
  const dim = Math.max(0, anyFocus - fz);
  const B = t.big ?? BIG;
  const g = {x: lerp(gx, B.x, fz), y: lerp(gy, B.y, fz), w: lerp(GRID.tw, B.w, fz), h: lerp(GRID.th, B.h, fz)};
  const tagOn = fz > 0.6 && f >= t.fixStart - 4 && f < t.ok + 400;
  const fail = sp(f, t.failAt, fps, {damping: 12, stiffness: 170});
  const flash = f >= t.failAt ? interpolate(f, [t.failAt, t.failAt + 16], [0.5, 0], clamp) : 0;
  const flip = sp(f, t.flip, fps, {damping: 16, stiffness: 80});
  const rot = flip * 180;
  const ok = sp(f, t.ok, fps, {damping: 13, stiffness: 160});
  const badge = lerp(26, 36, fz);
  const baseStart = t.failAt - (CLIPS[t.base].frames - 1);
  const face: React.CSSProperties = {position: 'absolute', inset: 0, borderRadius: R.tile, overflow: 'hidden', backfaceVisibility: 'hidden', WebkitBackfaceVisibility: 'hidden'};
  return (
    <div
      style={{
        position: 'absolute', left: g.x, top: g.y, width: g.w, height: g.h, perspective: 2200, zIndex: fz > 0.01 ? 10 : 1,
        opacity: Math.min(1, rise * 1.5) * (1 - 0.88 * dim), transform: `translateY(${(1 - rise) * 300}px) scale(${lerp(0.85, 1, rise)})`,
        filter: rise < 0.98 ? `blur(${(1 - rise) * 8}px)` : undefined,
      }}
    >
      <div style={{position: 'absolute', inset: 0, transformStyle: 'preserve-3d', transform: `rotateY(${rot}deg)`}}>
        <div style={{...face, display: rot < 90 ? 'block' : 'none', border: `${SW.tile}px solid ${fail > 0.5 ? C.red : C.frame}`, boxShadow: FX.tileShadow}}>
          <Clip slot={t.base} start={baseStart} />
          <div style={{position: 'absolute', inset: 0, background: C.red, opacity: flash, mixBlendMode: 'screen'}} />
          <SpeedChip slot={t.base} start={baseStart} />
          <div style={{position: 'absolute', right: 14, bottom: 14, opacity: Math.min(1, fail * 2), transform: `scale(${0.6 + 0.4 * fail})`, transformOrigin: '100% 100%'}}>
            <Badge ok={false} text={t.fail} size={badge} />
          </div>
        </div>
        <div style={{...face, transform: 'rotateY(180deg)', display: rot < 90 ? 'none' : 'block', border: `${SW.tile}px solid ${C.teal}`, boxShadow: FX.okGlow}}>
          <Clip slot={t.fix} start={t.fixStart} />
          {t.label && <Chip text={t.label} on={tagOn} />}
          {t.ff && f < t.fixStart + CLIPS[t.fix].frames && <Chip text={t.ff} on={tagOn} right color={C.amberL} mono />}
          <SpeedChip slot={t.fix} start={t.fixStart} />
          <div style={{position: 'absolute', right: 14, bottom: 14, opacity: Math.min(1, ok * 2), transform: `scale(${0.6 + 0.4 * ok})`, transformOrigin: '100% 100%'}}>
            <Badge ok text="solved" size={badge} />
          </div>
        </div>
      </div>
    </div>
  );
};

// r6: '▶▶ ×2' while a clip plays faster than real time (HUGSIM clips run at x2)
const SpeedChip: React.FC<{slot: string; start: number}> = ({slot, start}) => {
  const f = useCurrentFrame();
  const st = clipState(slot, start, f);
  // r21: also shown while a tile holds its first frame before playback starts
  const speed = st.started ? st.speed : CLIPS[slot].speeds[0];
  if (st.ended || speed < 1.5) return null;
  return (
    <span style={{position: 'absolute', top: 12, right: 12, padding: '3px 9px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow, ...ty('ui', 20), color: C.amberL}}>
      ▶▶ ×{Math.round(speed)}
    </span>
  );
};

const Chip: React.FC<{text: string; on: boolean; right?: boolean; color?: string; mono?: boolean}> = ({text, on, right, color, mono}) => (
  <span
    style={{
      position: 'absolute', top: 14, [right ? 'right' : 'left']: 14, padding: '6px 14px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow,
      ...ty('ui', mono ? 30 : 28), color: color ?? C.tealL, opacity: on ? 1 : 0,
    }}
  >
    {text}
  </span>
);

// ------------------------------------------------------------------ footer: base and full-harness states
const Footer: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const baseOn = f >= B2.head && f < B2.out + 20;
  const fullOn = f >= FULL.head;
  if (!baseOn && !fullOn) return null;
  const full = fullOn;
  const v = full ? countTo(f, fps, FULL.count, LADDER.actionsOnly, LADDER.rewind, FULL.countDur) : LADDER.actionsOnly;
  const rowAt = full ? FULL.head + 6 : B2.route;
  const out = full ? undefined : B2.out;
  return (
    <div style={{position: 'absolute', left: 40, width: 1000, top: FOOT_Y}}>
      <Still at={full ? FULL.head : B2.head} out={out}>
        <div style={{...ty('display', full ? 42 : 48), color: C.text, whiteSpace: 'nowrap'}}>{full ? 'Full harness: all 10 skills' : 'No skills'}</div>
      </Still>
      <Still at={rowAt} out={out} style={{marginTop: 26}}>
        <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
          <span style={{...ty('label', 30), color: C.muted}}>routes completed</span>
          <span style={{...ty('num', 52), color: full ? C.tealL : C.red}}>
            {full && <span style={{color: C.red, fontSize: '0.7em'}}>{LADDER.actionsOnly.toFixed(1)}% <span style={{fontFamily: ARROW}}>→</span> </span>}
            {v.toFixed(1)}%
          </span>
        </div>
        <div style={{position: 'relative', height: 28, marginTop: 14, borderRadius: R.bar, background: C.track, overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${LADDER.actionsOnly}%`, background: C.red}} />
          {full && <div style={{position: 'absolute', left: `${LADDER.actionsOnly}%`, top: 0, bottom: 0, width: `${v - LADDER.actionsOnly}%`, background: `linear-gradient(90deg, ${C.teal}, ${C.tealL})`}} />}
        </div>
      </Still>
    </div>
  );
};

export const Stage4: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f > FULL.out + 24) return null;
  const exit = sp(f, FULL.out, fps, {damping: 22, stiffness: 100});
  return (
    <AbsoluteFill style={{opacity: 1 - exit, transform: `scale(${1 - 0.06 * exit})`, filter: exit > 0.01 ? `blur(${exit * 14}px)` : undefined}}>
      {f >= B2.rise - 2 && TILES.map((t, i) => <Tile key={i} t={t} />)}
      <Window />
      <Thumb />
      <IntroVeil />
      <Captions />
      <Footer />
    </AbsoluteFill>
  );
};

export {Kinetic};

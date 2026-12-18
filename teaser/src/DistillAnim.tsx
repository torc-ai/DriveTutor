// Animated version of the project page's "(b) Teacher-student distillation" figure.
// One teacher log entry plays (front camera = trajectory, caption = reasoning), the camera zooms out to show it is
// one of many saved log entries, and the entries train a student by behavior cloning.
// Data: src/distillData.ts (scripts/distill_anim_data.py), frames in public/distill/.
// Render: npx remotion render src/index.ts DistillAnim out/distill_anim.mp4 --crf 18 --pixel-format=yuv420p
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {loadFont as loadGeist} from '@remotion/google-fonts/Geist';
import {loadFont as loadGeistMono} from '@remotion/google-fonts/GeistMono';
import {HERO, SNAPSHOTS, STEPS, STUDENT} from './distillData';

const {fontFamily: SANS} = loadGeist('normal', {weights: ['400', '600', '700'], subsets: ['latin']});
const {fontFamily: MONO} = loadGeistMono('normal', {weights: ['400', '500'], subsets: ['latin']});

export const DA_FPS = 30;
// 1840x1140 = the page's 920 px text column at 2x, at the height the old 4:3 version had in its 760 px figure.
export const DA_W = 1840;
export const DA_H = 1140;
export const DA_SECONDS = 15.1;
export const DA_FRAMES = Math.round(DA_SECONDS * DA_FPS);

// ---------- palette (the static figure, static/img/system_distill.webp) ----------
const BOX = '#dcf0e7';
const STUDENT_BG = '#bee3d2';
const PAGE_BG = 'transparent'; // rendered with alpha (WebM); the MP4 fallback is composited onto the site background (#F4F7F4) in out/da/render.sh
const GREEN = '#1f6f4a'; // titles
const NODE = '#2f8a63';
const CAPTION = '#5b6470';
const INK = '#111827';

// ---------- timeline (seconds) ----------
const PLAY = [0.0, 4.5]; // video and caption together from the first frame, sim 13.0 -> 17.5 s
const ZOOM = [5.0, 7.1];
const BRACKET = [6.9, 7.7];
const TRAIN = [7.7, 13.1];

const SIM0 = STEPS[HERO[0]].t; // 13.0
const SIM_END = STEPS[HERO[HERO.length - 1]].t; // 17.5

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const prog = (t: number, [a, b]: number[]) => clamp01((t - a) / (b - a));
const ease = (v: number) => {
  const s = clamp01(v);
  return s < 0.5 ? 4 * s * s * s : 1 - Math.pow(-2 * s + 2, 3) / 2;
};
const smooth = (v: number) => {
  const s = clamp01(v);
  return s * s * (3 - 2 * s);
};
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

// ---------- layout (scene coordinates = final, zoomed-out view) ----------
const BW = 1100;
const BH = 320;
const BX = 40;
const BOX_Y = [30, 370, 790]; // two earlier entries, then (after the ellipsis) the entry that played
const PAD = 22;
const VH = 240;
const VW = Math.round((VH * 16) / 9);
const CAP_X = PAD + VW + 30;
const CAP_W = BW - CAP_X - PAD - 6;
const LABEL_Y = PAD + VH + 14;
const BR_X = BX + BW + 50; // bracket spine
const MID_Y = BOX_Y[1] + BH / 2; // level with the second box's stub
const SB = {x: BR_X + 80, y: 150, w: DA_W - (BR_X + 80) - 40, h: 840}; // student box
const DOTS_Y = (BOX_Y[1] + BH + BOX_Y[2]) / 2 - 32; // ellipsis between the second and last box

// Opening view: the last box fills the width.
const S0 = (DA_W - 60) / BW;
const C0 = {x: BX + BW / 2, y: BOX_Y[2] + BH / 2};

const stepAt = (sim: number) => {
  const k = Math.max(0, Math.min(HERO.length - 1, (sim - SIM0) * 4));
  return {i: Math.floor(k), f: k - Math.floor(k)};
};

// ---------- pieces ----------
const Label: React.FC<{x: number; w: number; text: string; opacity?: number; align?: 'left' | 'center'}> = ({x, w, text, opacity = 1, align = 'left'}) => (
  <div style={{position: 'absolute', left: x, top: LABEL_Y, width: w, textAlign: align, fontFamily: SANS, fontWeight: 700, fontSize: 34, color: GREEN, opacity}}>
    {text}
  </div>
);

const Caption: React.FC<{text: string; words?: number; opacity?: number}> = ({text, words, opacity = 1}) => {
  const ws = `“${text}”`.split(' ');
  const n = words === undefined ? ws.length : words;
  return (
    <div style={{position: 'absolute', left: CAP_X, top: PAD - 4, width: CAP_W, fontFamily: SANS, fontSize: 30, lineHeight: 1.28, color: CAPTION, opacity}}>
      {ws.map((w, i) => (
        <span key={i} style={{opacity: clamp01(n - i)}}>
          {w}{' '}
        </span>
      ))}
    </div>
  );
};

const Frame: React.FC<{step: number; x: number}> = ({step, x}) => (
  <div style={{position: 'absolute', left: x, top: PAD, width: VW, height: VH, borderRadius: 8, overflow: 'hidden', background: '#000'}}>
    <Img src={staticFile(`distill/${String(step).padStart(4, '0')}.jpg`)} style={{position: 'absolute', width: VW, height: VH}} />
  </div>
);

const Snapshot: React.FC<{step: number; y: number; opacity: number}> = ({step, y, opacity}) => {
  const s = STEPS[step];
  return (
    <div style={{position: 'absolute', left: BX, top: y, width: BW, height: BH, borderRadius: 22, background: BOX, opacity}}>
      <Frame step={step} x={PAD} />
      <Caption text={s.reason} />
      <Label x={PAD} w={VW} text="Trajectory" />
      <PlanSpeed v={s.speed} t={s.t} />
      <Label x={CAP_X} w={CAP_W} text="Reasoning" />
    </div>
  );
};

const fmtT = (t: number) => t.toFixed(2).replace(/0$/, '');
const PlanSpeed: React.FC<{v: number; t: number; x?: number; opacity?: number}> = ({v, t, x = PAD, opacity = 1}) => (
  <div style={{position: 'absolute', left: x, top: LABEL_Y + 9, width: VW, textAlign: 'right', fontFamily: MONO, fontSize: 19, letterSpacing: -0.6, color: CAPTION, opacity}}>
    t={fmtT(t)}s · plan {v.toFixed(1)} m/s
  </div>
);

// ---------- student ----------
const LAYERS = [3, 5, 4, 2];
const NET = {x: SB.x + 70, y: SB.y + 158, w: SB.w - 140, h: 230};
const nodePos = (l: number, k: number) => {
  const n = LAYERS[l];
  return {x: NET.x + (NET.w * l) / (LAYERS.length - 1), y: NET.y + NET.h / 2 + (k - (n - 1) / 2) * (NET.h / 4.2)};
};

const Network: React.FC<{t: number; p: number}> = ({t, p}) => {
  // A forward pass sweeps left to right every 0.8 s while training runs.
  const active = p > 0 && p < 1;
  const phase = active ? ((t - TRAIN[0]) / 0.8) % 1 : -1;
  const wave = phase * (LAYERS.length - 0.4);
  const glow = (l: number) => (active ? Math.max(0, 1 - Math.abs(wave - l) * 1.6) : 0);
  const edges: React.ReactNode[] = [];
  for (let l = 0; l < LAYERS.length - 1; l++)
    for (let a = 0; a < LAYERS[l]; a++)
      for (let b = 0; b < LAYERS[l + 1]; b++) {
        const A = nodePos(l, a);
        const B = nodePos(l + 1, b);
        const g = Math.max(0, 1 - Math.abs(wave - (l + 0.5)) * 1.6);
        edges.push(<line key={`${l}-${a}-${b}`} x1={A.x} y1={A.y} x2={B.x} y2={B.y} stroke={NODE} strokeWidth={2 + 2 * g} opacity={0.22 + 0.55 * g} />);
      }
  return (
    <svg style={{position: 'absolute', left: 0, top: 0}} width={DA_W} height={DA_H}>
      {edges}
      {LAYERS.map((n, l) =>
        Array.from({length: n}, (_, k) => {
          const P = nodePos(l, k);
          const g = glow(l);
          return <circle key={`${l}-${k}`} cx={P.x} cy={P.y} r={17} fill={g > 0.05 ? `rgba(47,138,99,${0.85 * g})` : '#fff'} stroke={NODE} strokeWidth={5} />;
        }),
      )}
    </svg>
  );
};

// Driving clip under "Student Model": the raw front camera at 2x. It is the teacher's footage from the same run, used
// only to illustrate a driving policy (frames switch at the 4 Hz steps, no blending).
const VID = {x: SB.x + 25, y: SB.y + 478, w: SB.w - 50, h: Math.round(((SB.w - 50) * 9) / 16)};
const SPEED = 2;

const Student: React.FC<{t: number; o: number}> = ({t, o}) => {
  const p = prog(t, TRAIN);
  const k = Math.max(0, Math.min(STUDENT.length - 1, Math.floor((t - TRAIN[0]) * 4 * SPEED)));
  const src = staticFile(`distill/raw/${String(STUDENT[k]).padStart(4, '0')}.jpg`);
  return (
    <div style={{position: 'absolute', left: 0, top: 0, width: DA_W, height: DA_H, opacity: o, transform: `translateX(${(1 - o) * 40}px)`}}>
      <div style={{position: 'absolute', left: SB.x, top: SB.y, width: SB.w, height: SB.h, borderRadius: 28, background: STUDENT_BG}} />
      <div style={{position: 'absolute', left: SB.x, top: SB.y + 26, width: SB.w, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 56, color: INK}}>
        Student
      </div>
      <div style={{position: 'absolute', left: SB.x, top: SB.y + 98, width: SB.w, textAlign: 'center', fontFamily: SANS, fontSize: 27, color: GREEN}}>
        compact VLA, no teacher at inference
      </div>
      <Network t={t} p={p} />
      <div style={{position: 'absolute', left: SB.x, top: SB.y + 408, width: SB.w, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 42, color: GREEN}}>
        Behavior cloning
      </div>
      <div style={{position: 'absolute', left: VID.x, top: VID.y, width: VID.w, height: VID.h, borderRadius: 10, overflow: 'hidden', background: '#000'}}>
        <Img src={src} style={{position: 'absolute', width: VID.w, height: VID.h}} />
        <div style={{position: 'absolute', right: 8, top: 8, padding: '2px 8px', borderRadius: 6, background: 'rgba(17,24,39,0.72)', color: '#fff', fontFamily: MONO, fontSize: 22}}>
          {'▶▶ ×'}{SPEED}
        </div>
      </div>
      <div style={{position: 'absolute', left: SB.x, top: VID.y + VID.h + 12, width: SB.w, textAlign: 'center', fontFamily: SANS, fontWeight: 700, fontSize: 38, color: GREEN}}>
        Student Model
      </div>
    </div>
  );
};

const Bracket: React.FC<{p: number}> = ({p}) => {
  const ys = BOX_Y.map((y) => y + BH / 2);
  const stub = 'M' + ys.map((y) => `${BX + BW + 6} ${y} L${BR_X} ${y}`).join(' M');
  const spine = `M${BR_X} ${ys[0]} L${BR_X} ${ys[2]}`;
  const arrow = `M${BR_X} ${MID_Y} L${SB.x - 14} ${MID_Y}`;
  const len = 1200;
  return (
    <svg style={{position: 'absolute', left: 0, top: 0}} width={DA_W} height={DA_H} opacity={p > 0 ? 1 : 0}>
      <g stroke={INK} strokeWidth={4} fill="none" strokeDasharray={len} strokeDashoffset={len * (1 - smooth(p))}>
        <path d={stub} />
        <path d={spine} />
        <path d={arrow} />
      </g>
      <path d={`M${SB.x - 18} ${MID_Y - 11} L${SB.x - 2} ${MID_Y} L${SB.x - 18} ${MID_Y + 11} Z`} fill={INK} opacity={smooth((p - 0.7) / 0.3)} />
    </svg>
  );
};

export const DistillAnim: React.FC = () => {
  const frame = useCurrentFrame();
  const t = frame / DA_FPS;

  // Simulation time of the playing entry: plays from the first frame, then freezes.
  const sim = Math.min(SIM_END, SIM0 + Math.max(0, t - PLAY[0]));
  const step = HERO[stepAt(sim).i]; // frames switch at the 4 Hz steps, no blending

  // Caption: shown from the first frame; a new log entry's reasoning every simulated second.
  const capSim = SIM0 + Math.floor(sim - SIM0 + 1e-6);
  const capStep = HERO[stepAt(capSim).i];
  const prevCapStep = HERO[stepAt(Math.max(SIM0, capSim - 1)).i];
  const tCap = PLAY[0] + (capSim - SIM0); // real time at which this caption's step was reached
  const capFade = capStep === prevCapStep ? 1 : clamp01((t - tCap) / 0.3);
  const videoX = PAD;

  const z = ease(prog(t, ZOOM));
  const s = Math.exp(lerp(Math.log(S0), 0, z));
  const cx = lerp(C0.x, DA_W / 2, z);
  const cy = lerp(C0.y, DA_H / 2, z);
  const offX = DA_W / 2 - s * cx;
  const offY = DA_H / 2 - s * cy;
  const snapO = (k: number) => smooth(prog(t, [ZOOM[0] + 0.5 + 0.35 * (1 - k), ZOOM[1] - 0.2 + 0.35 * (1 - k)]));

  return (
    <AbsoluteFill style={{background: PAGE_BG}}>
      <AbsoluteFill>
        <div style={{position: 'absolute', left: 0, top: 0, width: DA_W, height: DA_H, transformOrigin: '0 0', transform: `translate(${offX}px, ${offY}px) scale(${s})`}}>
          {SNAPSHOTS.map((st, k) => (
            <Snapshot key={st} step={st} y={BOX_Y[k]} opacity={snapO(k)} />
          ))}
          <div style={{position: 'absolute', left: BX + BW / 2 - 6, top: DOTS_Y, opacity: snapO(1)}}>
            {[0, 1, 2].map((k) => (
              <div key={k} style={{width: 12, height: 12, borderRadius: 6, background: '#9ca3af', marginBottom: 14}} />
            ))}
          </div>

          {/* The entry that plays */}
          <div style={{position: 'absolute', left: BX, top: BOX_Y[2], width: BW, height: BH, borderRadius: 22, background: BOX}}>
            <Frame step={step} x={videoX} />
            <Label x={videoX} w={VW} text="Trajectory" />
            <PlanSpeed v={STEPS[step].speed} t={STEPS[step].t} x={videoX} />
            {capFade < 1 ? <Caption text={STEPS[prevCapStep].reason} opacity={1 - capFade} /> : null}
            <Caption text={STEPS[capStep].reason} opacity={capFade} />
            <Label x={CAP_X} w={CAP_W} text="Reasoning" />
          </div>

          <Bracket p={prog(t, BRACKET)} />
          <Student t={t} o={smooth(prog(t, [BRACKET[0] + 0.3, BRACKET[1] + 0.2]))} />
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// "Why a driving harness" figure as a video: the same overtaking scene with and without the skill harness,
// played on one clock. The bottom panel highlights each skill while the agent uses it.
// Render: npx remotion render src/index.ts HarnessWhy out/harness_why.mp4 (see README, "Harness figure video").
import React from 'react';
import {AbsoluteFill, interpolate, spring, useCurrentFrame} from 'remotion';
import {loadFont} from '@remotion/google-fonts/LibertinusSerif';

const {fontFamily: SERIF} = loadFont('normal', {weights: ['400', '600', '700'], subsets: ['latin']});

export const HW_FPS = 30;
export const HW_W = 1200;
export const HW_H = 1200;
export const HW_SECONDS = 12.6;
export const HW_FRAMES = Math.round(HW_SECONDS * HW_FPS);

// ---------- palette (from the static figure) ----------
const INK = '#2b2b2b';
const ROAD = '#d5d8dc';
const YELLOW = '#e9b730';
const EGO = '#e28a2b';
const FAIL = '#d9554a';
const OK = '#3e9a6f';
const PARKED = '#9da3ab';
const ONCOMING = '#6c717a';
const CAR_L = 125;
const CAR_W = 58;

// ---------- scene geometry, in road-box coordinates (box is 1100 x 332) ----------
const BOX_W = 1100;
const BOX_H = 332;
const ROAD_TOP = 28;
const ROAD_BOT = 303;
const Y_UP = 82; // oncoming lane centre
const Y_LO = 250; // ego lane centre
const YEL1 = 160;
const YEL2 = 173;
const PARKED_X = [560, 694];
const PARKED_REAR = PARKED_X[0] - CAR_L / 2;
const GAP_X = (PARKED_X[0] + PARKED_X[1]) / 2;

// ---------- timeline (seconds) ----------
const T_START = 0.3;
const ONC_X0 = 1240;
const ONC_V = 150; // px/s, leftwards
const oncX = (t: number) => ONC_X0 - ONC_V * t;

const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
const smooth = (v: number) => {
  const s = clamp01(v);
  return s * s * (3 - 2 * s);
};
const easeInOut = (v: number) => {
  const s = clamp01(v);
  return s < 0.5 ? 4 * s * s * s : 1 - Math.pow(-2 * s + 2, 3) / 2;
};

// Top panel: the agent pulls out at once and meets the oncoming car.
const TOP_A = 180;
const TOP_V = 190;
const topXRaw = (t: number) => {
  const s = Math.max(0, t - T_START);
  const ta = TOP_V / TOP_A;
  return 225 + (s < ta ? 0.5 * TOP_A * s * s : 0.5 * TOP_A * ta * ta + TOP_V * (s - ta));
};
const topYAt = (x: number) => Y_LO + (Y_UP - Y_LO) * smooth((x - 280) / 220);
const overlaps = (t: number) => {
  const x = topXRaw(t);
  const y = topYAt(x);
  return Math.abs(oncX(t) - x) < CAR_L - 6 && Math.abs(y - Y_UP) < CAR_W;
};
const T_COLL = (() => {
  for (let t = 0; t < 10; t += 1 / 600) if (overlaps(t)) return t;
  return 10;
})();

// Bottom panel: creep up, wait (memory, gap width), then pass the parked cars.
const B_STOP_X = 330;
const T_STOPPED = 2.5;
const T_GO = 5.6;
const T_PASS = 4.0;
const B_END_X = 1010;
const botX = (t: number) => {
  if (t < T_START) return 225;
  if (t < T_STOPPED) return 225 + (B_STOP_X - 225) * easeInOut((t - T_START) / (T_STOPPED - T_START));
  if (t < T_GO) return B_STOP_X;
  return B_STOP_X + (B_END_X - B_STOP_X) * easeInOut((t - T_GO) / T_PASS);
};
const botYAt = (x: number, t: number) => {
  if (t < T_GO) return Y_LO;
  const out = smooth((x - B_STOP_X) / 230);
  const back = smooth((x - 800) / 190);
  return Y_LO + (Y_UP - Y_LO) * (out - back);
};
const T_DONE = (() => {
  for (let t = T_GO; t < HW_SECONDS; t += 1 / 600) if (botX(t) > 980) return t;
  return HW_SECONDS;
})();

// Skill windows.
const MEM = [1.0, 3.0];
const GAP = [2.9, 6.0];
const PASS = [5.3, T_DONE];
const T_GAP_CLEAR = (() => {
  for (let t = 0; t < 10; t += 1 / 600) if (oncX(t) + CAR_L / 2 < PARKED_REAR - 10) return t;
  return 10;
})();
const CAPTION = 'Both cars in my lane are parked, so I’ll wait for the oncoming car to pass before I start overtaking them by crossing the double yellow line.';
const CAP = [2.9, 5.3];

type Pose = {x: number; y: number; a: number};
const topPose = (t: number): Pose => {
  const tt = Math.min(t, T_COLL);
  const x = topXRaw(tt);
  const x2 = topXRaw(tt + 0.02);
  const y = topYAt(x);
  const y2 = topYAt(x2);
  const a = x2 - x > 0.05 ? (Math.atan2(y2 - y, x2 - x) * 180) / Math.PI : 0;
  return {x, y, a};
};
const botPose = (t: number): Pose => {
  const x = botX(t);
  const y = botYAt(x, t);
  const x2 = botX(t + 0.02);
  const y2 = botYAt(x2, t + 0.02);
  const a = x2 - x > 0.05 ? (Math.atan2(y2 - y, x2 - x) * 180) / Math.PI : 0;
  return {x, y, a};
};

// ---------- drawing ----------
const Car: React.FC<{p: Pose; fill: string; facing?: 1 | -1; opacity?: number; window?: string; stroke?: boolean}> = ({
  p,
  fill,
  facing = 1,
  opacity = 1,
  window = 'rgba(255,255,255,0.72)',
  stroke = true,
}) => (
  <g transform={`translate(${p.x} ${p.y}) rotate(${p.a})`} opacity={opacity}>
    <rect x={-CAR_L / 2} y={-CAR_W / 2} width={CAR_L} height={CAR_W} rx={10} fill={fill} stroke={stroke ? INK : 'none'} strokeWidth={3} />
    <rect x={facing === 1 ? CAR_L / 2 - 38 : -CAR_L / 2 + 14} y={-14} width={24} height={28} rx={5} fill={window} />
  </g>
);

/** Fading trail of past poses, sampled every `dt` seconds, skipping samples that barely moved. */
const Trail: React.FC<{pose: (t: number) => Pose; t: number; t0: number; dt: number; fill: string; facing?: 1 | -1; op: (age: number) => number; minGap?: number}> = ({
  pose,
  t,
  t0,
  dt,
  fill,
  facing = 1,
  op,
  minGap = 40,
}) => {
  const out: React.ReactNode[] = [];
  let last: Pose | null = null;
  const cur = pose(t);
  for (let s = t0; s < t - dt * 0.5; s += dt) {
    const p = pose(s);
    if (last && Math.hypot(p.x - last.x, p.y - last.y) < minGap) continue;
    if (Math.hypot(p.x - cur.x, p.y - cur.y) < minGap) continue;
    last = p;
    out.push(<Car key={s.toFixed(3)} p={p} fill={fill} facing={facing} opacity={op(t - s)} stroke={false} window="rgba(255,255,255,0.45)" />);
  }
  return <>{out}</>;
};

const RoadBox: React.FC<{x: number; y: number; children: React.ReactNode; id: string}> = ({x, y, children, id}) => (
  <g transform={`translate(${x} ${y})`}>
    <defs>
      <clipPath id={id}>
        <rect x={0} y={0} width={BOX_W} height={BOX_H} rx={16} />
      </clipPath>
    </defs>
    <rect x={0} y={0} width={BOX_W} height={BOX_H} rx={16} fill="#fff" />
    <g clipPath={`url(#${id})`}>
      <rect x={0} y={ROAD_TOP} width={BOX_W} height={ROAD_BOT - ROAD_TOP} fill={ROAD} />
      <rect x={0} y={YEL1 - 2.5} width={BOX_W} height={5} fill={YELLOW} />
      <rect x={0} y={YEL2 - 2.5} width={BOX_W} height={5} fill={YELLOW} />
      {children}
    </g>
    <rect x={0} y={0} width={BOX_W} height={BOX_H} rx={16} fill="none" stroke={INK} strokeWidth={3.5} />
  </g>
);

const Star: React.FC<{x: number; y: number; s: number}> = ({x, y, s}) => {
  const pts: string[] = [];
  for (let i = 0; i < 12; i++) {
    const r = i % 2 === 0 ? 50 : 24;
    const a = (Math.PI / 6) * i - Math.PI / 2;
    pts.push(`${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)}`);
  }
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <polygon points={pts.join(' ')} fill="#f7caca" stroke={FAIL} strokeWidth={4} strokeLinejoin="round" />
    </g>
  );
};

const Badge: React.FC<{state: 'run' | 'fail' | 'ok'; pop: number}> = ({state, pop}) => {
  const bg = state === 'fail' ? FAIL : state === 'ok' ? OK : '#c9cdd2';
  const label = state === 'fail' ? 'Fails' : state === 'ok' ? 'Succeeds' : 'Driving…';
  return (
    <div
      style={{
        position: 'absolute',
        right: 26,
        top: 10,
        width: 210,
        height: 54,
        borderRadius: 10,
        background: bg,
        color: state === 'run' ? '#5d636b' : '#fff',
        fontFamily: SERIF,
        fontWeight: 700,
        fontSize: state === 'run' ? 30 : 36,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        transform: `scale(${1 + 0.12 * Math.sin(Math.PI * clamp01(pop))})`,
      }}
    >
      {label}
    </div>
  );
};

const Clock: React.FC<{t: number}> = ({t}) => (
  <div style={{position: 'absolute', left: 28, top: 22, fontFamily: SERIF, fontSize: 28, color: '#6a7078', fontVariantNumeric: 'tabular-nums'}}>
    t&#8202;=&#8202;{t.toFixed(1)}&#8202;s
  </div>
);

const Panel: React.FC<{top: number; height: number; bg: string; head: string; title: string; children: React.ReactNode}> = ({top, height, bg, head, title, children}) => (
  <div style={{position: 'absolute', left: 15, top, width: 1170, height, borderRadius: 26, background: bg, overflow: 'hidden'}}>
    <div style={{position: 'absolute', left: 0, top: 0, right: 0, height: 76, background: head}} />
    <div style={{position: 'absolute', left: 0, right: 0, top: 8, textAlign: 'center', fontFamily: SERIF, fontWeight: 700, fontSize: 46, color: '#1c1c1c'}}>{title}</div>
    {children}
  </div>
);

type ChipState = 'idle' | 'active' | 'used';
const chipState = (t: number, w: number[]): ChipState => (t < w[0] ? 'idle' : t < w[1] ? 'active' : 'used');
const Chip: React.FC<{left: number; width: number; label: string; state: ChipState; t: number; w: number[]}> = ({left, width, label, state, t, w}) => {
  const on = state === 'active';
  const rise = on ? clamp01((t - w[0]) / 0.25) : state === 'used' ? 1 - clamp01((t - w[1]) / 0.3) : 0;
  const pulse = on ? 0.5 + 0.5 * Math.sin((t - w[0]) * Math.PI * 2 * 1.1) : 0;
  return (
    <div
      style={{
        position: 'absolute',
        left,
        top: 0,
        width,
        height: 66,
        borderRadius: 12,
        background: on ? '#e2f3ea' : '#fff',
        border: `3px solid ${on ? OK : 'transparent'}`,
        boxShadow: on ? `0 0 ${10 + 14 * pulse}px rgba(62,154,111,${0.35 + 0.25 * pulse})` : 'none',
        boxSizing: 'border-box',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 10,
        fontFamily: SERIF,
        fontSize: 37,
        color: state === 'idle' ? '#9aa0a7' : '#1d1d1d',
        transform: `translateY(${-6 * rise}px) scale(${1 + 0.04 * rise})`,
      }}
    >
      {state === 'used' && <span style={{color: OK, fontWeight: 700, fontSize: 32}}>&#10003;</span>}
      {on && <span style={{width: 12, height: 12, borderRadius: 6, background: OK, opacity: 0.5 + 0.5 * pulse}} />}
      {label}
    </div>
  );
};

/** Small label pill drawn inside the road box. `k` scales the text and the pill's height. */
const Pill: React.FC<{x: number; y: number; text: string; color: string; opacity?: number; w: number; k?: number}> = ({x, y, text, color, opacity = 1, w, k = 1}) => (
  <g transform={`translate(${x} ${y})`} opacity={opacity}>
    <rect x={-w / 2} y={-17 * k} width={w} height={34 * k} rx={17 * k} fill="#fff" stroke={color} strokeWidth={3} />
    <text x={0} y={8 * k} textAnchor="middle" fontFamily={SERIF} fontSize={24 * k} fontWeight={600} fill={color}>
      {text}
    </text>
  </g>
);

/** Everything about the two scenes that depends on the frame. */
const sceneAt = (f: number) => {
  const t = f / HW_FPS;
  const fade = (a: number, b: number, d = 0.25) => clamp01((t - a) / d) * (1 - clamp01((t - b) / d));

  // ---- top ----
  const crashed = t >= T_COLL;
  const tp = topPose(t);
  const ox = oncX(Math.min(t, crashed ? T_COLL : t));
  const topOnc: Pose = {x: ox, y: Y_UP, a: 0};
  const starS = crashed ? spring({frame: f - Math.ceil(T_COLL * HW_FPS), fps: HW_FPS, config: {damping: 9, stiffness: 160}}) : 0;
  const topColor = crashed ? FAIL : EGO;
  const topTrailColor = crashed ? FAIL : EGO;

  // ---- bottom ----
  const bp = botPose(t);
  const bo: Pose = {x: oncX(t), y: Y_UP, a: 0};
  const done = t >= T_DONE;
  const botColor = done ? OK : EGO;

  const memOn = t >= MEM[0];
  const stillFor = Math.max(0, Math.min(t, MEM[1]) - MEM[0]) * (2.0 / (MEM[1] - MEM[0]));
  const parkedKnown = t >= MEM[1];
  const gapClear = t >= T_GAP_CLEAR;
  const gapOp = fade(GAP[0], GAP[1] + 0.3);
  const memRing = fade(MEM[0], MEM[1], 0.2);
  const waiting = t >= T_STOPPED - 0.1 && t < T_GO;
  const planOp = fade(PASS[0], T_DONE - 0.4, 0.3);
  const planDraw = clamp01((t - PASS[0]) / 0.5);

  // Planned overtaking path (dashed), sampled from the bottom pose function.
  const planPts: string[] = [];
  for (let x = B_STOP_X; x <= B_END_X; x += 10) {
    const y = Y_LO + (Y_UP - Y_LO) * (smooth((x - B_STOP_X) / 230) - smooth((x - 800) / 190));
    planPts.push(`${x},${y.toFixed(1)}`);
  }
  const planLen = 820;

  return {t, fade, crashed, tp, topOnc, starS, topColor, topTrailColor, bp, bo, done, botColor, memOn, stillFor, parkedKnown, gapClear, gapOp, memRing, waiting, planOp, planDraw, planPts};
};
type Scene = ReturnType<typeof sceneAt>;

/** Options for drawing a road: `trails` draws the fading past poses; `k` scales the label text. */
type RoadOpts = {trails: boolean; k: number};

const TopRoad: React.FC<{s: Scene; o: RoadOpts}> = ({s, o}) => (
  <>
    <Car p={{x: PARKED_X[0], y: Y_LO, a: 0}} fill={PARKED} />
    <Car p={{x: PARKED_X[1], y: Y_LO, a: 0}} fill={PARKED} />
    {o.trails && (
      <>
        <Trail pose={(u) => ({x: oncX(Math.min(u, T_COLL)), y: Y_UP, a: 0})} t={Math.min(s.t, T_COLL)} t0={0} dt={0.6} fill={ONCOMING} facing={-1} op={(age) => 0.3 * Math.exp(-age / 0.8)} />
        <Trail pose={topPose} t={Math.min(s.t, T_COLL)} t0={T_START} dt={0.25} fill={s.topTrailColor} op={() => 0.3} />
      </>
    )}
    <Car p={s.topOnc} fill={ONCOMING} facing={-1} />
    <Car p={s.tp} fill={s.topColor} />
    {s.crashed && <Star x={(s.tp.x + s.topOnc.x) / 2} y={(s.tp.y + Y_UP) / 2} s={s.starS} />}
  </>
);

const BotRoad: React.FC<{s: Scene; o: RoadOpts}> = ({s, o}) => {
  const {t, fade} = s;
  const k = o.k;
  return (
    <>
      {/* memory: the parked cars have not moved */}
      {s.memOn && (
        <rect
          x={PARKED_REAR - 12}
          y={Y_LO - CAR_W / 2 - 12}
          width={PARKED_X[1] - PARKED_X[0] + CAR_L + 24}
          height={CAR_W + 24}
          rx={16}
          fill="none"
          stroke={OK}
          strokeWidth={3.5}
          strokeDasharray="12 9"
          opacity={s.memRing}
        />
      )}
      <Car p={{x: PARKED_X[0], y: Y_LO, a: 0}} fill={PARKED} />
      <Car p={{x: PARKED_X[1], y: Y_LO, a: 0}} fill={PARKED} />

      {/* pass stopped vehicle: planned path */}
      {t >= PASS[0] && (
        <polyline
          points={s.planPts.join(' ')}
          fill="none"
          stroke={OK}
          strokeWidth={5}
          strokeLinecap="round"
          strokeDasharray={`14 12`}
          opacity={s.planOp * 0.9}
          style={{clipPath: `inset(0 ${(1 - s.planDraw) * 100}% 0 0)`}}
        />
      )}

      {o.trails && (
        <>
          <Trail pose={(u) => ({x: oncX(u), y: Y_UP, a: 0})} t={t} t0={0} dt={0.6} fill={ONCOMING} facing={-1} op={(age) => 0.3 * Math.exp(-age / 0.8)} />
          <Trail pose={botPose} t={t} t0={T_START} dt={0.25} fill={s.done ? OK : EGO} op={() => 0.3} />
        </>
      )}
      <Car p={s.bo} fill={ONCOMING} facing={-1} />
      <Car p={s.bp} fill={s.botColor} />

      {/* gap-width readout: free width beside the parked cars */}
      {s.gapOp > 0 && (
        <g opacity={s.gapOp}>
          <line x1={GAP_X} y1={ROAD_TOP + 6} x2={GAP_X} y2={YEL1 - 8} stroke={s.gapClear ? OK : FAIL} strokeWidth={4} />
          <line x1={GAP_X - 14} y1={ROAD_TOP + 6} x2={GAP_X + 14} y2={ROAD_TOP + 6} stroke={s.gapClear ? OK : FAIL} strokeWidth={4} />
          <line x1={GAP_X - 14} y1={YEL1 - 8} x2={GAP_X + 14} y2={YEL1 - 8} stroke={s.gapClear ? OK : FAIL} strokeWidth={4} />
          <Pill
            x={GAP_X}
            y={(YEL1 + YEL2) / 2}
            w={k === 1 ? (s.gapClear ? 230 : 210) : s.gapClear ? 370 : 340}
            k={k}
            text={s.gapClear ? 'gap wide enough' : 'gap too narrow'}
            color={s.gapClear ? OK : FAIL}
          />
        </g>
      )}

      {/* memory: how long the cars ahead have been still */}
      {s.memOn && t < GAP[1] && (
        <Pill
          x={(PARKED_X[0] + PARKED_X[1]) / 2}
          y={Y_LO + CAR_W / 2 + 9 + 17 * k}
          w={k === 1 ? (s.parkedKnown ? 120 : 220) : s.parkedKnown ? 175 : 330}
          k={k}
          text={s.parkedKnown ? 'parked' : `still for ${s.stillFor.toFixed(1)} s`}
          color={OK}
          opacity={fade(MEM[0], GAP[1], 0.25)}
        />
      )}

      {/* waiting */}
      {s.waiting && (
        <g transform={`translate(${s.bp.x} ${s.bp.y - CAR_W / 2 - 34})`} opacity={fade(T_STOPPED - 0.1, T_GO - 0.25, 0.2)}>
          <circle r={23} fill="#fff" stroke={INK} strokeWidth={2.5} />
          <rect x={-9} y={-11} width={6} height={22} rx={1.5} fill={INK} />
          <rect x={3} y={-11} width={6} height={22} rx={1.5} fill={INK} />
        </g>
      )}
    </>
  );
};

export const HarnessWhy: React.FC = () => {
  const f = useCurrentFrame();
  const s = sceneAt(f);
  const {t, crashed, done} = s;
  const capN = Math.round(CAPTION.length * clamp01((t - CAP[0]) / (CAP[1] - CAP[0])));
  const thinking = t >= CAP[0] - 0.7 && t < CAP[0];

  return (
    <AbsoluteFill style={{background: '#fff'}}>
      {/* ------------------------------ top panel ------------------------------ */}
      <Panel top={15} height={452} bg="#ececed" head="#e0e0e2" title="Agent, No Harness">
        <Clock t={Math.min(t, T_COLL)} />
        <Badge state={crashed ? 'fail' : 'run'} pop={crashed ? (t - T_COLL) / 0.35 : 0} />
      </Panel>
      {/* ----------------------------- bottom panel ----------------------------- */}
      <Panel top={489} height={696} bg="#dfe6ee" head="#d0dae5" title="Agent + Skill Harness">
        <Clock t={t} />
        <Badge state={done ? 'ok' : 'run'} pop={done ? (t - T_DONE) / 0.35 : 0} />
        <div style={{position: 'absolute', left: 32, top: 449, width: 1106, height: 66}}>
          <Chip left={0} width={190} label="Memory" state={chipState(t, MEM)} t={t} w={MEM} />
          <Chip left={205} width={352} label="Gap-width readout" state={chipState(t, GAP)} t={t} w={GAP} />
          <div style={{position: 'absolute', left: 572, top: 0, width: 104, height: 66, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 44, color: '#8d939a', letterSpacing: 4}}>
            &bull;&bull;&bull;
          </div>
          <Chip left={692} width={414} label="Pass stopped vehicle" state={chipState(t, PASS)} t={t} w={PASS} />
        </div>
        <div
          style={{
            position: 'absolute',
            left: 32,
            top: 534,
            width: 1106,
            height: 130,
            borderRadius: 14,
            background: '#fff',
            boxSizing: 'border-box',
            padding: '14px 26px',
            fontFamily: SERIF,
            fontStyle: 'italic',
            fontSize: 35,
            lineHeight: 1.33,
            color: '#1d1d1d',
            border: `3px solid ${t >= CAP[0] && t < CAP[1] + 0.6 ? '#9cc9b2' : 'transparent'}`,
          }}
        >
          {thinking ? (
            <span style={{color: '#9aa0a7', fontStyle: 'normal'}}>{'Reasoning' + '.'.repeat(1 + (Math.floor(t * 5) % 3))}</span>
          ) : t >= CAP[0] ? (
            <>
              <span>{'“' + CAPTION.slice(0, capN)}</span>
              <span style={{color: capN === CAPTION.length ? 'inherit' : 'transparent'}}>{CAPTION.slice(capN) + '”'}</span>
            </>
          ) : (
            <span style={{color: '#b3b8be', fontStyle: 'normal'}}>Model reasoning</span>
          )}
        </div>
      </Panel>

      <svg width={HW_W} height={HW_H} viewBox={`0 0 ${HW_W} ${HW_H}`} style={{position: 'absolute', inset: 0}}>
        {/* top road */}
        <RoadBox x={50} y={112} id="clipTop">
          <TopRoad s={s} o={FULL} />
        </RoadBox>

        {/* bottom road */}
        <RoadBox x={50} y={586} id="clipBot">
          <BotRoad s={s} o={FULL} />
        </RoadBox>
      </svg>
    </AbsoluteFill>
  );
};

const FULL: RoadOpts = {trails: true, k: 1};

// ---------- road-only clips for the skill discovery figure ----------
// One road per clip, no trails, label text 2x. The view is VIEW_W x VIEW_H road-box units and follows the ego,
// keeping it LEAD units from the left edge, until the view reaches the end of the road.
// Render: npx remotion render src/index.ts HarnessRoadFail out/harness_fail.mp4 (and HarnessRoadSuccess).
const VIEW_W = 600;
const VIEW_H = 372; // the 332-unit road box plus room below for the 2x "parked" label
const LEAD = 72;
const PX = 2; // output pixels per road-box unit
export const HR_W = VIEW_W * PX;
export const HR_H = VIEW_H * PX;
export const HR_FAIL_FRAMES = Math.round(4.8 * HW_FPS); // through the crash and a short hold
export const HR_SUCCESS_FRAMES = HW_FRAMES;

const RoadClip: React.FC<{panel: 'top' | 'bot'}> = ({panel}) => {
  const f = useCurrentFrame();
  const s = sceneAt(f);
  const egoX = panel === 'top' ? s.tp.x : s.bp.x;
  const camX = Math.min(Math.max(egoX - LEAD, 0), BOX_W - VIEW_W);
  const o: RoadOpts = {trails: false, k: 2};
  return (
    <AbsoluteFill style={{background: '#fff'}}>
      <svg width={HR_W} height={HR_H} viewBox={`${camX} 0 ${VIEW_W} ${VIEW_H}`}>
        <rect x={0} y={ROAD_TOP} width={BOX_W} height={ROAD_BOT - ROAD_TOP} fill={ROAD} />
        <rect x={0} y={YEL1 - 2.5} width={BOX_W} height={5} fill={YELLOW} />
        <rect x={0} y={YEL2 - 2.5} width={BOX_W} height={5} fill={YELLOW} />
        {panel === 'top' ? <TopRoad s={s} o={o} /> : <BotRoad s={s} o={o} />}
      </svg>
    </AbsoluteFill>
  );
};

export const HarnessRoadFail: React.FC = () => <RoadClip panel="top" />;
export const HarnessRoadSuccess: React.FC = () => <RoadClip panel="bot" />;

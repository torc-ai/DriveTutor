// Short v8: v7 with the route-completion labels reading "Claude Opus + DriveTutor harness" as one line from the bar's
// left edge (was "alone" under the 15.8% end and "+ DriveTutor harness" under the 65.3% end).
// Short v7: v6 with a new act-1 scene, KITTI-360 dev 0000_5980_6180_hard_00: the frontier model alone (ablo01, r27_base_5980)
// drives into an oncoming white car; the full DriveTutor harness (teacher rep2, r27_fix_5980, front camera + drawn path)
// backs off (fires at sim 6.25 s), lets it pass and completes. Prompt line 2 = that run's step 0. v6 notes follow.
// Short "two acts" v6: v5 with both act-1 tiles cropped from the top (bottom-anchored, so the harness overlay and the road stay in view) and a fuller final slide (taller rows, bigger scores). v5: v4 with a one-scene opening (the prompt's camera image is r6_base_G frame 0, which grows into
// the base tile; prompt line 2 = that run's log step 57, sim 14.25 s = the clip's first frame). v4 notes: (v3 + typed prompt opening with a "Claude Opus 5.5" window, redesigned route-completion slide,
// 4th student row r15_4951 from Examples6.tsx) (LinkedIn 4:5, ~31 s). Sequential, one thing at a time:
// Act 1, one scene (034_medium_00, the long video's gap scene G): the frontier model alone (actions-only harness,
// ablo01, r6_base_G) plays big until its collision; then the same scene with the DriveTutor harness (ablo10 gap-readout
// run, r6_fix_gap, model input image with the harness overlay) plays below it. Skill name on the tile = the long
// video's caption for this exact clip ("gap readout", Stage4.tsx K3 / make_clips.py r6_fix_gap = ablo10 gapread).
// Then the 15.8% -> 65.3% route-completion beat.
// Act 2: Original VLA vs. DriveTutor student, 3 rows; each row's original plays first, its student starts once it has
// failed. Ends on the student slide with the scores up. No end card, no venue.
import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Badge, Clip, clamp, clipState, countTo, sp} from './components';
import {CLIPS} from './clipsMeta';
import {LADDER, STUDENT_HD} from './numbers';
import {ARROW, C, FX, R, SW, W, ty} from './theme';
import {PROMPT_LINES} from './timeline4';

const fr = (s: string) => CLIPS[s].frames;
const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
const ALPASIM = {base: 53.9, finetuned: 63.6}; // same values as Examples6.tsx (441-scene Alpasim val)
// v3: student HUGSIM HD-Score per the latest paper LaTeX (Table hugsim_main, "DriveTutor rollouts (w/ reasoning)" All*, and the intro): 27.4 -> 51.2
const HUGSIM_HD = {base: STUDENT_HD.base, finetuned: 51.2};

// ---------------------------------------------------------------- act 1 timeline (30 fps)
const BASE = 'r27_base_5980'; // end_reason collision_vehicle
const FIX = 'r27_fix_5980'; // end_reason completed
// opening: the long video's prompt (timeline4 PROMPT_LINES), typed a bit faster (2.6 chars/frame vs 2.0)
// Line 2 from claude_ablo01_actions_6ea0/034_medium_00/claude_driver/log.jsonl, step 57 (timestamp 14.25 = r6_base_G
// frame 0): "Navigation command: go straight. The car is moving at 0.0 m/s." Lines 1 and 3: system prompt, as in timeline4.
// v7: step 0 of claude_ablo01_actions_6ea0/0000_5980_6180_hard_00 = "go straight", 1.0 m/s, same as timeline4 line 2.
const LINES = [PROMPT_LINES[0], PROMPT_LINES[1], PROMPT_LINES[2]];
const PCPS = 2.6;
const P_TYPE0 = 4;
const P_TYPE_END = P_TYPE0 + Math.ceil(LINES.reduce((a, l) => a + l.text.length / PCPS + 4, 0));
const P_OUT = P_TYPE_END + 20; // prompt window leaves, base tile comes in
const B0 = P_OUT + 10; // base clip starts as the image settles into the tile
const CHIP_AT = P_TYPE0 + PROMPT_LINES[0].text.length / PCPS; // <front camera image> token typed
const T = {
  baseStart: B0,
  baseFail: B0 + fr(BASE) - 1,
  split: B0 + fr(BASE) + 26, // base tile moves up, harness tile rises (v7: same 26-frame hold after the collision as v6)
  fixStart: B0 + fr(BASE) + 48,
  cap2: B0 + fr(BASE) + 26,
};
const fixEnd = T.fixStart + fr(FIX) - 1; // 293
const A1out = fixEnd + 48; // 341
const CNT = {at: A1out + 10, count: A1out + 24, dur: 30, out: A1out + 10 + 140};

// ---------------------------------------------------------------- act 2 timeline
const S0 = CNT.out + 6; // slide enters
const SB = S0 + 26; // originals start
const STUD = [
  {bench: 'HUGSIM', base: 'r6_039_base', ft: 'r7_039_ft', fail: 'collision', ok: 'completed'},
  {bench: 'HUGSIM', base: 'r6_1820_base', ft: 'r17_1820_ft', fail: 'collision', ok: 'completed'},
  {bench: 'Alpasim', base: 'r15_56bf_base', ft: 'r17_56bf_ft', fail: 'off road', ok: 'takes the roundabout'},
  {bench: 'Alpasim', base: 'r15_4951_base', ft: 'r17_4951_ft', fail: 'off road', ok: 'makes the turn'},
].map((r) => ({...r, ftStart: SB + fr(r.base) - 1 + 8}));
const lastEnd = Math.max(...STUD.map((r) => r.ftStart + fr(r.ft) - 1));
const SCORE = STUD[1].ftStart + fr(STUD[1].ft) + 4;
export const SHORT8_END = lastEnd + 78; // ~2.6 s hold on the final state

// ---------------------------------------------------------------- shared bits
const Still: React.FC<{at: number; out?: number; children: React.ReactNode; style?: React.CSSProperties; instant?: boolean}> = ({at, out, children, style, instant}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const p = instant ? 1 : sp(f, at, fps, {damping: 24, stiffness: 260});
  const o = out === undefined ? 0 : sp(f, out, fps, {damping: 24, stiffness: 260});
  if (f < at) return null;
  return <div style={{opacity: Math.min(1, p * 1.4) * (1 - o), transform: `translateY(${(1 - p) * 14}px)`, ...style}}>{children}</div>;
};

const Pill: React.FC<{children: React.ReactNode; style: React.CSSProperties; size?: number; color?: string}> = ({children, style, size = 28, color = C.head}) => (
  <span style={{position: 'absolute', padding: '4px 14px', borderRadius: R.label, background: C.scrim, boxShadow: FX.scrimShadow, ...ty('ui', size), color, whiteSpace: 'nowrap', display: 'inline-flex', alignItems: 'center', gap: 10, ...style}}>{children}</span>
);

const SpeedChip: React.FC<{slot: string; start: number}> = ({slot, start}) => {
  const f = useCurrentFrame();
  const st = clipState(slot, start, f);
  const speed = st.started ? st.speed : CLIPS[slot].speeds[0];
  if (st.ended || speed < 1.5) return null;
  return <Pill style={{top: 12, right: 12}} color={C.amberL}>▶▶ ×{Math.round(speed)}</Pill>;
};

type TileP = {slot: string; start: number; x: number; y: number; w: number; h: number; ok: boolean; badge: string; badgeSize: number; position?: string; children?: React.ReactNode; wake?: number; live?: boolean; chipFrom?: number};
const Tile: React.FC<{t: TileP; style?: React.CSSProperties; children?: React.ReactNode}> = ({t, style, children}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const endAt = t.start + fr(t.slot) - 1;
  const ended = f >= endAt;
  const hit = sp(f, endAt, fps, {damping: 13, stiffness: 160});
  const flash = !t.ok ? interpolate(f, [endAt, endAt + 5, endAt + 20], [0, 0.55, 0], clamp) : 0;
  const border = ended ? (t.ok ? C.teal : C.red) : t.live && f >= t.start ? C.amber : C.frame;
  const wake = t.wake ?? 1;
  return (
    <div
      style={{
        position: 'absolute', left: t.x, top: t.y, width: t.w, height: t.h, borderRadius: R.tile, overflow: 'hidden', border: `${SW.tile}px solid ${border}`,
        boxShadow: ended && t.ok ? FX.okGlow : FX.tileShadow, ...style,
      }}
    >
      <div style={{position: 'absolute', inset: 0, filter: ended && !t.ok ? 'grayscale(1)' : undefined}}>
        <Clip slot={t.slot} start={t.start} position={t.position ?? 'center'} />
      </div>
      <div style={{position: 'absolute', inset: 0, background: C.wait, opacity: 0.62 * (1 - wake)}} />
      <div style={{position: 'absolute', inset: 0, background: C.red, opacity: flash, mixBlendMode: 'screen'}} />
      {t.children}
      {children}
      {f >= (t.chipFrom ?? -1) && <SpeedChip slot={t.slot} start={t.start} />}
      <div style={{position: 'absolute', right: 12, bottom: 12, opacity: ended ? Math.min(1, hit * 2) : 0, transform: `scale(${0.6 + 0.4 * hit})`, transformOrigin: '100% 100%'}}>
        <Badge ok={t.ok} text={t.badge} size={t.badgeSize} />
      </div>
    </div>
  );
};

// small gear glyph for the "skill in use" chip
const Gear: React.FC<{size?: number; rot: number}> = ({size = 26, rot}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={C.amber} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block', transform: `rotate(${rot}deg)`}}>
    <circle cx="12" cy="12" r="3.2" />
    <path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1" />
  </svg>
);

// ---------------------------------------------------------------- act 1
const THUMB = {x: 40, y: 500, w: 1000, h: 600}; // camera image under the prompt window
const BIG = {x: 40, y: 262, w: 1000, h: 700};
const TOP = {x: 40, y: 244, w: 1000, h: 426};
const BOT = {x: 40, y: 752, w: 1000, h: 426};

const typedAt = (f: number) => {
  let t = Math.max(0, f - P_TYPE0);
  return LINES.map((l) => {
    const need = l.text.length / PCPS + 4;
    const n = Math.min(l.text.length, Math.floor(t * PCPS));
    t = Math.max(0, t - need);
    return n;
  });
};

// The long video's prompt window (Stage4.tsx), titled with the model's name; the front-camera image appears with
// the <front camera image> token.
const Prompt: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f > P_OUT + 30) return null;
  const out = sp(f, P_OUT, fps, {damping: 22, stiffness: 120});
  const typed = typedAt(f);
  const cur = typed.findIndex((n, i) => n < LINES[i].text.length);
  const curLine = cur === -1 ? LINES.length - 1 : cur;
  const chipAt = P_TYPE0 + LINES[0].text.length / PCPS;
  const chipP = sp(f, chipAt, fps, {damping: 16, stiffness: 220});
  return (
    <div style={{position: 'absolute', inset: 0, opacity: 1 - out, transform: `translateY(${-40 * out}px) scale(${1 - 0.05 * out})`, filter: out > 0.01 ? `blur(${out * 12}px)` : undefined}}>
      <div style={{position: 'absolute', left: 40, top: 172, width: 1000, borderRadius: R.win, background: C.panel, overflow: 'hidden', border: `${SW.win}px solid ${C.amber}`, boxShadow: FX.winShadow(1)}}>
        <div style={{height: 84, display: 'flex', alignItems: 'center', gap: 16, padding: '0 28px', ...ty('ui', 34), color: C.head, borderBottom: `1px solid ${C.line2}`}}>
          <span style={{width: 16, height: 16, borderRadius: 8, background: C.amber}} />
          Claude Opus 5.5
        </div>
        <div style={{padding: '12px 24px 16px'}}>
          <div style={{padding: '14px 24px', borderRadius: R.bubble, background: C.bubble, height: 168, boxSizing: 'border-box', display: 'flex', flexDirection: 'column', gap: 6}}>
            {LINES.map((l, i) => {
              if (i > curLine) return null;
              return (
                <div key={i} style={{...(l.mono ? ty('code', 31, 1.4) : ty('body', 32, 1.3)), color: l.mono ? C.muted : C.text, whiteSpace: 'nowrap'}}>
                  {l.text.slice(0, typed[i])}
                  {l.chip && typed[i] >= l.text.length && (
                    <span style={{display: 'inline-block', marginLeft: 14, padding: '2px 12px', borderRadius: R.chip, background: C.tagBg, ...ty('code', 30), color: C.tag, boxShadow: `0 0 0 ${SW.thumb}px ${C.tag}`, opacity: chipP, transform: `scale(${0.7 + 0.3 * chipP})`}}>&lt;front camera image&gt;</span>
                  )}
                  {i === curLine && f < P_TYPE_END + 10 && <span style={{color: C.amber, opacity: f > P_TYPE_END && Math.floor(f / 8) % 2 ? 0 : 1}}>▍</span>}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};

const Act1: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f > A1out + 24) return null;
  const exit = sp(f, A1out, fps, {damping: 22, stiffness: 100});
  const m = sp(f, T.split, fps, {damping: 22, stiffness: 90});
  const mv = sp(f, P_OUT, fps, {damping: 22, stiffness: 90});
  const g0 = {x: lerp(THUMB.x, BIG.x, mv), y: lerp(THUMB.y, BIG.y, mv), w: lerp(THUMB.w, BIG.w, mv), h: lerp(THUMB.h, BIG.h, mv)};
  const g = {x: lerp(g0.x, TOP.x, m), y: lerp(g0.y, TOP.y, m), w: lerp(g0.w, TOP.w, m), h: lerp(g0.h, TOP.h, m)};
  const imgP = sp(f, CHIP_AT, fps, {damping: 18, stiffness: 140});
  const rise = sp(f, T.split + 6, fps, {damping: 20, stiffness: 90});
  const skillOn = sp(f, T.fixStart + 34, fps, {damping: 16, stiffness: 200});
  const appear = sp(f, P_OUT + 12, fps, {damping: 20, stiffness: 110});
  return (
    <AbsoluteFill style={{opacity: 1 - exit, transform: `scale(${1 - 0.04 * exit})`, filter: exit > 0.01 ? `blur(${exit * 14}px)` : undefined}}>
      <div style={{position: 'absolute', left: 40, right: 40, top: 60}}>
        <Still at={0} out={T.cap2 - 10} instant>
          <div style={{...ty('display', 62, 1.15), color: C.head}}>Can a frontier model drive?</div>
        </Still>
      </div>
      <div style={{position: 'absolute', left: 40, right: 40, top: 50}}>
        <Still at={T.cap2 + 2}>
          <div style={{...ty('display', 48, 1.18), color: C.text}}>
            <span style={{color: C.amberL}}>DriveTutor:</span> a harness that lets<br />frontier models drive.
          </div>
        </Still>
      </div>
      <Prompt />
      {/* base label rides with its tile */}
      {/* the prompt's camera image is the base clip's first frame; it grows into the base tile and starts playing */}
      {f >= P_OUT && (
        <div style={{position: 'absolute', left: g.x, top: g.y - 58, ...ty('ui', 40), color: C.head, whiteSpace: 'nowrap', opacity: Math.min(1, appear * 1.4)}}>Frontier model alone <span style={{color: C.muted}}>(Claude Opus 5.5)</span></div>
      )}
      {f >= CHIP_AT && (
        <div style={{opacity: Math.min(1, imgP * 1.4), transform: `translateY(${30 * (1 - imgP)}px)`}}>
          <Tile t={{slot: BASE, start: T.baseStart, ...g, ok: false, badge: 'collision', badgeSize: 36, position: '50% 100%', chipFrom: P_OUT + 4}} />
        </div>
      )}
      {f >= T.split && (
        <div style={{opacity: Math.min(1, rise * 1.4), transform: `translateY(${(1 - rise) * 80}px)`}}>
          <div style={{position: 'absolute', left: BOT.x, top: BOT.y - 58, ...ty('ui', 40), color: C.amberL}}>+ DriveTutor harness</div>
          <Tile t={{slot: FIX, start: T.fixStart, ...BOT, ok: true, badge: 'route completed', badgeSize: 36, position: '50% 100%', live: true}}>
            <Pill style={{left: 12, bottom: 12, opacity: Math.min(1, skillOn * 1.5), transform: `scale(${0.8 + 0.2 * skillOn})`, transformOrigin: '0% 100%'}} size={30}>
              <Gear rot={f * 3} />
              <span style={{color: C.muted}}>skill in use:</span>
              <span style={{color: C.amberL}}>back-off</span>
            </Pill>
          </Tile>
        </div>
      )}
    </AbsoluteFill>
  );
};

const BAR = {x: 60, y: 760, w: 960, h: 110};
// route completion, held-out HUGSIM (paper harness ablation: actions only 15.8 -> full harness 65.3)
const Count: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < CNT.at - 2 || f > CNT.out + 24) return null;
  const exit = sp(f, CNT.out, fps, {damping: 22, stiffness: 100});
  const v = f < CNT.count ? LADDER.actionsOnly : countTo(f, fps, CNT.count, LADDER.actionsOnly, LADDER.rewind, CNT.dur);
  const big = sp(f, CNT.count, fps, {damping: 24, stiffness: 200});
  const endX = (p: number) => BAR.x + (BAR.w * p) / 100;
  const right = (p: number) => W - endX(p);
  return (
    <AbsoluteFill style={{opacity: 1 - exit, filter: exit > 0.01 ? `blur(${exit * 14}px)` : undefined}}>
      <Still at={CNT.at} style={{position: 'absolute', inset: 0}}>
        <div style={{position: 'absolute', left: BAR.x, top: 330, ...ty('display', 80, 1.1), color: C.head}}>Routes completed</div>
        <div style={{position: 'absolute', left: BAR.x, top: 430, ...ty('body', 44), color: C.muted}}>held-out HUGSIM scenes</div>
        {/* each number sits above its bar end, each label below it */}
        <div style={{position: 'absolute', right: right(LADDER.actionsOnly), top: BAR.y - 16 - 58, ...ty('num', 58, 1), color: C.muted, whiteSpace: 'nowrap'}}>{LADDER.actionsOnly.toFixed(1)}%</div>
        <div style={{position: 'absolute', right: right(LADDER.rewind), top: BAR.y - 16 - 160, ...ty('num', 160, 1), color: C.tealL, whiteSpace: 'nowrap', opacity: Math.min(1, big * 1.5)}}>{v.toFixed(1)}%</div>
        <div style={{position: 'absolute', left: BAR.x, top: BAR.y, width: BAR.w, height: BAR.h, borderRadius: R.bar, background: C.track, overflow: 'hidden'}}>
          <div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${LADDER.actionsOnly}%`, background: C.red}} />
          {f >= CNT.count && <div style={{position: 'absolute', left: `${LADDER.actionsOnly}%`, top: 0, bottom: 0, width: `${v - LADDER.actionsOnly}%`, background: `linear-gradient(90deg, ${C.teal}, ${C.tealL})`}} />}
        </div>
        <div style={{position: 'absolute', left: BAR.x, top: BAR.y + BAR.h + 16, ...ty('label', 44), color: C.muted, whiteSpace: 'nowrap'}}>
          Claude Opus <span style={{color: C.amberL, opacity: Math.min(1, big * 1.5)}}>+ DriveTutor harness</span>
        </div>
        <div style={{position: 'absolute', right: right(100), top: BAR.y + BAR.h + 20, ...ty('label', 34), color: C.muted, whiteSpace: 'nowrap'}}>100%</div>
      </Still>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- act 2: student
const G2 = {x: 40, y: 162, gap: 10, tw: 494, th: 240};

const Score: React.FC<{label: string; a: number; b: number}> = ({label, a, b}) => (
  <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
    <span style={{...ty('body', 42), color: C.head}}>{label}</span>
    <span style={{...ty('num', 64, 1), color: C.tealL, whiteSpace: 'nowrap'}}>
      <span style={{color: C.muted}}>{a.toFixed(1)}</span> <span style={{fontFamily: ARROW, fontSize: '0.75em'}}>→</span> {b.toFixed(1)}
    </span>
  </div>
);

const Act2: React.FC = () => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  if (f < S0 - 2) return null;
  return (
    <AbsoluteFill>
      <div style={{position: 'absolute', left: 40, right: 40, top: 36}}>
        <Still at={S0}>
          <div style={{...ty('display', 38, 1.15), color: C.head, whiteSpace: 'nowrap', marginTop: 8}}>Distilled into a compact 2B-parameter driving policy</div>
        </Still>
      </div>
      <Still at={S0 + 6} style={{position: 'absolute', left: 40, top: 102, ...ty('ui', 40), color: C.head}}>Original VLA</Still>
      <Still at={S0 + 6} style={{position: 'absolute', left: 546, top: 102, ...ty('ui', 40), color: C.tealL}}>DriveTutor student</Still>
      {STUD.map((r, i) => {
        const y = G2.y + i * (G2.th + G2.gap);
        const enterB = sp(f, S0 + 4 + i * 3, fps, {damping: 20, stiffness: 110});
        const enterF = sp(f, S0 + 6 + i * 3, fps, {damping: 20, stiffness: 110});
        const wake = sp(f, r.ftStart - 8, fps, {damping: 24, stiffness: 200});
        const bench = <Pill style={{left: 12, top: 12}}>{r.bench}</Pill>;
        return (
          <React.Fragment key={i}>
            <Tile t={{slot: r.base, start: SB, x: G2.x, y, w: G2.tw, h: G2.th, ok: false, badge: r.fail, badgeSize: 30, position: '50% 62%', children: bench}} style={{opacity: enterB, transform: `translateY(${(1 - enterB) * 40}px)`}} />
            <Tile t={{slot: r.ft, start: r.ftStart, x: G2.x + G2.tw + G2.gap, y, w: G2.tw, h: G2.th, ok: true, badge: r.ok, badgeSize: 30, position: '50% 62%', wake}} style={{opacity: enterF, transform: `translateY(${(1 - enterF) * 40}px)`}} />
          </React.Fragment>
        );
      })}
      <div style={{position: 'absolute', left: 44, right: 44, top: 1178}}>
        <Still at={SCORE}>
          <div style={{display: 'flex', flexDirection: 'column', gap: 14}}>
            <Score label="HUGSIM driving score" a={HUGSIM_HD.base} b={HUGSIM_HD.finetuned} />
            <Score label="Alpasim score" a={ALPASIM.base} b={ALPASIM.finetuned} />
          </div>
        </Still>
      </div>
    </AbsoluteFill>
  );
};

const Background: React.FC = () => {
  const f = useCurrentFrame();
  const drift = f / SHORT8_END;
  return (
    <AbsoluteFill style={{background: C.bg, overflow: 'hidden'}}>
      <div style={{position: 'absolute', inset: -200, ...FX.bgTexture, transform: `translate(${-30 * drift * FX.bgDrift}px, ${-160 * drift * FX.bgDrift}px)`}} />
      <div style={{position: 'absolute', inset: 0, background: FX.vignette}} />
    </AbsoluteFill>
  );
};

export const Short8: React.FC = () => (
  <AbsoluteFill style={{background: C.bg}}>
    <Background />
    <Act1 />
    <Count />
    <Act2 />
  </AbsoluteFill>
);

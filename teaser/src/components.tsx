import React from 'react';
import {Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {CLIPS} from './clipsMeta';
import {C, FX, INTER, MONO, R, ty} from './theme';

export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

/** Spring from 0 to 1 that starts at absolute frame `start`. */
export const useSpring = (start: number, config: Partial<{damping: number; stiffness: number; mass: number}> = {}, durationInFrames?: number) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  return spring({frame: f - start, fps, config: {damping: 18, stiffness: 120, mass: 0.9, ...config}, durationInFrames});
};
export const sp = (f: number, start: number, fps: number, config: Partial<{damping: number; stiffness: number; mass: number}> = {}, durationInFrames?: number) =>
  spring({frame: f - start, fps, config: {damping: 18, stiffness: 120, mass: 0.9, ...config}, durationInFrames});

/** A run clip that shows its first frame before `start`, plays from `start`, then holds its last frame. */
export const Clip: React.FC<{slot: string; start: number; style?: React.CSSProperties; fit?: 'cover' | 'contain'; position?: string}> = ({slot, start, style, fit = 'cover', position = 'center'}) => {
  // Frames are JPGs exported by scripts/make_clips.py (OffthreadVideo needs glibc >= 2.35; this machine has 2.34).
  const f = useCurrentFrame();
  const n = CLIPS[slot].frames;
  const s: React.CSSProperties = {position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: fit, objectPosition: position, ...(FX.clipFilter ? {filter: FX.clipFilter} : {}), ...style}; // r24: optional per-theme footage grade
  const i = Math.max(0, Math.min(n - 1, f - start));
  return <Img src={staticFile(`clips/${slot}/${String(i).padStart(4, '0')}.jpg`)} style={s} />;
};

/** Sim time and playback speed of a clip at absolute frame f (from clipsMeta). */
export const clipState = (slot: string, start: number, f: number) => {
  const m = CLIPS[slot];
  const i = Math.max(0, Math.min(m.frames - 1, f - start));
  const t = m.simTimes[i];
  const t2 = m.simTimes[Math.min(m.frames - 1, i + 1)];
  const raw = (t2 - t) * 30;
  const snap = m.speeds.reduce((a, b) => (Math.abs(b - raw) < Math.abs(a - raw) ? b : a), m.speeds[0]);
  const speed = i >= m.frames - 1 || f < start ? 0 : snap;
  return {t, speed, ended: f >= start + m.frames - 1, started: f >= start};
};

export const XIcon: React.FC<{size?: number; color?: string; stroke?: number}> = ({size = 18, color = '#fff', stroke = 3.2}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" style={{display: 'block'}}>
    <path d="M6 6l12 12M18 6L6 18" />
  </svg>
);
export const CheckIcon: React.FC<{size?: number; color?: string; stroke?: number}> = ({size = 18, color = '#fff', stroke = 3.2}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={stroke} strokeLinecap="round" strokeLinejoin="round" style={{display: 'block'}}>
    <path d="M4.5 12.5l5 5 10-11" />
  </svg>
);
export const SearchIcon: React.FC<{size?: number}> = ({size = 22}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={C.amber} strokeWidth={2.6} strokeLinecap="round" style={{display: 'block'}}>
    <circle cx="11" cy="11" r="7" />
    <path d="M20 20l-4-4" />
  </svg>
);
export const Spinner: React.FC<{size?: number; rot: number; color?: string}> = ({size = 20, rot, color = C.amberL}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={3} strokeLinecap="round" style={{display: 'block', transform: `rotate(${rot}deg)`}}>
    <path d="M12 3a9 9 0 1 1-9 9" />
  </svg>
);

/** Red/teal outcome badge with an SVG icon (no glyph fallback issues). */
export const Badge: React.FC<{ok: boolean; text: string; size?: number; style?: React.CSSProperties}> = ({ok, text, size = 22, style}) => (
  <div
    style={{
      display: 'inline-flex', alignItems: 'center', gap: size * 0.35, padding: `${size * 0.28}px ${size * 0.55}px`, borderRadius: size * R.badge,
      background: ok ? C.teal : C.red, color: ok ? C.tealInk : C.onRed, ...ty('badge', size), whiteSpace: 'nowrap',
      boxShadow: FX.badgeShadow(ok), ...style,
    }}
  >
    {ok ? <CheckIcon size={size * 0.95} color={C.tealInk} /> : <XIcon size={size * 0.85} color={C.onRed} />}
    {text}
  </div>
);

/** Kinetic word reveal: each word rises and unblurs with a stagger. */
// Revision 2: fast (settled in ~0.4 s), light blur only, so headlines are readable almost at once.
export const Kinetic: React.FC<{text: string; start: number; style?: React.CSSProperties; stagger?: number; color?: string}> = ({text, start, style, stagger = 1}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const words = text.split(' ');
  return (
    <span style={{display: 'inline', ...style}}>
      {words.map((w, i) => {
        const p = sp(f, start + i * stagger, fps, {damping: 24, stiffness: 280});
        return (
          <span key={i} style={{display: 'inline-block', whiteSpace: 'pre', opacity: Math.min(1, p * 1.6), transform: `translateY(${(1 - p) * 0.35}em)`, filter: `blur(${Math.max(0, 1 - p) * 3}px)`}}>
            {w + (i < words.length - 1 ? ' ' : '')}
          </span>
        );
      })}
    </span>
  );
};

/** Number counting with a spring. */
export const countTo = (f: number, fps: number, start: number, from: number, to: number, dur = 30) => {
  const p = sp(f, start, fps, {damping: 22, stiffness: 70}, dur);
  return from + (to - from) * p;
};

export const Mono: React.FC<{children: React.ReactNode; size?: number; color?: string; weight?: number; style?: React.CSSProperties}> = ({children, size = 22, color = C.muted, weight = 500, style}) => (
  <span style={{font: `${weight} ${size}px ${MONO}`, color, ...style}}>{children}</span>
);

export const fade = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);

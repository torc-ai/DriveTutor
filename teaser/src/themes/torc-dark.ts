// Theme: torc-dark (r24 experiment): the Torc palette on a charcoal ground for more vibrance. Torc red (lifted one step
// for contrast on dark) = DriveTutor / skills / teacher; vivid blue on the slate blue's hue = success / student; steel grey
// + cross = failure. Same layout and type as the other themes; only colour tokens differ.
import type {CSSProperties} from 'react';
import {loadFont as loadSans} from '@remotion/google-fonts/Geist';
import {loadFont as loadMono} from '@remotion/google-fonts/GeistMono';

const SANS = loadSans('normal', {weights: ['500', '600', '700'], subsets: ['latin']}).fontFamily;
const CODE = loadMono('normal', {weights: ['500'], subsets: ['latin']}).fontFamily;

// Legacy names kept so every file that imports them still resolves.
export const SG = SANS;
export const INTER = SANS;
export const MONO = CODE;
export const ARROW = SANS;

// Colour meaning never changes: accent (violet) = teacher / skills / DriveTutor, green-teal = success / student,
// coral-red + cross = failure. The token names (amber, teal, ...) are the historical ones.
export const C = {
  bg: '#1B1E21', // near-black charcoal (darker step of Torc charcoal #2F3235)
  panel: '#2F3235', // cards: Torc charcoal
  panel2: '#34383C',
  line: '#454A50',
  line2: '#3B4045',
  text: '#F1F1F1', // Torc light grey
  muted: '#B4BCC4',
  dim: '#5F6870', // decoration only, never text
  head: '#FFFFFF',
  amber: '#D0243C', // accent: Torc red lifted one step so it holds on charcoal (fill, border, icons)
  amberL: '#F0566A', // accent text on dark (5.6:1 on #1B1E21)
  amberDim: '#4A1F27',
  teal: '#2A7FC6', // success / student: vivid blue on the slate blue's hue
  tealL: '#63AEEF', // success text on dark (7.4:1)
  tealInk: '#FFFFFF',
  red: '#5B6168', // failure: steel grey fill + cross, so red stays the DriveTutor colour
  onRed: '#FFFFFF',
  tag: '#D8D8D8', // <image> chip ink, thumbnail keyline, "reasoning" stream
  tagBg: '#2B3036',
  bubble: '#262A2E',
  track: '#33383D',
  frame: '#3A3F44',
  scrim: '#16191C',
  wait: '#1B1E21',
};

type Spec = {family: string; weight: number; scale: number; track: string; style?: 'normal' | 'italic'; tnum?: boolean; upper?: boolean; space?: string};
export const TYPE: Record<'display' | 'kicker' | 'eyebrow' | 'sub' | 'ui' | 'body' | 'label' | 'num' | 'code' | 'badge' | 'small', Spec> = {
  display: {family: SANS, weight: 700, scale: 1, track: '-0.02em'},
  kicker: {family: SANS, weight: 700, scale: 1, track: '-0.015em'},
  eyebrow: {family: SANS, weight: 700, scale: 1, track: '0.24em'},
  sub: {family: SANS, weight: 600, scale: 0.95, track: '-0.01em'},
  ui: {family: SANS, weight: 600, scale: 1, track: '-0.005em'},
  body: {family: SANS, weight: 500, scale: 1, track: '-0.005em'},
  label: {family: SANS, weight: 600, scale: 1, track: '0em'},
  num: {family: SANS, weight: 700, scale: 1, track: '-0.025em', tnum: true},
  code: {family: CODE, weight: 500, scale: 0.95, track: '-0.01em'},
  badge: {family: SANS, weight: 700, scale: 1, track: '0em'},
  small: {family: SANS, weight: 500, scale: 1, track: '0.005em'},
};
export const ty = (role: keyof typeof TYPE, px: number, lh?: number): CSSProperties => {
  const s = TYPE[role];
  return {
    font: `${s.style ?? 'normal'} ${s.weight} ${Math.round(px * s.scale)}px${lh ? `/${lh}` : ''} ${s.family}`,
    letterSpacing: s.track,
    ...(s.space ? {wordSpacing: s.space} : {}),
    ...(s.tnum ? {fontVariantNumeric: 'tabular-nums lining-nums'} : {}),
    ...(s.upper ? {textTransform: 'uppercase'} : {}),
  };
};

// Generous radii. R.badge is a multiplier of the badge size (1 = pill).
export const R = {win: 24, bubble: 18, chip: 10, thumb: 22, tile: 18, badge: 1, bar: 14, block: 22, label: 999, bgTile: 20, dot: 999};
export const SW = {win: 1.5, thumb: 1, tile: 3, block: 2, ring: 1};

// Soft diffuse shadows, tinted by the sage ground: "cards floating on paper".
const SH = '0,0,0';
export const FX = {
  clipFilter: 'saturate(1.2) contrast(1.06)' as string | undefined,
  winShadow: (a: number) => `0 30px 70px -22px rgba(${SH},0.6), 0 0 0 ${6 * a}px rgba(208,36,60,0.28)`,
  thumbShadow: `0 28px 60px -20px rgba(${SH},0.7)`,
  tileShadow: `0 18px 40px -14px rgba(${SH},0.65)`,
  okGlow: `0 0 34px -4px rgba(42,127,198,0.65), 0 18px 40px -14px rgba(${SH},0.6)`,
  badgeShadow: (ok: boolean) => `0 6px 16px -4px rgba(${ok ? '42,127,198' : '0,0,0'},0.6)`,
  blockBg: (a: number) => `rgb(${Math.round(47 - 10 * a)},${Math.round(50 + 20 * a)},${Math.round(53 + 50 * a)})`,
  blockShadow: (a: number) => `0 0 ${30 + 40 * a}px ${-6 + 6 * a}px rgba(42,127,198,${0.25 + 0.45 * a})`,
  particle: {from: [240, 86, 106], reason: [216, 216, 216], to: [99, 174, 239], glow: 0.7},
  bgDrift: 0.4,
  bgImgOpacity: 0,
  bgTexture: {
    background:
      'radial-gradient(ellipse 60% 38% at 82% 18%, rgba(42,127,198,0.22), rgba(42,127,198,0) 70%),' +
      'radial-gradient(ellipse 55% 32% at 15% 85%, rgba(208,36,60,0.16), rgba(208,36,60,0) 70%),' +
      'linear-gradient(180deg, #202428 0%, #1B1E21 55%, #16181B 100%)',
    opacity: 1,
  } as CSSProperties,
  vignette: 'radial-gradient(ellipse at 50% 45%, rgba(0,0,0,0) 60%, rgba(0,0,0,0.35) 100%)',
  titleTint: 'rgba(27,30,33,0.35)',
  titleVeil: 'radial-gradient(ellipse at 50% 45%, rgba(27,30,33,0.82), rgba(27,30,33,0.97) 70%)',
  titleBgOpacity: 0.7,
  titleBgFilter: 'saturate(0.35)',
  scrimShadow: `0 4px 14px rgba(${SH},0.5), 0 0 0 1px rgba(255,255,255,0.08)`,
};

export const W = 1080;
export const H = 1350;
export const SAFE_BOTTOM = H * 0.88; // nothing essential below this line (LinkedIn UI)

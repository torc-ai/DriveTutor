// Theme: site: matches the project website's "sage + deep teal" theme (static/css/theme.css). Pale sage ground #F4F7F4,
// green-black ink #14211F, deep teal #1F5F63 for success / student (the site's accent), and Torc red #AE1F33 kept for
// DriveTutor / skills / teacher (as in the site's title and skill library). Failure stays a dark fill + cross.
// Built from torc.ts by swapping colour tokens only; layout, type and timing are unchanged.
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
  bg: '#F4F7F4', // site page sage
  panel: '#FFFFFF', // cards
  panel2: '#FAFCFB',
  line: '#D3DFDA', // sage line
  line2: '#E0E8E4',
  text: '#14211F', // site ink
  muted: '#55645F',
  dim: '#A3B4AE', // decoration only, never text
  head: '#14211F',
  amber: '#AE1F33', // accent: Torc red (fill, border, icons)
  amberL: '#AE1F33', // accent text (6.8:1 on #F4F7F4); the red is locked, so fill and text share it
  amberDim: '#EBCDD2',
  teal: '#1F5F63', // success fill / border: the site's deep teal; white text on it (7.6:1)
  tealL: '#1A5357', // success text (8.9:1 on #F4F7F4)
  tealInk: '#FFFFFF',
  red: '#2A3634', // failure: dark green-grey fill, white text (12:1); the cross glyph carries the meaning
  onRed: '#FFFFFF',
  tag: '#24332F', // <image> chip ink, thumbnail keyline, "reasoning" stream
  tagBg: '#EEF3F0',
  bubble: '#E3EFEC',
  track: '#D3DFDA',
  frame: '#FFFFFF',
  scrim: '#FFFFFF',
  wait: '#F4F7F4',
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
const SH = '20,45,40'; // the site's shadow tint
export const FX = {
  clipFilter: 'saturate(1.2) contrast(1.06)' as string | undefined, // r24: livelier footage (HUGSIM renders are flat)
  winShadow: (a: number) => `0 30px 70px -22px rgba(${SH},0.24), 0 6px 18px rgba(${SH},0.06), 0 0 0 ${6 * a}px rgba(174,31,51,0.20)`,
  thumbShadow: `0 28px 60px -20px rgba(${SH},0.32), 0 4px 14px rgba(${SH},0.08)`,
  tileShadow: `0 18px 40px -14px rgba(${SH},0.30), 0 3px 10px rgba(${SH},0.08)`,
  okGlow: `0 18px 44px -12px rgba(31,95,99,0.45), 0 3px 10px rgba(${SH},0.08)`,
  badgeShadow: (ok: boolean) => `0 6px 16px -4px rgba(${ok ? '31,95,99' : '42,54,52'},0.45)`,
  blockBg: (a: number) => `rgb(${Math.round(255 - 28 * a)},${Math.round(255 - 16 * a)},${Math.round(255 - 19 * a)})`,
  blockShadow: (a: number) => `0 ${8 + 14 * a}px ${30 + 26 * a}px -10px rgba(31,95,99,${0.16 + 0.28 * a}), 0 3px 10px rgba(${SH},0.06)`,
  particle: {from: [174, 31, 51], reason: [36, 51, 47], to: [31, 95, 99], glow: 0.4},
  // background: the site's page: pale sage gradient, a soft teal glow top-right and a faint red one bottom-left (as in the site hero)
  bgDrift: 0.4,
  bgImgOpacity: 0,
  bgTexture: {
    background:
      'radial-gradient(ellipse 60% 38% at 82% 20%, rgba(79,160,160,0.22), rgba(79,160,160,0) 70%),' +
      'radial-gradient(ellipse 55% 32% at 15% 82%, rgba(174,31,51,0.08), rgba(174,31,51,0) 70%),' +
      'linear-gradient(180deg, #F7FAF8 0%, #F1F6F3 50%, #E5EEEA 100%)',
    opacity: 1,
  } as CSSProperties,
  vignette: 'none',
  // end card
  titleTint: 'rgba(229,238,234,0.35)',
  titleVeil: 'radial-gradient(ellipse at 50% 45%, rgba(244,247,244,0.82), rgba(244,247,244,0.97) 70%)',
  titleBgOpacity: 0.7,
  titleBgFilter: 'saturate(0.35)',
  scrimShadow: `0 4px 14px rgba(${SH},0.20), 0 0 0 1px rgba(${SH},0.06)`,
};

export const W = 1080;
export const H = 1350;
export const SAFE_BOTTOM = H * 0.88; // nothing essential below this line (LinkedIn UI)

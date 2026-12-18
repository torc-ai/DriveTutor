// Theme: torc: Torc brand palette (Brand Guidelines 2026-2027, p. 12). Light grey ground #F1F1F1, charcoal #2F3235 text,
// Torc red #AE1F33 (locked, unmodified) as the accent for DriveTutor / skills / teacher, slate blue #39546B for success / student,
// and charcoal + cross for failure (no bright red, so the brand red never reads as an error). Built from soft-creative-agency
// by swapping colour tokens only; layout and type are unchanged (Geist stands in for the brand's Mundial).
// r23 (more vibrant): success / student is a saturated blue on the slate blue's hue (#1F6FB0 fill, #1A5F99 text) instead
// of #39546B itself, the background blobs and glows are stronger, and the prompt bubble is tinted blue. Red, charcoal and
// greys are unchanged. r24: footage gets a light saturation / contrast grade (FX.clipFilter).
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
  bg: '#F1F1F1', // Torc light grey
  panel: '#FFFFFF', // cards
  panel2: '#FBFBFB',
  line: '#D8D8D8', // Torc mid grey
  line2: '#E9E9E9',
  text: '#2F3235', // Torc charcoal
  muted: '#4F5A64',
  dim: '#A3ADB7', // decoration only, never text
  head: '#2F3235',
  amber: '#AE1F33', // accent: Torc red (fill, border, icons)
  amberL: '#AE1F33', // accent text (6.6:1 on #F1F1F1); the red is locked, so fill and text share it
  amberDim: '#EBCDD2',
  teal: '#1F6FB0', // success fill / border: vivid blue on the slate blue's hue (208 deg); white text on it (5.5:1)
  tealL: '#1A5F99', // success text (6.4:1 on #F1F1F1)
  tealInk: '#FFFFFF',
  red: '#2F3235', // failure: charcoal fill, white text (12:1); the cross glyph carries the meaning
  onRed: '#FFFFFF',
  tag: '#2F3944', // <image> chip ink, thumbnail keyline, "reasoning" stream
  tagBg: '#F3F4F5',
  bubble: '#E8EEF5',
  track: '#D8D8D8',
  frame: '#FFFFFF',
  scrim: '#FFFFFF',
  wait: '#F1F1F1',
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
const SH = '47,50,53';
export const FX = {
  clipFilter: 'saturate(1.2) contrast(1.06)' as string | undefined, // r24: livelier footage (HUGSIM renders are flat)
  winShadow: (a: number) => `0 30px 70px -22px rgba(${SH},0.24), 0 6px 18px rgba(${SH},0.06), 0 0 0 ${6 * a}px rgba(174,31,51,0.20)`,
  thumbShadow: `0 28px 60px -20px rgba(${SH},0.32), 0 4px 14px rgba(${SH},0.08)`,
  tileShadow: `0 18px 40px -14px rgba(${SH},0.30), 0 3px 10px rgba(${SH},0.08)`,
  okGlow: `0 18px 44px -12px rgba(31,111,176,0.50), 0 3px 10px rgba(${SH},0.08)`,
  badgeShadow: (ok: boolean) => `0 6px 16px -4px rgba(${ok ? '31,111,176' : '47,50,53'},0.45)`,
  blockBg: (a: number) => `rgb(${Math.round(255 - 24 * a)},${Math.round(255 - 14 * a)},${Math.round(255 - 2 * a)})`,
  blockShadow: (a: number) => `0 ${8 + 14 * a}px ${30 + 26 * a}px -10px rgba(31,111,176,${0.18 + 0.30 * a}), 0 3px 10px rgba(${SH},0.06)`,
  particle: {from: [174, 31, 51], reason: [47, 57, 68], to: [31, 111, 176], glow: 0.4},
  // background: near-white to pale sage, plus two very faint soft blobs (sage top-right, lavender bottom-left)
  bgDrift: 0.4,
  bgImgOpacity: 0,
  bgTexture: {
    background:
      'radial-gradient(ellipse 60% 38% at 82% 20%, rgba(31,111,176,0.16), rgba(31,111,176,0) 70%),' +
      'radial-gradient(ellipse 55% 32% at 15% 82%, rgba(174,31,51,0.08), rgba(174,31,51,0) 70%),' +
      'linear-gradient(180deg, #F5F5F5 0%, #F1F1F1 50%, #EAECEE 100%)',
    opacity: 1,
  } as CSSProperties,
  vignette: 'none',
  // end card
  titleTint: 'rgba(234,236,238,0.35)',
  titleVeil: 'radial-gradient(ellipse at 50% 45%, rgba(241,241,241,0.82), rgba(241,241,241,0.97) 70%)',
  titleBgOpacity: 0.7,
  titleBgFilter: 'saturate(0.35)',
  scrimShadow: `0 4px 14px rgba(${SH},0.20), 0 0 0 1px rgba(${SH},0.06)`,
};

export const W = 1080;
export const H = 1350;
export const SAFE_BOTTOM = H * 0.88; // nothing essential below this line (LinkedIn UI)

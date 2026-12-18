// Theme: soft-creative-agency (Creative Agency): cool off-white with an orange accent, purple success and red failure (from the creative-agency palette #111827 #F97316 #EF4444 #A855F7 #F9FAFB); crisp, modern. Built from light-soft-minimal by swapping colour tokens and fonts
// (palette darkened one Tailwind step from the source swatches so text passes WCAG AA; success purple vs fail red stays separable for protan/deutan viewers).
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
  bg: '#F4F5F8', // mid-tone of the background gradient (#F8FAF9 -> #EDF2EF); used for veils
  panel: '#FFFFFF', // cards
  panel2: '#FCFCFD',
  line: '#E5E7EB', // soft card border
  line2: '#F1F2F4', // hairline divider
  text: '#111827', // charcoal
  muted: '#4B5563',
  dim: '#A2A8AF', // decoration only, never text
  head: '#111827',
  amber: '#EA580C', // accent (muted violet): fill, border, icons (5.6:1 on bg)
  amberL: '#C2410C', // accent text (7.2:1 on bg)
  amberDim: '#F9D0BB',
  teal: '#9333EA', // success fill / border; white text on it (4.9:1)
  tealL: '#7E22CE', // success text (5.4:1 on bg)
  tealInk: '#FFFFFF',
  red: '#DC2626', // failure fill / text (4.6:1 on bg, white on it 5.2:1)
  onRed: '#FFFFFF',
  tag: '#2E3645', // <image> chip ink, thumbnail keyline, "reasoning" stream
  tagBg: '#F5F6F8',
  bubble: '#F2F4F7',
  track: '#E5E7EB',
  frame: '#FFFFFF', // idle footage frame: white card edge + soft shadow
  scrim: '#FFFFFF', // label chips on footage (solid white pill + shadow)
  wait: '#F4F5F8', // veil over waiting (dimmed) tiles on the student slide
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
const SH = '17,24,39';
export const FX = {
  clipFilter: undefined as string | undefined, // r24: footage grade (none in this theme)
  winShadow: (a: number) => `0 30px 70px -22px rgba(${SH},0.24), 0 6px 18px rgba(${SH},0.06), 0 0 0 ${6 * a}px rgba(234,88,12,0.12)`,
  thumbShadow: `0 28px 60px -20px rgba(${SH},0.32), 0 4px 14px rgba(${SH},0.08)`,
  tileShadow: `0 18px 40px -14px rgba(${SH},0.30), 0 3px 10px rgba(${SH},0.08)`,
  okGlow: `0 18px 44px -12px rgba(147,51,234,0.42), 0 3px 10px rgba(${SH},0.08)`,
  badgeShadow: (ok: boolean) => `0 6px 16px -4px rgba(${ok ? '147,51,234' : '220,38,38'},0.40)`,
  blockBg: (a: number) => `rgb(${Math.round(255 - 10 * a)},${Math.round(255 - 18 * a)},${Math.round(255 - 2 * a)})`,
  blockShadow: (a: number) => `0 ${8 + 14 * a}px ${30 + 26 * a}px -10px rgba(147,51,234,${0.14 + 0.24 * a}), 0 3px 10px rgba(${SH},0.06)`,
  particle: {from: [234, 88, 12], reason: [46, 54, 69], to: [147, 51, 234], glow: 0.3},
  // background: near-white to pale sage, plus two very faint soft blobs (sage top-right, lavender bottom-left)
  bgDrift: 0.4,
  bgImgOpacity: 0,
  bgTexture: {
    background:
      'radial-gradient(ellipse 55% 35% at 82% 22%, rgba(249,115,22,0.10), rgba(249,115,22,0) 70%),' +
      'radial-gradient(ellipse 50% 30% at 18% 78%, rgba(168,85,247,0.10), rgba(168,85,247,0) 70%),' +
      'linear-gradient(180deg, #F9FAFB 0%, #F4F5F8 50%, #EEF0F4 100%)',
    opacity: 1,
  } as CSSProperties,
  vignette: 'none',
  // end card
  titleTint: 'rgba(238,240,244,0.35)',
  titleVeil: 'radial-gradient(ellipse at 50% 45%, rgba(244,245,248,0.82), rgba(244,245,248,0.97) 70%)',
  titleBgOpacity: 0.7,
  titleBgFilter: 'saturate(0.35)',
  scrimShadow: `0 4px 14px rgba(${SH},0.20), 0 0 0 1px rgba(${SH},0.06)`,
};

export const W = 1080;
export const H = 1350;
export const SAFE_BOTTOM = H * 0.88; // nothing essential below this line (LinkedIn UI)

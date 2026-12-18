// Revision 6 (collaborator notes): base grid moves on 2.5 s after 15.8%; a one-line DriveTutor intro opens the back-off
// beat, then the skill-discovery caption (kept up into the gap beat); HUGSIM clips at a marked x2 without cross-fade;
// gap clip shortened; distill heading; student slide in two stages (039 alone, then three pairs together).
// The r5 source is frozen in src_r5/.
// Revision 5 timeline (30 fps): r4 minus the pass demo, one student slide (supp examples), prompt line 3 lists the
// command's fields. The r4 source is frozen in src_r4/.
// Revision 4 timeline (30 fps), built on revision 3. rod's round-3 rules (FEEDBACK_R3.md): every text stays still on screen for at least
// max(2.5 s, 1.5 s + 0.4 s per word); clips at real time; ~0.5 s breaths; two skills shown well.
// Per-text on-screen durations follow from these constants.
import {CLIPS} from './clipsMeta';

const fr = (slot: string) => CLIPS[slot].frames;

// beat 1: prompt, typed fast, then still; it stays on top through beat 2 and shrinks to a header before skill 1.
// Faithful abridgement of the actions-only (ablo01) prompt: system prompt "You are the driver of a car. You see the
// image of its front camera ... You control the car with one motion command per answer"; step prompt of scene A
// step 0 "Navigation command: go straight. The car is moving at 1.0 m/s."
export const PROMPT_LINES = [
  {text: 'You are the driver of a car.', chip: true, mono: false},
  {text: 'Navigation: go straight. Speed 1.0 m/s.', chip: false, mono: true},
  {text: 'Reply with one motion command: direction, steering, speed.', chip: false, mono: false},
];
export const CPS = 2.0; // characters per frame (r9: was 2.6)
const typeStart = 8;
export const TYPE_END = typeStart + Math.ceil(PROMPT_LINES.reduce((a, l) => a + l.text.length / CPS + 4, 0));
const S = TYPE_END - 68; // r9: slower typing pushes everything after the prompt back (68 = TYPE_END at CPS 2.6)

// beat 2: base harness, 2x2 tiles at 1x (ablo01 runs), fails land 0.4 s apart; the prompt stays on top
export const B2 = {rise: 103 + S, head: 115 + S, failAt: {G: 205 + S, A: 217 + S, E: 229 + S, P: 241 + S} as Record<string, number>, route: 245 + S, out: 320 + S};
// r23: before skill 1, "DriveTutor" + its one-line definition hold big and centred over the dimmed grid (INTRO.at to
// INTRO.move), then slide down to the caption slot as the skill beat starts.
const i0 = 322 + S;
export const INTRO_HOLD = 174; // r32: 5.8 s centred, so the v3d icon (sparkles settle at 6.35 s at x1.25 = 5.1 s) freezes before the move (r29: 165)
export const INTRO_LOGO_SPEED = 1.25;
// skill 1, back-off (E): the skill-discovery caption sits at the bottom from k1 to the tile's return
const k1 = i0 + INTRO_HOLD;
export const B1 = {typeStart, move: k1 + 32};
export const K1 = {start: k1, discIn: k1 + 4, fly: k1 + 8, capIn: k1 + 58, flip: k1 + 60};
export const K1x = {...K1, clip: K1.flip + 18, ok: K1.flip + 18 + fr('r27_fix_5980') - 24, ret: K1.flip + 18 + fr('r27_fix_5980') + 8};
export const K1end = K1x.ret + 20;
// r6: intro line first (8 words: 4.7 s), then the discovery caption (15 words: 7.5 s), which stays into the gap beat
export const INTRO = {at: i0, move: i0 + INTRO_HOLD - 12, out: K1.discIn + 100}; // r23: centred first, so a shorter hold at the bottom
export const DISC = {at: INTRO.out + 2, out: Math.max(K1x.ret, INTRO.out + 2 + 228)};
// skill 3, gap readout (G): model view
const k3 = K1end + 6;
export const K3 = {start: k3, capIn: k3 + 4, fly: k3, flip: k3 + 28};
export const K3x = {...K3, clip: K3.flip + 18, ok: K3.flip + 18 + fr('r6_fix_gap') - 24, ret: K3.flip + 18 + fr('r6_fix_gap') + 8};
export const K3end = K3x.ret + 20;
// full harness: A flips, one count-up 15.8 -> 65.3 (shortened for length, text rule kept)
const f0 = K3x.ret - 6; // starts while the gap tile returns to the grid
export const FULL = {start: f0, flipA: f0 + 4, flipP: f0 + 10, head: f0 + 8, count: f0 + 18, countDur: 30, out: f0 + 250}; // r17: holds until the bottom-left fix clip (206 frames from flipP + 18) has played out (was f0 + 150)
// distill: drives -> trajectory + reasoning -> student VLA
// r23: the distillation heading and a one-line explanation hold big and centred first (label to move), then the
// heading slides up to the top and the clips, chips and student block come in from d1.
const d0 = FULL.out + 8;
export const DIST_HOLD = 110; // 3.7 s centred
const d1 = d0 + 4 + DIST_HOLD + 22; // clips rise once the heading has mostly reached the top
export const DIST = {start: d0, label: d0 + 4, move: d0 + 4 + DIST_HOLD - 12, tiles: d1, chips: d1 + 12, block: d1 + 26, cap: d1 + 34, out: d1 + 34 + 106 + 30}; // r9: +1 s on the teacher drives
// one student slide (r5): 4 pairs Original VLA | Student VLA from the supp grids, all clips 7.0 s from the same sim time.
// Original fails land as their clips end; student badges at the end of the window, held 2.5 s; the two scores from
// 5.0 s into the clips, held 4.7 s (1.5 s + 0.4 s x 8 words).
// r6: the 039 pair plays alone first (others paused, dimmed), then 113, 1820 and 054b together; scores during stage 2.
const e0 = DIST.out + 6;
const c1 = e0 + 14;
const c2 = c1 + Math.max(fr('r7_039_ft'), fr('r6_039_base')) + 12;
const L2 = Math.max(fr('r17_1820_ft'), fr('r17_56bf_ft'), fr('r15_56bf_base'), fr('r17_4951_ft'), 166); // r17: student clips run to the scenario end // r12: 166 = r6 a100 length, keeps 59.0 s
export const EX6 = {start: e0, c1, c2, red: c2 + Math.round((16.5 - 12.5) * 30), score: c2 + 60, out: Math.max(c2 + L2 - 1 + 75 + 24, c2 + 60 + 141 + 24)}; // r9: +0.8 s score hold
// end card
export const TITLE = {start: EX6.out + 4, end: EX6.out + 4 + 136 + 23}; // r9: +0.77 s end card (total 1770 = 59.0 s)
export const END = EX6.out; // r14: end card removed; the video ends on the student slide with the scores up

// Beat start frames (30 fps). Beats overlap a few frames where a spring transition carries one into the next.
// Revision 2: ~36 s (round 1: 39.6 s). Shorter opening, skill beats 104 frames with staggered moves, holds on 37.5 %,
// 65.3 %, the student quote and "route completed".
export const FPS = 30;
export const T = {
  b1: 0, // prompt (opens on the camera image and a half-typed prompt)
  move: 54, // camera move: window shrinks up, grid rises
  b2: 64, // iteration 0 (baseline) fails
  iter0ClipStart: 76,
  s1: 204, // skill 1
  s2: 308, // skill 2
  s3: 412, // skill 3
  fullReveal: 550, // bar: + BEV · clearance, + rewind
  distill: 652,
  compare: 748,
  title: 990,
  end: 1098,
};
export const BEAT = 104; // length of one skill beat
// Inside a skill beat (relative to its start). Order: grey "other steps" segment grows -> strip -> skill row lands
// -> 0.3 s -> flips -> bar.
export const SK = {
  focus: 0,
  pre: 2,
  failed: 4,
  proposes: 12,
  tests: 22,
  keeps: 36,
  drop: 42,
  flip: 64,
  unseenLag: 6,
  bar: 84,
  release: 96,
};

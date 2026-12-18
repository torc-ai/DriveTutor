// Every number and quoted text in the teaser lives here, so rod can swap values without touching the layout.
// Values match the paper tables (HUGSIM) and the 441-scene AlpaSim val runs.

// Harness ablation, held-out HUGSIM (155 scenes: PandaSet 112, KITTI-360 23, Waymo 20), Claude Opus 5.5.
// Paper Table tab:harness-ablation (sec/5_experiments.tex), Compl. % = mean of the three per-dataset shares.
export const COMPLETION = {
  actionsOnly: 15.8, // step 1 "Actions only" (pooled record: 19.4 = 30/155)
  pass: 27.5, // step 5 "+ Pass stopped vehicle" (pooled 28.4)
  backoff: 33.7, // step 7 "+ Back-off maneuver" (pooled 36.8)
  gap: 37.5, // step 8 "+ Gap-width readout" (pooled 40.0)
  full: 65.3, // step 11 "+ Rewind (full harness)" (pooled 62.6; per_scenario.csv gives 64.2 -> NUMBER_MISMATCHES.md #1)
};

// Revision 2: the whole paper ladder (same table, column "Compl. %"), so the bar can stack each step's own gain.
// 1 actions only 15.8 | 2 + overlay 17.3 | 3 + intermediate goal 21.6 | 4 + memory 23.6 | 5 + pass stopped vehicle 27.5
// 6 + reverse 28.1 | 7 + back-off maneuver 33.7 | 8 + gap-width readout 37.5 | 9 + BEV view on turns 42.1
// 10 + path clearance check 47.6 | 11 + rewind 65.3
export const LADDER = {
  actionsOnly: 15.8, overlay: 17.3, goal: 21.6, memory: 23.6, pass: 27.5, reverse: 28.1, backoff: 33.7, gap: 37.5,
  bev: 42.1, clearance: 47.6, rewind: 65.3,
};
// Harness composition (paper suppl, origins table, corrected by NUMBER_MISMATCHES.md #5): 10 steps on top of actions
// only. Loop-found: intermediate goal, memory, pass, reverse, back-off, clearance. Authors: overlay, BEV view, rewind.
// Gap-width readout: one of four example approaches suggested in a class brief (agent-briefs/stalled.md, commit 06b9f316,
// written by the lead/coordinator session, 'any approach is allowed'), built and tested by a coding agent (NUMBER_MISMATCHES #5b).
export const HARNESS = {skills: 10, loop: 7, authors: 3};

// Student ReCogDrive-VLM-2B, held-out HUGSIM, HD-Score (x100). Paper HUGSIM Table 1 / sec 5 text line 260.
// NOTE: base = 27.4 in the paper; our recorded run says 29.4 (official436/_meta_recogdrive_vlm_base/table_row.txt),
// unresolved (NUMBER_MISMATCHES.md #2). Fine-tuned 51.2 = paper (sec/5_experiments.tex, Dec 2026).
export const STUDENT_HD = {base: 27.4, finetuned: 51.2};

// Distillation data (paper sec 5): 40.5K training examples from 204 development scenarios.
export const DISTILL = {scenarios: 204, examplesK: 40.5};

// Footnote under the bar in each beat.
export const LADDER_LABEL = {
  actionsOnly: 'paper harness ablation · step 1 of 11 · actions only',
  pass: 'paper harness ablation · steps 2-5 of 11',
  backoff: 'paper harness ablation · steps 6-7 of 11',
  gap: 'paper harness ablation · step 8 of 11',
  full: 'paper harness ablation · steps 9-11 of 11 · full harness',
};

// Verbatim model text.
// Beat 1: the Actions-only system prompt's first sentence (sim/clients/claude_driver/ablation.py, ACTIONS_SYSTEM_PROMPT)
// and the step prompt of scene A's Actions-only run (log.jsonl step 0).
export const PROMPT = {
  before: 'You are the driver of a car.',
  after: 'You see the image of its front camera and decide how to drive.',
  nav: 'Navigation command: go straight.',
};
// Beat 2: scene A (nuScenes 0138 medium-00), Actions-only run, log.jsonl step 40 (sim 10.0 s): action.reason + action.
export const BASELINE_REPLY = {
  reason: 'A white car is stopped just a few metres ahead in my lane, so I stay stopped.',
  action: '{"direction": "straight", "speed_mps": 0.0, "duration_s": 5.0}',
  where: 'scene A · 10.0 s',
};
// Beat 7: fine-tuned student, Waymo 106762673266 medium-00, recogdrive_inputs/prompts.jsonl step 72 (sim 18.0 s), raw_text.
export const STUDENT_REASON = {
  text: 'The white car ahead has been standing still in my lane for several seconds, and the left side of the road is clear with nothing coming, so I keep passing it on the left at a moderate speed.',
  simTime: 18.0,
  // Revision 2: on screen, a verbatim excerpt (two verbatim pieces of the sentence above, joined by an ellipsis).
  excerpt: ['The white car ahead has been standing still in my lane', 'so I keep passing it on the left'],
};
// Beat 7 outcomes (tables/hugsim_eval155_all_agents.csv; student eval.json has no end_reason field).
export const COMPARE = {
  scene: 'scene D · Waymo · held-out',
  baseFailure: 'collision', // base_vlm_status = collision_vehicle at 3.25 s, score 0.087
  ftOutcome: 'route completed', // ft_teacher_rewind_status = completed, score 0.992
};

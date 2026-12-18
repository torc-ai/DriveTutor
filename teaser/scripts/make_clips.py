#!/usr/bin/env python3
"""Cut the teaser's clips out of logged HUGSIM runs (read-only) into public/clips/ (<slot>.mp4 and <slot>/NNNN.jpg frames;
the Remotion project plays the JPG frames because OffthreadVideo needs glibc >= 2.35 and this machine has 2.34).

    python make_clips.py            # all clips
    python make_clips.py iter1_A    # one clip

Every frame is the front camera of the run (top-middle 800x450 panel of the run's video.mp4, one frame per 0.25 s
sim step). Output is 30 fps: sim time advances `speed` x real time per segment; consecutive sim frames cross-fade.
On DriveTutor-harness clips (`path`), the path the model drew at that step (answer.path_px, in the same 800x450 image)
is drawn in amber; steps without a model answer (e.g. the back-off manoeuvre, which the client drives) draw nothing.
Writes clips.json next to the clips: run dir, end_reason, sim time span and speed per segment, output length.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(__file__))
from runs import ABL_DEV01, ABL_EVAL, TEACHER, STUDENT, video_frames, log_rows, end_reason

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))  # teaser/
OUT = os.path.join(ROOT, 'public', 'clips')
FPS = 30
AMBER = (242, 169, 59)

S = f'{STUDENT}'
CLIPS = {
    # ---- beat 2, iteration 0: "Actions only" (ablo01), all fail
    'iter0_A': dict(run=f'{ABL_DEV01}/scene-0138_medium_00', segs=[(5.75, None, 4)]),
    'iter0_B': dict(run=f'{ABL_DEV01}/scene-0418_medium_01', segs=[(0.0, None, 1)]),
    'iter0_C': dict(run=f'{ABL_DEV01}/0000_10720_10920_medium_00', segs=[(5.0, None, 4)]),
    'iter0_D': dict(run=f"{ABL_EVAL['ablo01']}/106762673266_0_200_medium_00", segs=[(4.0, None, 4)]),
    'iter0_E': dict(run=f"{ABL_EVAL['ablo01']}/113_hard_00", segs=[(0.0, None, 2)]),
    'iter0_F': dict(run=f"{ABL_EVAL['ablo01']}/0000_6180_6380_medium_01", segs=[(3.0, None, 2)]),
    # ---- beats 3-5: tiles that flip to solved
    'iter1_A': dict(run=f"{TEACHER['rep1']}/scene-0138_medium_00", segs=[(4.5, None, 2)], path=True, cap=16),
    'iter1_D': dict(run=f"{ABL_EVAL['ablo07']}/106762673266_0_200_medium_00", segs=[(4.0, None, 2)], path=True, cap=16),
    'iter2_B': dict(run=f"{TEACHER['rep1']}/scene-0418_medium_01", segs=[(1.75, None, 2)], path=True, cap=12),
    'iter2_E': dict(run=f"{ABL_EVAL['ablo09']}/113_hard_00", segs=[(4.0, None, 2)], path=True, cap=12),
    'iter3_C': dict(run=f"{TEACHER['rep1']}/0000_10720_10920_medium_00", segs=[(1.75, None, 2)], path=True, cap=10),
    'iter3_F': dict(run=f"{ABL_EVAL['ablo10']}/0000_6180_6380_medium_01", segs=[(9.5, None, 2)], path=True, cap=10),
    # ---- beat 6: teacher rollouts (full harness, rep1, dev, completed)
    'distill_1': dict(run=f"{TEACHER['rep1']}/0000_1560_1760_hard_00", segs=[(3.0, 13.0, 2)], path=True),
    'distill_2': dict(run=f"{TEACHER['rep1']}/398895700423_0_200_medium_00", segs=[(3.0, 13.0, 2)], path=True),
    'distill_3': dict(run=f"{TEACHER['rep1']}/148697329729_0_200_medium_00", segs=[(0.0, 10.0, 2)], path=True),
    'distill_4': dict(run=f"{TEACHER['rep1']}/0000_1290_1490_easy_00", segs=[(6.0, 16.0, 2)], path=True),
    'distill_5': dict(run=f"{TEACHER['rep1']}/scene-0062_medium_00", segs=[(3.0, 13.0, 2)], path=True),
    'distill_6': dict(run=f"{TEACHER['rep1']}/scene-0661_medium_00", segs=[(3.0, 13.0, 2)], path=True),
    'distill_7': dict(run=f"{TEACHER['rep1']}/scene-0254_medium_00", segs=[(3.0, 13.0, 2)], path=True),
    'distill_8': dict(run=f"{TEACHER['rep1']}/0000_10720_10920_hard_00", segs=[(1.0, 11.0, 2)], path=True),
    # ---- beat 7: student, held-out Waymo 106762673266 medium-00 (= tile D)
    'compare_base': dict(run=f'{S}/waymo_recogdrive_vlm_base/106762673266_0_200_medium_00', segs=[(0.0, None, 1)]),
    'compare_finetuned': dict(run=f'{S}/waymo_recogdrive_vlm_ft_teacher_rewind/106762673266_0_200_medium_00',
                              segs=[(0.0, 3.25, 1), (3.25, 29.0, 8), (29.0, None, 24)]),
    # revision 2: both start at sim 2.0 s (cuts 2 s of identical following); the student's pass (sim ~17-29 s) at 5x
    'compare_base_r2': dict(run=f'{S}/waymo_recogdrive_vlm_base/106762673266_0_200_medium_00', segs=[(2.0, None, 1)]),
    'compare_ft_r2': dict(run=f'{S}/waymo_recogdrive_vlm_ft_teacher_rewind/106762673266_0_200_medium_00',
                          segs=[(2.0, 3.25, 1), (3.25, 17.0, 10), (17.0, 29.0, 5), (29.0, None, 40)]),
    # ---- revision 3: real time (1x) wherever possible
    'r3_base_A': dict(run=f'{ABL_DEV01}/scene-0138_medium_00', segs=[(16.5, None, 1)]),
    'r3_base_B': dict(run=f'{ABL_DEV01}/scene-0418_medium_01', segs=[(0.25, None, 1)]),
    'r3_base_D': dict(run=f"{ABL_EVAL['ablo01']}/106762673266_0_200_medium_00", segs=[(15.0, None, 1)]),
    'r3_base_E': dict(run=f"{ABL_EVAL['ablo01']}/113_hard_00", segs=[(3.75, None, 1)]),
    'r3_fix_A': dict(run=f"{TEACHER['rep1']}/scene-0138_medium_00", segs=[(4.5, 10.5, 1)], path=True),
    'r3_fix_B': dict(run=f"{TEACHER['rep1']}/scene-0418_medium_01", segs=[(1.75, 8.0, 1)], path=True),
    'r3_fix_D': dict(run=f"{ABL_EVAL['ablo07']}/106762673266_0_200_medium_00", segs=[(3.5, 8.5, 1)], path=True),
    'r3_fix_E': dict(run=f"{ABL_EVAL['ablo09']}/113_hard_00", segs=[(7.0, 12.5, 1)], path=True),
    'r3_distill_1': dict(run=f"{TEACHER['rep1']}/0000_1560_1760_hard_00", segs=[(3.0, 9.0, 1)], path=True),
    'r3_distill_2': dict(run=f"{TEACHER['rep1']}/398895700423_0_200_medium_00", segs=[(3.0, 9.0, 1)], path=True),
    'r3_distill_3': dict(run=f"{TEACHER['rep1']}/148697329729_0_200_medium_00", segs=[(0.0, 6.0, 1)], path=True),
    'r3_distill_4': dict(run=f"{TEACHER['rep1']}/scene-0062_medium_00", segs=[(3.0, 9.0, 1)], path=True),
    'r3_cmp_base': dict(run=f'{S}/waymo_recogdrive_vlm_base/106762673266_0_200_medium_00', segs=[(0.5, None, 1)]),
    'r3_cmp_ft': dict(run=f'{S}/waymo_recogdrive_vlm_ft_teacher_rewind/106762673266_0_200_medium_00',
                      segs=[(0.5, 3.25, 1), (3.25, 17.0, 8), (17.0, 27.0, 2.5), (27.0, None, 16)]),
    # rod (FEEDBACK_R3 sec 4): student comparison on PandaSet 039-hard-00, the ft_teacher_rewind checkpoint (= 50.9).
    # Base hits the oncoming SUV at 3.75 s. Student: stop + back-off (~10 m, 5-14 s) + SUV passes, real time; then x24.
    'r3_039_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/039_hard_00', segs=[(2.75, None, 1)], recogdrive=True),
    'r3_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher_rewind/039_hard_00', segs=[(2.75, 14.5, 1), (14.5, None, 24)], recogdrive=True),
    # ---- revision 4 (FEEDBACK_R4 + coordinator picks from R4_CLIP_SHORTLIST.md)
    # base-harness tiles (ablo01, held-out eval): 044 stalls behind the white hatchback; 034 creeps into the white SUV
    'r4_base_mem': dict(run=f"{ABL_EVAL['ablo01']}/044_medium_00", segs=[(15.75, None, 1)]),
    'r4_base_gap': dict(run=f"{ABL_EVAL['ablo01']}/034_medium_00", segs=[(18.25, None, 1)]),
    # after-clips in model view: the model's real input image (claude_driver/inputs/NNNN_front.png, overlay drawn by
    # the harness), no answer drawn on top. memory: ablo06 (pass skill not in this variant); gap readout: ablo10
    'r4_fix_mem': dict(run=f"{ABL_EVAL['ablo06']}/044_medium_00", segs=[(4.5, 13.75, 1)], modelview=True),
    'r4_fix_gap': dict(run=f"{ABL_EVAL['ablo10']}/034_medium_00", segs=[(4.0, 11.5, 1)], modelview=True),
    # student pairs: base recogdrive_vlm_base x vs ft_teacher_rewind (the 50.9 checkpoint) ok
    'r4_b1_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_medium_01', segs=[(0.0, None, 1)], recogdrive=True),
    'r4_b1_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher_rewind/0000_1820_2020_medium_01', segs=[(0.0, 8.0, 1)], recogdrive=True),
    'r4_b3_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/040_hard_01', segs=[(0.0, None, 1)], recogdrive=True),
    'r4_b3_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher_rewind/040_hard_01', segs=[(0.0, 8.0, 1)], recogdrive=True),
    # pass (coordinator, rod): A1 PandaSet 113-medium-00. Base harness (ablo01) stalls behind the brown SUV; ablo07 (pass
    # skill fires from 7.75 s) pulls out, passes (clear 21.25 s) and is back in lane ~25 s. Marked x2 for 8-25 s.
    # Model view on top; the right camera below keeps the SUV in view while the ego is turned out.
    'r4_base_pass': dict(run=f"{ABL_EVAL['ablo01']}/113_medium_00", segs=[(16.75, None, 1)]),
    'r4_fix_pass': dict(run=f"{ABL_EVAL['ablo07']}/113_medium_00", segs=[(8.0, 25.0, 2)], modelview=True),
    'r4_fix_pass_r': dict(run=f"{ABL_EVAL['ablo07']}/113_medium_00", segs=[(8.0, 25.0, 2)], cam='CAM_FRONT_RIGHT'),
    # shortened pairs used in the render (start at 2.0 s; base crashes at 4.0 s; student overtakes / lets it pass by 8 s)
    'r4_b1_base2': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_medium_01', segs=[(2.0, None, 1)], recogdrive=True),
    'r4_b1_ft2': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher_rewind/0000_1820_2020_medium_01', segs=[(2.0, 8.0, 1)], recogdrive=True),
    'r4_b3_base2': dict(run=f'{S}/pandaset_recogdrive_vlm_base/040_hard_01', segs=[(2.0, None, 1)], recogdrive=True),
    'r4_b3_ft2': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher_rewind/040_hard_01', segs=[(2.0, 8.0, 1)], recogdrive=True),
    # 039 main example: same windows as r3_039_ft, the drive to the goal at x40 (was x24) to save ~1 s
    'r4_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher_rewind/039_hard_00', segs=[(2.75, 14.5, 1), (14.5, None, 40)], recogdrive=True),
    'r4_b2_base': dict(run=f'{S}/waymo_recogdrive_vlm_base/938501362409_0_200_medium_00', segs=[(0.0, None, 1)], recogdrive=True),
    'r4_b2_ft': dict(run=f'{S}/waymo_recogdrive_vlm_ft_teacher_rewind/938501362409_0_200_medium_00', segs=[(0.0, 4.0, 1), (13.5, 21.5, 1)], recogdrive=True),
    # ---- revision 5 (rod, 2026-12-11): pass demo cut; one student slide with the supplementary examples.
    # Tile P (113-medium-00) now flips at the full-harness beat: full-harness teacher rep1 completes it (38.75 s).
    'r5_fix_P': dict(run=f"{TEACHER['rep1']}/113_medium_00", segs=[(8.0, 14.0, 1)], path=True),
    # Student slide: the supp grids' runs (v3/videos/s1-students__*__grid.mp4). HUGSIM student = ft_teacher (as in the
    # supp), base = recogdrive_vlm_base. Every pair is 7.0 s (210 frames) from the same sim time; x4 marked on screen.
    'r5_039_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/039_hard_00', segs=[(2.75, None, 1)], recogdrive=True),
    'r5_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/039_hard_00', segs=[(2.75, 6.75, 1), (6.75, 18.75, 4)], recogdrive=True),
    'r5_113_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/113_hard_00', segs=[(2.75, None, 1)], recogdrive=True),
    'r5_113_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/113_hard_00', segs=[(2.75, 6.75, 1), (6.75, 18.75, 4)], recogdrive=True),
    'r5_1820_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_medium_00', segs=[(2.75, None, 1)], recogdrive=True),
    'r5_1820_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_1820_2020_medium_00', segs=[(2.75, 9.75, 1)], recogdrive=True),
    # Alpasim 054b5901 (red light): 10 Hz CAM_F0 re-renders of the supp grid, on the grid's clock (s from metrics t0).
    # Frame lists made by scripts/alpasim_frames.py (alpasim venv). Base enters the junction on red ~16.2 s; student waits.
    'r5_054b_base': dict(alpasim='alpasim_054b5901_frames.json', arm='base', segs=[(11.0, 18.0, 1)], end_reason='ran red light (not scored)'),
    'r5_054b_ft': dict(alpasim='alpasim_054b5901_frames.json', arm='texec', segs=[(11.0, 18.0, 1)], end_reason=None),
    # ---- revision 6 (collaborator + rod, 2026-12-11): no cross-fade between sim frames (nb=True: each output frame shows
    # the latest sim frame), and HUGSIM (4 Hz) clips at a marked x2 so the motion reads smoother (8 sim frames per second
    # on screen). Sim windows are widened so the same action fills about the same screen time. Alpasim (10 Hz) stays 1x.
    # base-harness grid tiles (ablo01), same windows as r3/r4 at x2
    'r6_base_A': dict(run=f'{ABL_DEV01}/scene-0138_medium_00', segs=[(14.5, None, 2)], nb=True),
    'r6_base_E': dict(run=f"{ABL_EVAL['ablo01']}/113_hard_00", segs=[(1.75, None, 2)], nb=True),
    'r6_base_P': dict(run=f"{ABL_EVAL['ablo01']}/113_medium_00", segs=[(12.75, None, 2)], nb=True),
    'r6_base_G': dict(run=f"{ABL_EVAL['ablo01']}/034_medium_00", segs=[(14.25, None, 2)], nb=True),
    # after-clips: A and P flip at the full harness (teacher rep1), E = back-off (ablo09), G = gap readout (ablo10, model view)
    'r6_fix_A': dict(run=f"{TEACHER['rep1']}/scene-0138_medium_00", segs=[(4.5, 16.5, 2)], path=True, nb=True),
    'r6_fix_P': dict(run=f"{TEACHER['rep1']}/113_medium_00", segs=[(8.0, 20.0, 2)], path=True, nb=True),
    'r6_fix_E': dict(run=f"{ABL_EVAL['ablo09']}/113_hard_00", segs=[(5.0, 15.0, 2)], path=True, nb=True),
    'r6_fix_gap': dict(run=f"{ABL_EVAL['ablo10']}/034_medium_00", segs=[(4.0, 13.0, 2)], modelview=True, nb=True),
    # r13 bottom-left (P) tile: a different failure type (roadside collision on a curving street), not a second stuck-behind-a-car
    'r13_base_P770': dict(run=f"{ABL_EVAL['ablo01']}/0000_770_970_medium_01", segs=[(11.5, None, 2)], nb=True),
    'r13_fix_P770': dict(run=f"{TEACHER['rep1']}/0000_770_970_medium_01", segs=[(8.0, 20.0, 2)], path=True, nb=True),
    # r11 distill: dev scenes only (not in the 155 eval half), teacher hd >= 0.95
    'r11_dc_1290': dict(run=f"{TEACHER['rep1']}/0000_1290_1490_easy_00", segs=[(8.0, 20.0, 2)], path=True, nb=True),
    'r11_dc_342571': dict(run=f"{TEACHER['rep1']}/342571611546_0_200_medium_00", segs=[(2.0, 14.0, 2)], path=True, nb=True),
    'r11_dc_5240': dict(run=f"{TEACHER['rep1']}/0000_5240_5440_easy_00", segs=[(0.0, 12.0, 2)], path=True, nb=True),
    'r11_dc_163453': dict(run=f"{TEACHER['rep1']}/163453191685_0_200_medium_01", segs=[(0.0, 12.0, 2)], path=True, nb=True),
    # r11 top-left (A) candidates: no-skills stuck behind a stopped car, teacher passes
    'r11_base_A090': dict(run=f"{ABL_EVAL['ablo01']}/090_medium_00", segs=[(14.5, None, 2)], nb=True),
    'r11_fix_A090': dict(run=f"{TEACHER['rep1']}/090_medium_00", segs=[(4.0, 16.0, 2)], path=True, nb=True),
    'r11_base_A113792': dict(run=f"{ABL_DEV01}/113792265837_0_200_medium_00", segs=[(14.75, None, 2)], nb=True),
    'r11_fix_A113792': dict(run=f"{TEACHER['rep1']}/113792265837_0_200_medium_00", segs=[(1.5, 13.5, 2)], path=True, nb=True),
    # r8 distill candidates (new top-right / bottom-right)
    'r8_dc_053': dict(run=f"{TEACHER['rep1']}/053_medium_00", segs=[(3.0, 15.0, 2)], path=True, nb=True),
    'r8_dc_027': dict(run=f"{TEACHER['rep1']}/027_hard_00", segs=[(11.0, 23.0, 2)], path=True, nb=True),
    'r8_dc_0930': dict(run=f"{TEACHER['rep1']}/scene-0930_medium_00", segs=[(3.0, 15.0, 2)], path=True, nb=True),
    'r8_dc_163453': dict(run=f"{TEACHER['rep1']}/163453191685_0_200_medium_01", segs=[(14.0, 26.0, 2)], path=True, nb=True),
    'r8_dc_102751': dict(run=f"{TEACHER['rep1']}/102751446607_0_200_hard_00", segs=[(28.0, 40.0, 2)], path=True, nb=True),
    'r8_dc_0930b': dict(run=f"{TEACHER['rep1']}/scene-0930_medium_00", segs=[(0.0, 12.0, 2)], path=True, nb=True),
    # distill: teacher (full harness) drives, r3 windows doubled at x2
    'r6_distill_1': dict(run=f"{TEACHER['rep1']}/0000_1560_1760_hard_00", segs=[(3.0, 15.0, 2)], path=True, nb=True),
    'r6_distill_2': dict(run=f"{TEACHER['rep1']}/398895700423_0_200_medium_00", segs=[(3.0, 15.0, 2)], path=True, nb=True),
    'r6_distill_3': dict(run=f"{TEACHER['rep1']}/148697329729_0_200_medium_00", segs=[(0.0, 12.0, 2)], path=True, nb=True),
    'r6_distill_4': dict(run=f"{TEACHER['rep1']}/scene-0062_medium_00", segs=[(3.0, 15.0, 2)], path=True, nb=True),
    # student slide: 039 pair plays first, alone; then 113, 1820 and 054b together (supp grids' runs, ft_teacher student)
    'r6_039_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/039_hard_00', segs=[(2.75, None, 2)], rdpath=True, nb=True),
    'r6_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/039_hard_00', segs=[(2.75, 6.0, 2), (6.0, 18.75, 4)], recogdrive=True, nb=True),
    # r7: 039 student runs to the end of the run: x2 to 6 s, x4 while the SUV passes (to 20 s), then x8 to the goal (31.75 s)
    'r7_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/039_hard_00', segs=[(2.75, 6.0, 2), (6.0, 20.0, 4), (20.0, None, 8)], rdpath=True, nb=True),
    'r6_113_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/113_hard_00', segs=[(2.75, None, 2)], recogdrive=True, nb=True),
    'r6_113_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/113_hard_00', segs=[(2.75, 6.0, 2), (6.0, 18.75, 4)], recogdrive=True, nb=True),
    'r6_1820_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_medium_00', segs=[(2.75, None, 2)], rdpath=True, nb=True),
    'r6_1820_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_1820_2020_medium_00', segs=[(2.75, 12.75, 2)], recogdrive=True, nb=True),
    'r6_054b_base': dict(alpasim='alpasim_054b5901_frames.json', arm='base', segs=[(12.5, 17.5, 1)], end_reason='ran red light (not scored)', nb=True),
    'r6_054b_ft': dict(alpasim='alpasim_054b5901_frames.json', arm='texec', segs=[(12.5, 17.5, 1)], end_reason=None, nb=True),
    # Alpasim a100665e: base creeps and rear-ends the SUV waiting at the red light (collision_at_fault 15.6 s); student waits
    # r15 Alpasim rows from curated_val 441 (base 2026-12-07_0713 vs teacher-exec student s44 _1051), 10 Hz f0 re-renders, x2
    'r15_56bf_base': dict(alpasim='alpasim_56bf7a4b_frames.json', arm='base', segs=[(6.0, 14.53, 2)], end_reason='offroad', nb=True),
    'r15_56bf_ft': dict(alpasim='alpasim_56bf7a4b_frames.json', arm='texec', segs=[(6.0, 17.0, 2)], end_reason=None, nb=True),
    'r15_4951_base': dict(alpasim='alpasim_49513907_frames.json', arm='base', segs=[(0.5, 6.04, 2)], end_reason='offroad', nb=True),
    'r15_4951_ft': dict(alpasim='alpasim_49513907_frames.json', arm='texec', segs=[(0.5, 11.5, 2)], end_reason=None, nb=True),
    # r17: bottom-left tile replaced (narrow street lined with parked cars; no-skills drifts into a parked car, the full
    # harness threads the street and crosses the next junction), and longer clips so the scenarios play out
    'r17_base_P8440': dict(run=f"{ABL_EVAL['ablo01']}/0000_8440_8640_easy_00", segs=[(1.0, None, 2)], nb=True),
    'r17_fix_P8440': dict(run=f"{TEACHER['rep1']}/0000_8440_8640_easy_00", segs=[(1.5, 22.0, 3)], path=True, nb=True),
    'r17_56bf_ft': dict(alpasim='alpasim_56bf7a4b_frames.json', arm='texec', segs=[(6.0, None, 2)], end_reason=None, nb=True),
    'r17_4951_ft': dict(alpasim='alpasim_49513907_frames.json', arm='texec', segs=[(0.5, 11.5, 2), (11.5, None, 4)], end_reason=None, nb=True),
    'r17_1820_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_1820_2020_medium_00', segs=[(2.75, 12.75, 2), (12.75, 22.75, 4)], rdpath=True, nb=True),
    # r19: bottom-left tile from the dev set (scene-0930_medium_01, winding road with speed humps): no skills follows the lead
    # car into the bend and hits the guard rail (collision_background, dac 1.0); full harness hd 1.00 with no nc/dac/ttc flags
    'r19_base_P0930': dict(run=f"{ABL_DEV01}/scene-0930_medium_01", segs=[(2.0, None, 2)], nb=True),
    'r19_fix_P0930': dict(run=f"{TEACHER['rep1']}/scene-0930_medium_01", segs=[(1.5, 22.0, 3)], path=True, nb=True),
    # r21: no-skills grid clips start earlier so they are already playing (with their x2 chip) when the tiles rise
    'r21_base_A090': dict(run=f"{ABL_EVAL['ablo01']}/090_medium_00", segs=[(11.5, None, 2)], nb=True),
    'r21_base_E': dict(run=f"{ABL_EVAL['ablo01']}/113_hard_00", segs=[(0.0, None, 2)], nb=True),
    'r21_base_P0930': dict(run=f"{ABL_DEV01}/scene-0930_medium_01", segs=[(0.0, None, 2)], nb=True),
    # r27: new opening scene, KITTI-360 dev 0000_5980_6180_hard_00 (white car head-on past a parked car; actions-only
    # collides @ 6.5 s, full-harness rep2 backs off @ 6.25 s and completes, HD 0.91). candidates_r27/README.md row 1.
    'r27_base_5980': dict(run=f'{ABL_DEV01}/0000_5980_6180_hard_00', segs=[(0.0, None, 2)], nb=True),
    'r27_fix_5980': dict(run=f"{TEACHER['rep2']}/0000_5980_6180_hard_00", segs=[(4.0, 14.0, 2)], path=True, nb=True),
    # r12 Alpasim rows: moving scenes (curve / bend) instead of two stop-and-wait ones
    'r12_eb7e_base': dict(alpasim='alpasim_eb7e7674_frames.json', arm='base', segs=[(5.7, 11.13, 1)], end_reason='left_corridor', nb=True),
    'r12_eb7e_ft': dict(alpasim='alpasim_eb7e7674_frames.json', arm='texec', segs=[(5.7, 11.2, 1)], end_reason=None, nb=True),
    'r12_1089_base': dict(alpasim='alpasim_1089758a_frames.json', arm='base', segs=[(0.3, 4.71, 1)], end_reason='offroad', nb=True),
    'r12_1089_ft': dict(alpasim='alpasim_1089758a_frames.json', arm='texec', segs=[(0.3, 5.8, 1)], end_reason=None, nb=True),
    'r6_a100_base': dict(alpasim='alpasim_a100665e_frames.json', arm='base', segs=[(10.5, 15.65, 1)], end_reason='collision_at_fault', nb=True),
    'r6_a100_ft': dict(alpasim='alpasim_a100665e_frames.json', arm='texec', segs=[(10.5, 16.0, 1)], end_reason=None, nb=True),
}


def cam_frames(run, cam):
    import glob
    out = sorted(glob.glob(os.path.join(run, 'claude_driver', 'cameras', f'[0-9][0-9][0-9][0-9]_{cam}.jpg')))
    assert [int(os.path.basename(p)[:4]) for p in out] == list(range(len(out))), run
    return out


def mv_frames(run):
    """The model's input image per step (claude_driver/inputs/NNNN_front.png), contiguous from step 0."""
    import glob
    out = sorted(glob.glob(os.path.join(run, 'claude_driver', 'inputs', '[0-9][0-9][0-9][0-9]_front.png')))
    assert [int(os.path.basename(p)[:4]) for p in out] == list(range(len(out))), run
    return out


def rd_front_frames(run):
    """Student runs without video.mp4: recogdrive/NNNN.jpg is three 800x450 views side by side; the front camera is
    the middle one. Crops are cached on scratch (cheap to rebuild)."""
    import glob
    src = sorted(glob.glob(os.path.join(run, 'recogdrive', '[0-9][0-9][0-9][0-9].jpg')))
    cache = os.path.join('/opt/dlami/nvme/rod/scratch/v2/rdfront', run.strip('/').replace('/', '__'))
    os.makedirs(cache, exist_ok=True)
    out = []
    for p in src:
        q = os.path.join(cache, os.path.basename(p).replace('.jpg', '.png'))
        if not os.path.exists(q):
            Image.open(p).convert('RGB').crop((800, 0, 1600, 450)).save(q)
        out.append(q)
    return out


def rd_clean_frames_and_paths(run):
    """r24, website consistency: ReCogDrive student runs drawn like the teacher. The client burns its plan into
    recogdrive/NNNN.jpg as small yellow dots; instead take the clean front camera it fed the model
    (recogdrive_inputs/NNNN_cam_f0.jpg, same view as that panel) and project the logged plan (prompts.jsonl 'answer',
    NAVSIM ego frame: x forward, y left) with the run's own camera intrinsics, exactly as the client's save_frame does
    (lidar frame x right / y forward, ground 1.4 m below the camera), into the 800x450 image for draw_path."""
    import glob, math, pickle
    frames = sorted(glob.glob(os.path.join(run, 'recogdrive_inputs', '[0-9][0-9][0-9][0-9]_cam_f0.jpg')))
    cp = pickle.load(open(os.path.join(run, 'infos.pkl'), 'rb'))[0]['cam_params']['CAM_FRONT']['intrinsic']
    fx = cp['W'] / (2 * math.tan(cp['fovx'] / 2)); fy = cp['H'] / (2 * math.tan(cp['fovy'] / 2))
    sx, sy = 800 / cp['W'], 450 / cp['H']
    paths = {}
    for line in open(os.path.join(run, 'recogdrive_inputs', 'prompts.jsonl')):
        r = json.loads(line)
        if not r.get('answer'):
            continue
        P = np.asarray(r['answer'], dtype=float)[:, :2]  # (forward, left)
        pts = [(0.0, 1.6)] + [(-left, fwd) for fwd, left in P]  # (right, forward); start just ahead of the bumper
        px = [((fx * x / z + cp['cx']) * sx, (fy * 1.4 / z + cp['cy']) * sy) for x, z in pts if z > 0.5]
        if len(px) >= 2:
            paths[r['step']] = px
    return frames, paths


def draw_path(img, pts):
    if not pts or len(pts) < 2:
        return img
    big = img.resize((1600, 900), Image.BICUBIC)
    glow = Image.new('RGBA', big.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    P = [(x * 2, y * 2) for x, y in pts]
    g.line(P, fill=AMBER + (170,), width=44, joint='curve')
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    big = big.convert('RGBA')
    big.alpha_composite(glow)
    d = ImageDraw.Draw(big)
    d.line(P, fill=(20, 14, 4, 210), width=26, joint='curve')
    d.line(P, fill=AMBER + (255,), width=15, joint='curve')
    for x, y in P[1:]:
        d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(255, 226, 170, 255))
    return big.convert('RGB').resize((800, 450), Image.LANCZOS)


def answer_paths(run):
    out = {}
    for r in log_rows(run):
        att = r.get('attempts') or []
        if not att:
            continue
        a = r.get('accepted_attempt')
        a = a if isinstance(a, int) and 0 <= a < len(att) else len(att) - 1
        raw = att[a].get('raw') or {}
        if raw.get('path_px'):
            out[r['step']] = raw['path_px']
    return out


def bev_insets(run):
    """Website, BEV-on-turns skill: {step: RGB image} of the top-down view the model was shown at that step
    (claude_driver/inputs/NNNN_extra*_top_down*.png, 750x408), with the bev_path_px it drew on it in amber."""
    import glob
    out = {}
    paths = {}
    for r in log_rows(run):
        att = r.get('attempts') or []
        if att:
            a = r.get('accepted_attempt')
            a = a if isinstance(a, int) and 0 <= a < len(att) else len(att) - 1
            bp = (att[a].get('raw') or {}).get('bev_path_px')
            if bp:
                paths[r['step']] = bp
    for p in glob.glob(os.path.join(run, 'claude_driver', 'inputs', '[0-9][0-9][0-9][0-9]_extra*_top_down*.png')):
        step = int(os.path.basename(p)[:4])
        im = Image.open(p).convert('RGB')
        pts = paths.get(step)
        if pts and len(pts) >= 2:
            d = ImageDraw.Draw(im)
            P = [tuple(map(float, q)) for q in pts]
            d.line(P, fill=(20, 14, 4), width=9, joint='curve')
            d.line(P, fill=AMBER, width=5, joint='curve')
            for x, y in P[1:]:
                d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 226, 170))
        out[step] = im
    return out


def paste_inset(img, inset, label='Top-down view'):
    """Inset in the top-right corner, 44% of the frame width, with a thin white frame and a small label."""
    w = int(800 * 0.44); h = int(round(w * inset.height / inset.width))
    x0, y0 = 800 - w - 14, 14
    img = img.copy()
    d = ImageDraw.Draw(img)
    d.rectangle([x0 - 3, y0 - 3, x0 + w + 2, y0 + h + 2], fill=(255, 255, 255))
    img.paste(inset.resize((w, h), Image.LANCZOS), (x0, y0))
    try:
        from PIL import ImageFont
        f = ImageFont.truetype('DejaVuSans-Bold.ttf', 15)
    except Exception:
        f = None
    tw = d.textlength(label, font=f) if f else 8 * len(label)
    d.rectangle([x0, y0 + h - 24, x0 + tw + 14, y0 + h], fill=(20, 24, 28))
    d.text((x0 + 7, y0 + h - 21), label, fill=(255, 255, 255), font=f)
    return img


def make(slot, spec):
    hz, toff = 4.0, 0.0
    if spec.get('alpasim'):
        fr = json.load(open(os.path.join(os.path.dirname(__file__), spec['alpasim'])))[spec['arm']]['frames']
        frames = [f for _, f in fr]
        hz, toff = 10.0, fr[0][0]
        run = os.path.dirname(os.path.dirname(os.path.dirname(frames[0])))
    else:
        run = spec['run']
        frames = rd_clean_frames_and_paths(run)[0] if spec.get('rdpath') else rd_front_frames(run) if spec.get('recogdrive') else mv_frames(run) if spec.get('modelview') else cam_frames(run, spec['cam']) if spec.get('cam') else video_frames(run)
    n = len(frames)
    t_end = toff + (n - 1) / hz
    paths = answer_paths(run) if spec.get('path') else rd_clean_frames_and_paths(run)[1] if spec.get('rdpath') else {}
    insets = bev_insets(run) if spec.get('bevinset') else {}
    cache = {}

    def sim_img(i):
        i = max(0, min(n - 1, i))
        if i not in cache:
            im = Image.open(frames[i]).convert('RGB')
            if im.size != (800, 450):
                im = im.resize((800, 450), Image.LANCZOS)
            if i in paths:
                im = draw_path(im, paths[i])
            if i in insets:
                im = paste_inset(im, insets[i])
            cache[i] = np.asarray(im).astype(np.float32)
        return cache[i]

    segs, times = [], []
    for t0, t1, sp in spec['segs']:
        t1 = t_end if t1 is None else min(t1, t_end)
        k = int(round((t1 - t0) / sp * FPS))
        segs.append(dict(t0=t0, t1=t1, speed=sp, out_frames=k))
        for j in range(k):
            times.append((t0 + j * sp / FPS, sp))
    times.append((segs[-1]['t1'], segs[-1]['speed']))
    if spec.get('cap'):
        times = times[:int(spec['cap'] * FPS)]
    os.makedirs(OUT, exist_ok=True)
    mp4 = os.path.join(OUT, f'{slot}.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '800x450',
                          '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14',
                          '-pix_fmt', 'yuv420p', '-g', '15', mp4], stdin=subprocess.PIPE)
    first = last = None
    fdir = os.path.join(OUT, slot)
    os.makedirs(fdir, exist_ok=True)
    for old in os.listdir(fdir):
        os.remove(os.path.join(fdir, old))
    for fi, (t, _) in enumerate(times):
        x = (t - toff) * hz
        i0 = int(np.floor(x + 1e-6)); a = x - i0
        img = sim_img(i0) if (a < 1e-3 or spec.get('nb')) else (1 - a) * sim_img(i0) + a * sim_img(i0 + 1)
        b = np.clip(img, 0, 255).astype(np.uint8)
        if first is None:
            first = b
        last = b
        p.stdin.write(b.tobytes())
        Image.fromarray(b).save(os.path.join(fdir, f'{fi:04d}.jpg'), quality=95)  # r22: was 90
    p.stdin.close(); p.wait()
    Image.fromarray(first).save(os.path.join(OUT, f'{slot}_first.jpg'), quality=92)
    Image.fromarray(last).save(os.path.join(OUT, f'{slot}_last.jpg'), quality=92)
    for i in list(cache):
        del cache[i]
    er = spec.get('end_reason') if spec.get('alpasim') else end_reason(run)
    meta = dict(slot=slot, run=run, end_reason=er, sim_end=t_end, segs=segs, frames=len(times),
                sim_times=[round(t, 3) for t, _ in times], speeds=[s for _, s in times], path_overlay=bool(paths),
                source='alpasim_f0_10hz' if spec.get('alpasim') else 'modelview' if spec.get('modelview') else 'recogdrive_front' if spec.get('recogdrive') else spec.get('cam') or 'video_front')
    print(f'{slot:18s} {len(times)/FPS:5.2f}s out  sim {segs[0]["t0"]:.2f}-{segs[-1]["t1"]:.2f}  {er}  {run}')
    return meta


def main():
    only = sys.argv[1:]
    if only and only[0] == '--nb':
        only = only[1:]
        for k in list(only):
            CLIPS[k + '_nb'] = {**CLIPS[k], 'nb': True}
        only = [k + '_nb' for k in only]
    jp = os.path.join(OUT, 'clips.json')
    allm = json.load(open(jp)) if os.path.exists(jp) else {}
    from concurrent.futures import ProcessPoolExecutor
    todo = [s for s in CLIPS if not only or s in only]
    with ProcessPoolExecutor(8) as ex:
        for m in ex.map(make, todo, [CLIPS[s] for s in todo]):
            allm[m['slot']] = m
    json.dump(allm, open(jp, 'w'), indent=1)
    # compact metadata for Remotion
    small = {k: dict(frames=v['frames'], speeds=sorted(set(v['speeds'])), sim0=v['sim_times'][0],
                     simEnd=v['sim_times'][-1], end_reason=v['end_reason'], simTimes=v['sim_times'])
             for k, v in allm.items()}
    open(os.path.join(ROOT, 'src', 'clipsMeta.ts'), 'w').write(
        '// generated by scripts/make_clips.py\nexport const CLIPS: Record<string, {frames: number; speeds: number[]; '
        'sim0: number; simEnd: number; end_reason: string | null; simTimes: number[]}> = '
        + json.dumps(small) + ';\n')


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
"""Website rollout clips: full-length, constant speed per pair so the two sides of a comparison stay in sim-time sync.
Reuses make_clips.make() (read-only on runs) but writes to a scratch dir, then encodes small web MP4s + posters.

    python web_clips.py [slot ...]
Output: $WEB/<slot>.mp4 (H.264, faststart, ~crf 25), $WEB/<slot>.jpg (first frame poster), $WEB/web_clips.json
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import make_clips as mc
from runs import ABL_DEV01, ABL_EVAL, TEACHER, STUDENT

SCR = '/opt/dlami/nvme/rod/scratch/web_clips'
WEB = os.path.join(SCR, 'web')
mc.OUT = os.path.join(SCR, 'raw')
S = STUDENT
R1 = TEACHER['rep1']
CLIPS = {
    # teacher: actions-only (ablo01) vs skills; all from t=0 at 3x
    'w_A090_base': dict(run=f"{ABL_EVAL['ablo01']}/090_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_A090_fix': dict(run=f"{R1}/090_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_E_base': dict(run=f"{ABL_EVAL['ablo01']}/113_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_E_fix': dict(run=f"{ABL_EVAL['ablo09']}/113_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_P0930_base': dict(run=f"{ABL_DEV01}/scene-0930_medium_01", segs=[(0.0, None, 3)], nb=True),
    'w_P0930_fix': dict(run=f"{R1}/scene-0930_medium_01", segs=[(0.0, None, 3)], path=True, bevinset=True, nb=True),
    'w_G_base': dict(run=f"{ABL_EVAL['ablo01']}/034_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_G_fix': dict(run=f"{ABL_EVAL['ablo10']}/034_medium_00", segs=[(0.0, None, 3)], modelview=True, nb=True),
    # r23 additions: three more teacher scenes (actions-only ablo01 fails, full harness rep1 completes)
    # r27: one-skill comparisons (previous ablation level vs the level that adds the skill), so the skill shows
    'w_P038_base': dict(run=f"{ABL_EVAL['ablo06']}/038_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_P038_fix': dict(run=f"{ABL_EVAL['ablo07']}/038_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_B1820_base': dict(run=f"{ABL_EVAL['ablo10']}/0000_1820_2020_medium_01", segs=[(0.0, None, 3)], nb=True),
    'w_B1820_fix': dict(run=f"{ABL_EVAL['ablo11']}/0000_1820_2020_medium_01", segs=[(0.0, None, 3)], path=True, bevinset=True, nb=True),
    'w_P053_base': dict(run=f"{ABL_EVAL['ablo06']}/053_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_P053_fix': dict(run=f"{ABL_EVAL['ablo07']}/053_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_K028_base': dict(run=f"{ABL_EVAL['ablo08']}/028_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_K028_fix': dict(run=f"{ABL_EVAL['ablo09']}/028_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_B8440_base': dict(run=f"{ABL_EVAL['ablo10']}/0000_8440_8640_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_B8440_fix': dict(run=f"{ABL_EVAL['ablo11']}/0000_8440_8640_medium_00", segs=[(0.0, None, 3)], path=True, bevinset=True, nb=True),
    'w_021H_base': dict(run=f"{ABL_EVAL['ablo01']}/021_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_021H_fix': dict(run=f"{R1}/021_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_028M_base': dict(run=f"{ABL_EVAL['ablo01']}/028_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_028M_fix': dict(run=f"{R1}/028_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_W1067_base': dict(run=f"{ABL_EVAL['ablo01']}/106762673266_0_200_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_W1067_fix': dict(run=f"{R1}/106762673266_0_200_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    # student: ReCogDrive base vs fine-tuned on teacher rollouts (w/ reasoning). r24: rdpath draws the student's plan in
    # the teacher's amber style on the clean camera (make_clips.rd_clean_frames_and_paths), not ReCogDrive's yellow dots
    'w_039_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/039_hard_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_039_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/039_hard_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_1820_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_1820_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_1820_2020_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    # r23 additions: three more student scenes (base collides, fine-tuned student completes)
    'w_028H_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/028_hard_01', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_028H_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/028_hard_01', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_113M_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/113_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_113M_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/113_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_W1006_base': dict(run=f'{S}/waymo_recogdrive_vlm_base/100613054308_0_200_easy_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_W1006_ft': dict(run=f'{S}/waymo_recogdrive_vlm_ft_teacher/100613054308_0_200_easy_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    # r27: three more student scenes (base fails, fine-tuned student completes; held-out)
    'w_S1820E_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_1820_2020_easy_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_S1820E_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_1820_2020_easy_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_S6180_base': dict(run=f'{S}/kitti360_recogdrive_vlm_base/0000_6180_6380_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_S6180_ft': dict(run=f'{S}/kitti360_recogdrive_vlm_ft_teacher/0000_6180_6380_medium_00', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_S027_base': dict(run=f'{S}/pandaset_recogdrive_vlm_base/027_hard_01', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_S027_ft': dict(run=f'{S}/pandaset_recogdrive_vlm_ft_teacher/027_hard_01', segs=[(0.0, 6.0, 2), (6.0, None, 6)], rdpath=True, nb=True),
    'w_56bf_base': dict(alpasim='alpasim_56bf7a4b_frames.json', arm='base', segs=[(0.5, 14.53, 2)], end_reason='offroad', nb=True),
    'w_56bf_ft': dict(alpasim='alpasim_56bf7a4b_frames.json', arm='texec', segs=[(0.5, None, 2)], end_reason=None, nb=True),
    'w_4951_base': dict(alpasim='alpasim_49513907_frames.json', arm='base', segs=[(0.5, 6.04, 2)], end_reason='offroad', nb=True),
    'w_4951_ft': dict(alpasim='alpasim_49513907_frames.json', arm='texec', segs=[(0.5, None, 2)], end_reason=None, nb=True),
    # r28: dev-set teacher scenes (medium and above), grouped on the site by the skill the full harness used
    'w_D1560_base': dict(run=f"{ABL_DEV01}/0000_1560_1760_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_D1560_fix': dict(run=f"{R1}/0000_1560_1760_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_D1027_base': dict(run=f"{ABL_DEV01}/102751446607_0_200_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_D1027_fix': dict(run=f"{R1}/102751446607_0_200_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_D0167_base': dict(run=f"{ABL_DEV01}/scene-0167_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_D0167_fix': dict(run=f"{R1}/scene-0167_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_D3425_base': dict(run=f"{ABL_DEV01}/342571611546_0_200_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_D3425_fix': dict(run=f"{R1}/342571611546_0_200_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_D1442_base': dict(run=f"{ABL_DEV01}/144248042870_0_200_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_D1442_fix': dict(run=f"{R1}/144248042870_0_200_hard_00", segs=[(0.0, None, 3)], path=True, bevinset=True, nb=True),
    'w_D2800_base': dict(run=f"{ABL_DEV01}/0000_2800_3000_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_D2800_fix': dict(run=f"{R1}/0000_2800_3000_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    # r29 skill hunt (held-out, one-skill ablation steps): gap-width readout = ablo09 -> ablo10,
    # path clearance check = ablo11 -> rep1 (full teacher without rewind; differs from ablo11 only by clear_track)
    'w_G6180_base': dict(run=f"{ABL_EVAL['ablo09']}/0000_6180_6380_medium_01", segs=[(0.0, None, 3)], nb=True),
    'w_G6180_fix': dict(run=f"{ABL_EVAL['ablo10']}/0000_6180_6380_medium_01", segs=[(0.0, None, 3)], modelview=True, nb=True),
    'w_G044_base': dict(run=f"{ABL_EVAL['ablo09']}/044_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_G044_fix': dict(run=f"{ABL_EVAL['ablo10']}/044_medium_00", segs=[(0.0, None, 3)], modelview=True, nb=True),
    # stretch (skills not yet on the site): memory = ablo05 -> ablo06, intermediate goal = ablo04 -> ablo05 / dev01 -> rep1
    'w_M095_base': dict(run=f"{ABL_EVAL['ablo05']}/095_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_M095_fix': dict(run=f"{ABL_EVAL['ablo06']}/095_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_M021_base': dict(run=f"{ABL_EVAL['ablo05']}/021_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_M021_fix': dict(run=f"{ABL_EVAL['ablo06']}/021_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_I770_base': dict(run=f"{ABL_EVAL['ablo04']}/0000_770_970_medium_01", segs=[(0.0, None, 3)], nb=True),
    'w_I770_fix': dict(run=f"{ABL_EVAL['ablo05']}/0000_770_970_medium_01", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_I1400_base': dict(run=f"{ABL_DEV01}/140045460035_0_200_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_I1400_fix': dict(run=f"{R1}/140045460035_0_200_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_C124_base': dict(run=f"{ABL_EVAL['ablo11']}/124_hard_00", segs=[(0.0, None, 3)], nb=True),
    'w_C124_fix': dict(run=f"{R1}/124_hard_00", segs=[(0.0, None, 3)], path=True, nb=True),
    'w_C322_base': dict(run=f"{ABL_EVAL['ablo11']}/322492347634_0_200_medium_00", segs=[(0.0, None, 3)], nb=True),
    'w_C322_fix': dict(run=f"{R1}/322492347634_0_200_medium_00", segs=[(0.0, None, 3)], path=True, nb=True),
}


def web(slot):
    src = os.path.join(mc.OUT, f'{slot}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-c:v', 'libx264', '-preset', 'slow', '-crf', '25',
                    '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-an',
                    os.path.join(WEB, f'{slot}.mp4')], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', os.path.join(mc.OUT, f'{slot}_first.jpg'), '-q:v', '4',
                    os.path.join(WEB, f'{slot}.jpg')], check=True)


def main():
    only = sys.argv[1:]
    os.makedirs(WEB, exist_ok=True); os.makedirs(mc.OUT, exist_ok=True)
    jp = os.path.join(WEB, 'web_clips.json')
    allm = json.load(open(jp)) if os.path.exists(jp) else {}
    todo = [s for s in CLIPS if not only or s in only]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        for m in ex.map(mc.make, todo, [CLIPS[s] for s in todo]):
            m.pop('sim_times'); m.pop('speeds')
            allm[m['slot']] = m
    for s in todo:
        web(s)
        allm[s]['web_bytes'] = os.path.getsize(os.path.join(WEB, f'{s}.mp4'))
    json.dump(allm, open(jp, 'w'), indent=1)


if __name__ == '__main__':
    main()

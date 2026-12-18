# DriveTutor teaser video

LinkedIn teaser for the CVPR paper "Harnessing Frontier Models for Closed-Loop Driving" (DriveTutor): 1080x1350, 30 fps, about 59 s. It is built with Remotion 4 (React + TypeScript).

The working copy lives on the shared GPU box (p4de-2) at `/mnt/efs/users/rod/repos/drivetutor-site/teaser/`. It also holds the frames of every clip slot (124, about 1.8 GB), of which git tracks only the 20 the video uses. Rendered videos are not in git.

## Layout

Only what is needed to rebuild the final video (the soft-creative-agency theme) is kept. Earlier themes, revision notes, design docs and QC tools are in the git history (commit 510293e and before).

| Path | What it is |
|---|---|
| `src/` | The composition (Remotion, React + TypeScript). `index.ts` is the entry point; `Teaser.tsx` the top-level scene. |
| `src/HarnessWhy.tsx` | The project page's "Why a driving harness" figure as a 12.6 s looping video (composition `HarnessWhy`, 1200x1200). Render with `npx remotion render src/index.ts HarnessWhy out/harness_why.mp4 --crf 18 --pixel-format=yuv420p`, then copy it to `../static/video/harness_why.mp4`; the poster is `npx remotion still src/index.ts HarnessWhy ../static/img/harness_poster.webp --frame=377 --image-format=webp`. |
| `src/clipsMeta.ts` | Clip lengths, speeds and sim times, written by `make_clips.py`. |
| `public/clips/clips.json` | Clip manifest: source run, sim-time segments, speed-up, end reason. |
| `public/clips/<slot>/` | JPG frames of the 20 clips the video uses (283 MB, in git). The other slots in `clips.json` are earlier candidates; their frames are not in git. |
| `public/img/cam_front.jpg` | The front camera image on the prompt slide. |
| `scripts/make_clips.py`, `runs.py` | Cut the clip frames from the HUGSIM and AlpaSim run logs on EFS into `public/clips/`, and rewrite `clips.json` and `src/clipsMeta.ts`. |
| `scripts/alpasim_*_frames.json`, `alpasim_frames_cv.py` | Frame lists for the AlpaSim clips, and the script that makes them. |
| `scripts/web_clips.py` | Cuts the project page's side-by-side rollout clips (full length, one speed schedule per pair) into small web MP4s and posters. |
| `tools/alpasim_students_render10hz_cv.*` | Re-renders the AlpaSim rollouts at 10 Hz (the source of the AlpaSim frame lists). |

## Rebuild

1. **Clips.** The frames the video needs are in git, so this step is only for changing a clip or restoring one of the other slots. See "Re-cutting clips" below.
2. **Install.** `npm ci`.
3. **Render.** `npx remotion render src/index.ts Teaser teaser.mp4 --concurrency 4 --scale=2 --image-format=png --crf 12 --x264-preset=slow --color-space=bt709 --pixel-format=yuv420p`
   This is the upload master. For a quick draft, use `npm run render`.
   **Theme.** `src/theme.ts` picks the colours when the video is bundled: the default is soft-creative-agency (`src/themes/soft-creative-agency.ts`); prefix any render command with `REMOTION_THEME=torc` for the Torc brand palette (`src/themes/torc.ts`), or run `npm run render:torc`.

## Short teaser

`src/Short8.tsx` (entry `src/indexShort8.ts`, composition `Short8`) is the 34.5 s LinkedIn cut (1080x1350): act 1 is the back-off scene (frontier model alone collides; with the DriveTutor harness it backs off and completes), then the route-completion count-up, then the student slide. It reuses this project's components, theme, clips and numbers. Render with `npm run render:short` (light) or `npm run render:short:dark`.

## Re-cutting clips

Run on p4de-2, from `teaser/`, with the agentic_driver venv and ffmpeg on the path:

```bash
export PATH=/home/rod/.local/bin:$PATH                 # ffmpeg
PY=/mnt/efs/users/rod/venvs/agentic_driver/bin/python
$PY scripts/make_clips.py r6_fix_E r11_dc_1290         # re-cut these slots
$PY scripts/make_clips.py                              # re-cut all 124 slots (slow)
```

- **Slots.** Every slot is defined in the `CLIPS` dict at the top of `scripts/make_clips.py`: the source run, the sim-time segments to keep, the speed-up of each segment, and whether to draw the model's path. To change a clip, edit its entry and re-cut that slot. To add one, add an entry under a new slot name. `public/clips/clips.json` records what was last cut for every slot.
- **Outputs.** For each slot: `public/clips/<slot>/NNNN.jpg` frames and `public/clips/<slot>.mp4` (a preview the video does not use). The script then updates that slot in `clips.json` and regenerates `src/clipsMeta.ts`; commit both along with the frames.
- **Inputs (read only).** HUGSIM run logs under `/mnt/efs/data/AgentDriver/agentic_driver_data/trials/` and `/mnt/efs/users/rod/hugsim_garage_runs/official436/` (run constants in `scripts/runs.py`). AlpaSim clips use the frame lists in `scripts/alpasim_*_frames.json`, which point at the 10 Hz re-renders in `/mnt/efs/users/rod/cvpr_supp_demos/v2/work_alpasim_students/render10hz/`. If those are gone, regenerate them with `tools/alpasim_students_render10hz_cv.sh`, then the lists with `scripts/alpasim_frames_cv.py` (it imports helpers from `/mnt/efs/users/rod/cvpr_supp_demos/scripts/`).
- **Caches.** Decoded frames are cached in `/opt/dlami/nvme/rod/scratch/v2/{frames,rdfront}`. That is local NVMe; if it has been wiped, the first run just takes longer.
- **Check.** Re-cutting an unchanged slot gives byte-identical frames and the same `clips.json` entry (tested on a HUGSIM harness clip, a HUGSIM student clip and an AlpaSim clip), so `git status` shows only the slots whose recipe you changed. To look at the result, render a still (node is in `/opt/dlami/nvme/rod/tools/node/bin` on p4de-2): `npx remotion still src/index.ts Teaser out/check.png --frame=<n>`.
- **A new slot in the video.** Add `!public/clips/<slot>/` to `.gitignore` so git tracks its frames.

## Rules the video follows

- Any clip shown faster than real time carries a "▶▶ ×N" chip.
- Badges match the simulator's own verdict. For example, "collision" only when the run ended in a collision, and "off road" only when the drivable-area check failed.
- The distillation slide shows dev (training) scenes only. The student slide uses eval scenes; the skills grid uses eval scenes plus one dev scene (bottom-left, scene-0930).
- Scores match the paper (the Alpasim numbers are being updated in the paper to the 441-scene ones). HUGSIM is 27.4 → 50.9. Alpasim is 53.9 → 63.6 on the full Alpasim val set (441 scenes): one base run, and the teacher-exec student averaged over seeds 42, 43 and 44.

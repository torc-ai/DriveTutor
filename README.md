# DriveTutor project page

Project page for **DriveTutor: Harnessing Frontier Models for Closed-Loop Driving** ([arXiv 2612.30158](https://arxiv.org/abs/2612.30158)), live at https://torc-ai.github.io/DriveTutor/.

It is a static site with no build step: `index.html` plus `static/` (css, js, fonts, img, video, pdf). To preview it locally:

    python3 -m http.server 8000

then open http://localhost:8000.

- `static/video/teaser.mp4`: the teaser video.
- `static/video/w_*.mp4`: side-by-side rollout pairs (`*_base` vs `*_fix` / `*_ft`). Each pair shares one speed schedule so both sides stay in sync. Posters are in `static/img/posters/`.
- `static/video/skills/`: one short clip per skill.
- `static/js/main.js`: the synced comparison players. Scenes, captions and speed schedules are in `SETS`.

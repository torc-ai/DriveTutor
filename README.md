# drivetutor-site

Project page for **DriveTutor: Harnessing Frontier Models for Closed-Loop Driving**.

Static site, no build step: `index.html` + `static/` (css, js, fonts, img, video). Preview locally with

    python3 -m http.server 8000

and open http://localhost:8000. GitHub Pages can serve it straight from the repository root.

## Layout

- `static/video/teaser.mp4`: 1080x1350 web encode of the teaser (H.264 CRF 22, faststart). Source and render code live on the `teaser` branch.
- `static/video/w_*.mp4`: rollout pairs (`*_base` vs `*_fix` / `*_ft`) cut by `v2/scripts/web_clips.py` from the logged simulator runs; each pair shares one speed schedule so the two sides stay in sync. Posters are in `static/img/posters/`.
- `static/js/main.js`: synced comparison players (scene list, captions, verdicts and speed schedules are in `SETS`).
- `static/img/og.jpg`: 1200x630 link-preview card.

## Before launch

- Paper/Code buttons, BibTeX key/arXiv id, venue line (search for `TODO` in `index.html`).
- Final URL in the canonical/OpenGraph tags.
- AlpaSim table once the 441-scene numbers for every row are final.

# DriveTutor icon

The project icon is ride-along v3c. A baby robot student drives the car with the only steering wheel. Its tutor, the red frontier-model robot wearing an AI sparkle, sits in the passenger seat with a clipboard. In the animation the baby turns the wheel left and then right, the tutor writes a note, and the tutor then reaches over and places a graduation cap on the baby's head. The baby keeps the cap.

    python3 gen_baby3.py

The command writes four files next to the script:

| File | What it is |
|---|---|
| `baby3_grad_animated.svg` | The animated icon, 6.2 s with CSS animations. It is the site hero logo (`static/img/logo-baby.svg`) and the long teaser's intro icon (`teaser/src/logoBaby.ts`). |
| `baby3_grad.svg` | The end state as a still. |
| `baby3_handoff.svg` | A still of the moment the tutor hands over the cap. |
| `baby3_favicon.svg` | The end state cropped for a tab icon (`static/img/favicon.svg`). |

The generators build on one another:

- `gen.py` draws the car and the tutor robot.
- `gen_baby.py` adds the baby robot and the graduation cap.
- `gen_baby2.py` is version v3b: the baby drives, and the tutor has a clipboard and hands over the cap.
- `gen_baby3.py` is version v3c, the current one. It replaces the tutor's small sparkle with a cluster of one large four-point star and three small ones, drawn above the roof.

`_helpers.py` holds the shared gradients and shapes. The scripts need only the Python standard library.

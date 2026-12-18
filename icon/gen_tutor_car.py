"""The tutor robot alone in the car (ride-along v3d without the baby student): the driver's seat is empty, the
steering wheel has no hands on it and there is no graduation cap. Used for the "Proposals" step of the
skill-discovery figure on the project page.

python3 gen_tutor_car.py -> tutor_car.svg
"""
import re
from _helpers import OUT
import gen_baby2 as g2
g2.baby = lambda *a, **k: ''          # no student
import gen_baby3 as g3
import gen_baby4  # noqa: F401  (v3d sparkle: patches g3.cluster_svg)

if __name__ == "__main__":
    body = g3.car_v3("none")          # neither the cap on the head nor the handing-over arm
    body, n = re.subn(r'<rect x="[\d.]+" y="[\d.]+" width="5.6" height="5.2" rx="2.2" fill="#2F3235"/>', '', body)
    assert n == 2, n                  # the baby's two hands on the wheel
    static_note = '<style>.note { stroke-dashoffset: 0; } .ihand { opacity: 1; }</style>\n'
    open(f"{OUT}/tutor_car.svg", "w").write(g2.svg(g2.SHADOW + body, static_note, vb="2 2 124 120"))

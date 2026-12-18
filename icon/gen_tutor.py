"""The tutor robot on its own, as drawn in the project icon (ride-along v3c): red frontier-model robot with its
harness, clipboard (notes written) and the AI sparkle cluster. Used for the "Proposals" step of the skill-discovery
figure on the project page.

python3 gen_tutor.py -> tutor.svg
"""
from _helpers import OUT
import gen_baby3 as g3  # patches gen.spark with the sparkle cluster
from gen_baby2 import TX, TTOP, TS, clipboard, svg
from gen import robot2

VB = "63 10.5 40 68"   # tight around the sparkle cluster, the robot and the clipboard

if __name__ == "__main__":
    body = robot2(TX, TTOP, TS) + clipboard() + g3.cluster_svg()
    static_note = '<style>.note { stroke-dashoffset: 0; } .ihand { opacity: 1; }</style>\n'
    open(f"{OUT}/tutor.svg", "w").write(svg(body, static_note, vb=VB))

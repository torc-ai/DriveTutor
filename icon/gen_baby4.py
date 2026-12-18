"""Ride-along v3d: v3c (gen_baby3.py) with the classic "AI sparkles" glyph on the tutor's antenna: one large plump
four-point star on the antenna tip, a medium star to its upper right and a small one above, between the two (layout
measured from the reference glyph). The stars are fuller than v3c's (symmetric, gently concave sides).

Animation: the stars pop in one after another with a small twist, then twinkle in turn through the story and freeze after a last twinkle as the tutor nods (each star
shrinks and swells back in turn, its glow brightening at the peak), like the usual animated AI-sparkle icons.

python3 gen_baby4.py -> baby4_grad.svg, baby4_handoff.svg, baby4_grad_animated.svg, baby4_favicon.svg
"""
from _helpers import OUT
import gen_baby2 as g2
import gen_baby3 as g3

MAIN_S = 7.0       # half-height of the big star
LIFT = 3.0         # big star centre above the antenna tip spot
# medium and small stars relative to the big star's centre, in units of MAIN_S: (dx, dy, size), from the reference
SATS = [(1.42, -.50, .54), (.47, -1.42, .32)]


def star(cx, cy, s, pinch=.22):
    """plump symmetric four-point star; the quadratic control points sit close to the centre (small pinch)"""
    k = s * pinch
    return (f"M{cx:.2f} {cy-s:.2f} Q{cx+k:.2f} {cy-k:.2f} {cx+s:.2f} {cy:.2f} Q{cx+k:.2f} {cy+k:.2f} {cx:.2f} {cy+s:.2f} "
            f"Q{cx-k:.2f} {cy+k:.2f} {cx-s:.2f} {cy:.2f} Q{cx-k:.2f} {cy-k:.2f} {cx:.2f} {cy-s:.2f} Z")


def one(d, cls, sw, stroke):
    return (f'<g class="{cls}"><path class="gl" d="{d}" fill="#FBBF24" opacity=".55" filter="url(#glow)"/>'
            f'<path d="{d}" fill="url(#spk)" stroke="{stroke}" stroke-width="{sw:.2f}" stroke-linejoin="round" '
            f'paint-order="stroke"/></g>')


def cluster_svg():
    cx, cy, sw, stroke = g3._SPOT['cx'], g3._SPOT['cy'], g3._SPOT['sw'], g3._SPOT['stroke']
    S, my = MAIN_S, cy - LIFT
    out = ['<g class="sparkc">', one(star(cx, my, S), "spark", sw, stroke)]
    for i, (dx, dy, k) in enumerate(SATS):
        out.append(one(star(cx + dx * S, my + dy * S, k * S), f"twk tw{i}", sw * .7, stroke))
    out.append('</g>')
    return ''.join(out)


g3.cluster_svg = cluster_svg      # g3.car_v3 draws the cluster through this name

POP, STEP = .6, .17   # first pop and the stagger
T0, GAP = 1.6, .45    # twinkling starts once all three have popped; each star starts GAP after the previous one
N = 3                 # twinkles per star; the last one lands when the tutor nods (as v3c's end pulse)
FIN = g2.T_PLACE + .75
END = [FIN + .9 + i * STEP for i in range(3)]          # when each star's last twinkle ends, staggered
START = [T0 + i * GAP for i in range(3)]
PER = [(e - b) / N for b, e in zip(START, END)]        # period per star, so its N twinkles end exactly at END
TW = lambda i: f"twk {PER[i]:.3f}s ease-in-out {START[i]:.2f}s {N} both"
GL = lambda i: f"glw {PER[i]:.3f}s ease-in-out {START[i]:.2f}s {N} both"
EXTRA = f"""
  /* v3d: AI-sparkle animation. Pop in one after another with a twist, twinkle in turn through the story, and freeze
     in the drawn pose after the last twinkle, which lands as the tutor nods (each cycle ends at rest) */
  .spark, .twk {{ transform-box: fill-box; transform-origin: center; }}
  .spark {{ animation: spop .55s cubic-bezier(.3,1.7,.5,1) {POP:.2f}s both, {TW(0)}; }}
  .tw0 {{ animation: spop .5s cubic-bezier(.3,1.7,.5,1) {POP+STEP:.2f}s both, {TW(1)}; }}
  .tw1 {{ animation: spop .5s cubic-bezier(.3,1.7,.5,1) {POP+2*STEP:.2f}s both, {TW(2)}; }}
  .spark .gl {{ animation: {GL(0)}; }} .tw0 .gl {{ animation: {GL(1)}; }} .tw1 .gl {{ animation: {GL(2)}; }}
  @keyframes spop {{ from {{ transform: scale(0) rotate(-35deg); opacity: 0; }} 40% {{ opacity: 1; }} to {{ transform: none; opacity: 1; }} }}
  @keyframes twk {{ 0%,70%,100% {{ transform: none; }} 22% {{ transform: scale(.62) rotate(12deg); }} 45% {{ transform: scale(1.2) rotate(-4deg); }} }}
  @keyframes glw {{ 0%,70%,100% {{ opacity: .55; }} 22% {{ opacity: .4; }} 45% {{ opacity: 1; }} }}
"""
assert g3.ANIM.count("  @media (prefers-reduced-motion") == 1
ANIM = g3.ANIM.replace("  @media (prefers-reduced-motion", EXTRA + "  @media (prefers-reduced-motion")

if __name__ == "__main__":
    static_note = '<style>.note { stroke-dashoffset: 0; }</style>\n'
    open(f"{OUT}/baby4_grad.svg", "w").write(g2.svg(g2.SHADOW + g3.car_v3("end"), static_note))
    open(f"{OUT}/baby4_handoff.svg", "w").write(g2.svg(g2.SHADOW + g3.car_v3("handoff"), static_note))
    open(f"{OUT}/baby4_grad_animated.svg", "w").write(g2.svg(g2.SHADOW + g3.car_v3("anim"), ANIM))
    open(f"{OUT}/baby4_favicon.svg", "w").write(g2.svg(g2.SHADOW + g3.car_v3("end", fav=True), vb="4 12 120 120"))
